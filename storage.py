"""SQLite persistence and atomic casual multiplayer rooms. Single server deployment."""
import sqlite3, os, time, secrets, hashlib, json
from contextlib import contextmanager
from pathlib import Path

DB=Path(os.getenv("DEUTSCHVERSE_DB", str(Path(__file__).parent/"data"/"deutschverse.sqlite3")))
def now():return int(time.time())
@contextmanager
def connect():
    DB.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(DB,timeout=15)
    c.row_factory=sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    c.execute("PRAGMA busy_timeout=15000")
    try:
        yield c
        c.commit()
    except:
        c.rollback()
        raise
    finally:c.close()

def init():
    with connect() as c:
        c.execute("PRAGMA journal_mode=WAL")
        c.executescript("""
        CREATE TABLE IF NOT EXISTS profiles(id TEXT PRIMARY KEY, name TEXT NOT NULL, token_hash TEXT NOT NULL, avatar TEXT NOT NULL, created INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS attempts(id INTEGER PRIMARY KEY, profile TEXT NOT NULL REFERENCES profiles(id), topic TEXT NOT NULL, correct INTEGER NOT NULL, total INTEGER NOT NULL, seconds INTEGER NOT NULL, created INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS rooms(code TEXT PRIMARY KEY, host TEXT NOT NULL REFERENCES profiles(id), title TEXT NOT NULL, game TEXT NOT NULL, cap INTEGER NOT NULL CHECK(cap BETWEEN 2 AND 5), seed INTEGER NOT NULL, state TEXT NOT NULL CHECK(state IN ('waiting','playing','finished')), created INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS members(code TEXT NOT NULL REFERENCES rooms(code), profile TEXT NOT NULL REFERENCES profiles(id), joined INTEGER NOT NULL, score INTEGER, correct INTEGER, total INTEGER, elapsed REAL, PRIMARY KEY(code,profile));
        CREATE TABLE IF NOT EXISTS room_progress(code TEXT NOT NULL, profile TEXT NOT NULL, answered INTEGER NOT NULL, correct INTEGER NOT NULL, total INTEGER NOT NULL, score INTEGER NOT NULL, elapsed REAL NOT NULL, updated INTEGER NOT NULL, PRIMARY KEY(code,profile), FOREIGN KEY(code,profile) REFERENCES members(code,profile));
        """)
def create_profile(name,avatar):
    name=name.strip()[:32]
    if not name:raise ValueError("Enter a display name.")
    pid=secrets.token_urlsafe(9); token=secrets.token_urlsafe(18)
    with connect() as c:c.execute("INSERT INTO profiles VALUES(?,?,?,?,?)",(pid,name,hashlib.sha256(token.encode()).hexdigest(),avatar,now()))
    return pid,token
def login(token):
    with connect() as c:
        row=c.execute("SELECT id FROM profiles WHERE token_hash=?",(hashlib.sha256(token.strip().encode()).hexdigest(),)).fetchone()
        return row["id"] if row else None
def profile(pid):
    with connect() as c:r=c.execute("SELECT id,name,avatar FROM profiles WHERE id=?",(pid,)).fetchone()
    return dict(r) if r else None
def record(pid,topic,correct,total,seconds=0):
    if total<=0 or not 0<=correct<=total:return
    with connect() as c:c.execute("INSERT INTO attempts(profile,topic,correct,total,seconds,created) VALUES(?,?,?,?,?,?)",(pid,topic,correct,total,max(0,min(int(seconds),7200)),now()))
def attempts(pid):
    with connect() as c:return [dict(r) for r in c.execute("SELECT * FROM attempts WHERE profile=? ORDER BY created DESC,id DESC",(pid,))]
def new_room(pid,title,game,cap):
    if not 2<=cap<=5:raise ValueError("Room size must be 2–5.")
    title=title.strip()[:40] or "Study room"
    with connect() as c:
        for _ in range(10):
            code=secrets.token_hex(4).upper()
            if not c.execute("SELECT 1 FROM rooms WHERE code=?",(code,)).fetchone():break
        c.execute("INSERT INTO rooms VALUES(?,?,?,?,?,?,?,?)",(code,pid,title,game,cap,secrets.randbelow(2**31),"waiting",now()))
        c.execute("INSERT INTO members(code,profile,joined) VALUES(?,?,?)",(code,pid,now()))
    return code
def join_room(pid,code):
    code=code.strip().upper()
    with connect() as c:
        c.execute("BEGIN IMMEDIATE")
        room=c.execute("SELECT * FROM rooms WHERE code=?",(code,)).fetchone()
        if not room:raise ValueError("Room not found. Check the code.")
        if c.execute("SELECT 1 FROM members WHERE code=? AND profile=?",(code,pid)).fetchone():return code
        if room["state"]!="waiting":raise ValueError("The game has already started.")
        if c.execute("SELECT COUNT(*) FROM members WHERE code=?",(code,)).fetchone()[0]>=room["cap"]:raise ValueError("This room is full.")
        c.execute("INSERT INTO members(code,profile,joined) VALUES(?,?,?)",(code,pid,now()))
    return code
def rename_room(pid,code,title):
    with connect() as c:
        c.execute("UPDATE rooms SET title=? WHERE code=? AND host=? AND state='waiting'",(title.strip()[:40] or "Study room",code,pid))
def start_room(pid,code):
    with connect() as c:
        c.execute("BEGIN IMMEDIATE")
        r=c.execute("SELECT * FROM rooms WHERE code=?",(code,)).fetchone()
        if not r or r["host"]!=pid or r["state"]!="waiting":raise ValueError("Only the host can start a waiting room.")
        if c.execute("SELECT COUNT(*) FROM members WHERE code=?",(code,)).fetchone()[0]<2:raise ValueError("At least two players must join.")
        c.execute("UPDATE rooms SET state='playing' WHERE code=?",(code,))
def room_info(pid,code):
    with connect() as c:
        if not c.execute("SELECT 1 FROM members WHERE code=? AND profile=?",(code,pid)).fetchone():return None,[]
        r=c.execute("SELECT * FROM rooms WHERE code=?",(code,)).fetchone()
        members=[dict(x) for x in c.execute("SELECT m.*,p.name,p.avatar,rp.answered AS live_answered,rp.correct AS live_correct,rp.total AS live_total,rp.score AS live_score,rp.elapsed AS live_elapsed FROM members m JOIN profiles p ON m.profile=p.id LEFT JOIN room_progress rp ON rp.code=m.code AND rp.profile=m.profile WHERE m.code=? ORDER BY COALESCE(m.score,rp.score,0) DESC,m.joined",(code,))]
        return dict(r),members
def submit(pid,code,correct,total,score,elapsed):
    with connect() as c:
        c.execute("BEGIN IMMEDIATE")
        r=c.execute("SELECT state FROM rooms WHERE code=?",(code,)).fetchone()
        if not r or r["state"]!="playing":return False
        cur=c.execute("UPDATE members SET score=?,correct=?,total=?,elapsed=? WHERE code=? AND profile=? AND score IS NULL",(score,correct,total,max(0,min(7200,elapsed)),code,pid))
        if not cur.rowcount:return False
        if not c.execute("SELECT 1 FROM members WHERE code=? AND score IS NULL",(code,)).fetchone():
            c.execute("UPDATE rooms SET state='finished' WHERE code=?",(code,))
        return True

def save_progress(pid,code,answered,correct,total,score,elapsed):
    """Record a validated partial round result; never changes final result fields."""
    if not 0<=correct<=answered<=total or total<=0:return False
    with connect() as c:
        c.execute("BEGIN IMMEDIATE")
        member=c.execute("SELECT m.score,r.state FROM members m JOIN rooms r ON r.code=m.code WHERE m.code=? AND m.profile=?",(code,pid)).fetchone()
        if not member or member["state"]!="playing" or member["score"] is not None:return False
        c.execute("""INSERT INTO room_progress(code,profile,answered,correct,total,score,elapsed,updated)
                     VALUES(?,?,?,?,?,?,?,?)
                     ON CONFLICT(code,profile) DO UPDATE SET answered=excluded.answered,correct=excluded.correct,total=excluded.total,score=excluded.score,elapsed=excluded.elapsed,updated=excluded.updated
                     WHERE excluded.answered>=room_progress.answered""",
                  (code,pid,answered,correct,total,score,max(0,min(7200,elapsed)),now()))
        return True
