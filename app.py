"""DeutschVerse A1 — run: python -m streamlit run app.py"""
import streamlit as st
import pandas as pd
import time, random, secrets, html, math
from datetime import datetime
import course as c
import storage as db
from arcade import interactive
from games import GAMES,AVATARS,make_game,grade_game,bot_scores
from tutor import ask,generate_readings

st.set_page_config(page_title="DeutschVerse | Learn German",page_icon="🌿",layout="wide",initial_sidebar_state="expanded")
db.init()
S=st.session_state
S.setdefault("page","home")
S.setdefault("seed",secrets.randbelow(2**31))
S.setdefault("practice",{})
S.setdefault("chat",[])
S.setdefault("processed",set())
S.setdefault("room_code",None)
def go(page):
    S.page=page
def reset_seed():
    S.seed=secrets.randbelow(2**31)
def refresh_set(page):
    S.practice.pop(page,None)
    reset_seed()
def open_page(page):
    go(page);st.rerun()
def esc(x):return html.escape(str(x))
def speaker(text,key,repeat=False):
    interactive("speech",key=key,text=text,repeat=repeat)
def translate(text,key):
    if st.toggle("Translate to English",key=key):
        st.info(text)
def pair(de,en,key,repeat=False):
    st.markdown(f"**{de}**")
    speaker(de,"speak_"+key,repeat)
    translate(en,"trans_"+key)
def hero(title,subtitle,eyebrow="DEUTSCHVERSE · A1"):
    st.markdown(f'<section class="dvhero"><div class="eyebrow">{esc(eyebrow)}</div><h1>{esc(title)}</h1><p>{esc(subtitle)}</p><div class="heroart">✦</div></section>',unsafe_allow_html=True)
def section(title,detail=None):
    st.markdown(f"### {title}")
    if detail:st.caption(detail)
def nav(label,page):
    st.button(label,key="nav_"+page,use_container_width=True,type="primary" if S.page==page else "secondary",on_click=go,args=(page,))
def require_profile():
    if not S.get("pid") or not db.profile(S.pid):
        pid,token=db.create_profile("Learner","🦊")
        S.pid=pid;S.token=token
require_profile()
P=db.profile(S.pid)
history=db.attempts(S.pid)
st.markdown("""<style>
[data-testid=stAppViewContainer]{background:radial-gradient(ellipse at 90% 0%,#e4f1e7,transparent 42%),#f9fbf9}
[data-testid=stSidebar]{background:#18382e;color:#ecf6ef}
[data-testid=stSidebar] [data-testid=stMarkdownContainer], [data-testid=stSidebar] label,[data-testid=stSidebar] p,[data-testid=stSidebar] span,[data-testid=stSidebar] summary{color:#ecf6ef}
[data-testid=stSidebar] button{background:#23483b;color:#edf6f0;border:1px solid #3b6251;justify-content:flex-start!important;border-radius:10px}
[data-testid=stSidebar] button[kind=primary]{background:#84cb9c;color:#17382e;border-color:#84cb9c}
[data-testid=stSidebar] button[kind=primary] p{color:#17382e}
[data-testid=stSidebar] input{color:#182d28}
.block-container{padding-top:2.1rem;max-width:1220px;padding-bottom:3rem}
.dvhero{position:relative;overflow:hidden;padding:28px 30px;border-radius:22px;background:linear-gradient(117deg,#24503f 5%,#39775f 65%,#6ba783);color:#fff;margin-bottom:20px;box-shadow:0 9px 24px #224e3d19}
.dvhero h1{margin:8px 0;color:white;font-size:clamp(29px,4vw,44px);line-height:1.12;max-width:80%;font-weight:780;letter-spacing:-1px}
.dvhero p{font-size:16px;color:#e7f4e8;max-width:75%;margin:6px 0 2px}.eyebrow{font-size:11px;letter-spacing:2px;font-weight:700;color:#bce9c6}
.heroart{position:absolute;right:3%;top:-13%;color:#ffffff21;font-size:180px;line-height:1.3;pointer-events:none}
[data-testid=stMetric]{background:#fff;border:1px solid #dceade;padding:14px;border-radius:15px}
[data-testid=stVerticalBlockBorderWrapper]{background:#fff;border-color:#dbe9de!important;border-radius:15px}
.stButton button{border-radius:10px}.stTabs [data-baseweb=tab-list]{gap:12px}.stTabs [data-baseweb=tab]{font-weight:650}
.lesson-tag{display:inline-block;padding:4px 10px;border-radius:99px;background:#e8f3e8;font-size:12px;color:#306144}
.gameicon{font-size:44px;line-height:1.1;margin-bottom:8px}
.dvword{font-size:24px;font-weight:750;margin:0}.dvsub{color:#5b7768;font-size:13px}
</style>""",unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🌿 DeutschVerse")
    st.caption("Learn German • A1 foundations")
    st.markdown(f"**{P['avatar']} {esc(P['name'])}**")
    nav("🏡  Dashboard","home")
    nav("🔤  Alphabets & sounds","alphabet")
    nav("🔢  Numbers & time","numbers")
    nav("🪪  Vocabulary","words")
    with st.expander("📚 A1 · Course & grammar",expanded=S.page in c.LESSON_MAP):
        for i,(k,title,_,_) in enumerate(c.LESSONS,1):nav(f"{i:02d}  {title}",k)
    nav("📖  Reading & stories","reading")
    nav("🎙  Pronunciation lab","pronunciation")
    nav("✍️  Writing & composition","composition")
    nav("📝  A1 Mock tests","mock")
    nav("🎮  Game arcade","games")
    nav("👥  Friend rooms","rooms")
    nav("🤖  AI tutor","tutor")
    nav("📈  My progress","progress")
    nav("⚙️  My profile","profile")
    st.divider()
    st.caption("A2 · B1 · B2 — coming in later phases")

def stats():
    total=sum(r["total"] for r in history);correct=sum(r["correct"] for r in history)
    completed=len({r["topic"] for r in history if r["topic"] in c.LESSON_MAP and r["correct"]/r["total"]>=.75})
    return total,correct,completed
def dashboard():
    hero("Hallo, "+P["name"]+"!","Your German adventure begins here. One small lesson, one big step.")
    total,correct,completed=stats()
    cols=st.columns(4)
    cols[0].metric("Grammar mastered",f"{completed}/{len(c.LESSONS)}")
    cols[1].metric("Practice answers",total)
    cols[2].metric("Accuracy",f"{round(correct/total*100) if total else 0}%")
    cols[3].metric("Practice minutes",round(sum(r["seconds"] for r in history)/60))
    done={r["topic"] for r in history if r["correct"]/r["total"]>=.75}
    nxt=next((k for k,*_ in c.LESSONS if k not in done),c.LESSONS[-1][0])
    l,r=st.columns([2,1])
    with l:
        with st.container(border=True):
            st.markdown("#### Your next lesson")
            st.markdown("## "+c.LESSON_MAP[nxt][0])
            st.progress(completed/len(c.LESSONS),text=f"{completed} of {len(c.LESSONS)} grammar lessons mastered at 75%+")
            if st.button("Continue learning →",type="primary",use_container_width=True):open_page(nxt)
    with r:
        with st.container(border=True):
            st.markdown("#### 🤖 Need help?")
            st.write("Ask your German tutor about grammar, vocabulary or a sentence.")
            if st.button("Open AI tutor",use_container_width=True):open_page("tutor")
    section("Explore your learning path")
    cards=[("🔤","Alphabet & sounds","30 characters and pronunciation","alphabet"),("🔢","Numbers & time","0–9999, clock and age","numbers"),("🪪","Vocabulary",f"{len(c.ALL_WORDS)} categorized words & phrases","words"),("📚","Grammar","24 lessons with exercises",nxt),("📖","Read & listen","New sentences, paragraphs and stories","reading"),("🎙","Pronunciation","Listen, slow down, repeat","pronunciation"),("📝","Mock exams","Three practice stages","mock"),("🎮","Arcade","10 original language games","games"),("👥","Friend rooms","2–5 players, shared scoreboard","rooms")]
    for i in range(0,len(cards),3):
        for col,(icon,title,desc,page) in zip(st.columns(3),cards[i:i+3]):
            with col:
                with st.container(border=True):
                    st.markdown(f'<div class="gameicon">{icon}</div>',unsafe_allow_html=True)
                    st.markdown(f"**{title}**");st.caption(desc)
                    if st.button("Explore →",key="home_"+page+title,use_container_width=True):open_page(page)

def build_state(topic,questions,config):
    state=S.practice.get(topic)
    if not state or state["config"]!=config:
        state=dict(config=config,questions=questions,index=0,answers=[],started=time.time(),saved=False,nonce=secrets.token_hex(4))
        S.practice[topic]=state
    return state
def quiz(topic,questions,config="",allow_new=True):
    state=build_state(topic,questions,config)
    qs=state["questions"];i=state["index"];nonce=state["nonce"]
    if not qs:
        st.warning("No questions available for this topic.");return
    n=len(qs)
    if i>=n:
        correct=sum(a["correct"] for a in state["answers"])
        if not state["saved"]:
            db.record(S.pid,topic,correct,n,time.time()-state["started"]);state["saved"]=True
        st.success(f"Session complete! {correct}/{n} correct · {round(100*correct/n)}%")
        st.progress(correct/n)
        for j,a in enumerate(state["answers"]):
            item=qs[j]
            with st.expander(f"{'✓' if a['correct'] else '✗'} {j+1}. {item['prompt']}"):
                st.write("Your answer:",a["given"]);st.write("Correct answer:",item["answer"]);st.write(item["explanation"])
                if item.get("de"):pair(item["de"],item.get("en",""),f"review_{topic}_{nonce}_{j}")
        if allow_new and st.button("Generate a new set",key=f"new_end_{topic}",type="primary"):
            S.practice.pop(topic,None);reset_seed();st.rerun()
        return
    item=qs[i];st.progress(i/n,text=f"Question {i+1} of {n}")
    st.markdown("#### "+item["prompt"])
    st.caption("Try the question first. Translation and completed-sentence audio are available after checking.")
    checked=len(state["answers"])>i
    key=f"q_{topic}_{nonce}_{i}"
    if item.get("kind")=="type" or not item.get("choices"):
        given=st.text_input("Your answer",key=key,disabled=checked)
    else:
        given=st.radio("Choose your answer",item["choices"],index=None,key=key,disabled=checked)
    if not checked:
        if st.button("Check answer",key="check_"+key,type="primary",disabled=not given):
            is_correct= " ".join(str(given).strip().casefold().split())==" ".join(item["answer"].strip().casefold().split())
            state["answers"].append({"given":given,"correct":is_correct});st.rerun()
    else:
        a=state["answers"][i]
        (st.success if a["correct"] else st.error)("Correct!" if a["correct"] else f"Not quite. Correct answer: {item['answer']}")
        st.markdown("**Why?** "+item["explanation"])
        if item.get("de"):pair(item["de"],item.get("en",""),"after_"+key)
        if st.button("Next question →" if i<n-1 else "See results",key="next_"+key,type="primary"):
            state["index"]+=1;st.rerun()
    if allow_new and st.button("Refresh questions (restart session)",key="refresh_"+topic):
        S.practice.pop(topic,None);reset_seed();st.rerun()

def alphabet():
    hero("Alphabets & sounds","Learn all 26 letters, the three umlauts, and ß.")
    tabs=st.tabs(["Alphabet","Sound patterns","Practice"])
    with tabs[0]:
        group=st.selectbox("Choose a letter group",["A–F","G–L","M–R","S–Z","Ä Ö Ü ß"])
        chunks=[c.ALPHABET[:6],c.ALPHABET[6:12],c.ALPHABET[12:18],c.ALPHABET[18:26],c.ALPHABET[26:]]
        for row in chunks[["A–F","G–L","M–R","S–Z","Ä Ö Ü ß"].index(group)]:
            letter,tip,de,en=row
            with st.container(border=True):
                st.markdown(f"### {letter} · {letter.lower()}")
                st.caption("Approximate letter name: "+tip)
                speaker(letter,"letter_"+letter)
                pair(de.strip(),en,"alpha_"+letter,True)
    with tabs[1]:
        st.caption("Approximations are not substitutes for German audio; dialects can vary.")
        for i,(pat,de,tip,en) in enumerate(c.SOUNDS):
            with st.expander(f"{pat} · {de}",expanded=i==0):
                st.write(tip);pair(de,en,f"sound_{i}",True)
    with tabs[2]:quiz("alphabet",c.build_practice("alphabet",S.seed,12),str(S.seed))

def numbers():
    hero("Numbers & time","Build numbers from zero to thousands, and learn to tell the time.")
    tabs=st.tabs(["Learn","Clock & dates","Practice"])
    with tabs[0]:
        st.markdown("**21–99:** unit + und + ten. 27 = sieben + und + zwanzig. Unlike English, the unit comes first. The ones digit 1 becomes **ein** in compounds.")
        st.info("Exceptions: sechzehn, siebzehn, zwanzig, dreißig, sechzig, siebzig.")
        n=st.number_input("Type any number from 0 to 9999",min_value=0,max_value=9999,value=27)
        pair(c.number(n),str(n),f"number_{n}",True)
        st.dataframe(pd.DataFrame({"Number":[*range(0,21),30,40,50,60,70,80,90,100,1000],"German":[c.number(x) for x in [*range(0,21),30,40,50,60,70,80,90,100,1000]]}),hide_index=True,use_container_width=True)
        age=st.number_input("Age practice",1,120,31)
        pair("Ich bin ein Jahr alt." if age==1 else f"Ich bin {c.number(age)} Jahre alt.",f"I am {age} year"+("" if age==1 else "s")+" old.",f"age_{age}",True)
    with tabs[1]:
        h=st.slider("Hour",0,23,8);m=st.slider("Minute",0,59,30)
        phrase=f"Es ist {c.number(h) if h!=1 else 'ein'} Uhr"+(" "+c.number(m) if m else "")+"."
        pair(phrase,f"It is {h:02d}:{m:02d}.",f"time_{h}_{m}",True)
        st.write("Informal examples: halb drei = 2:30, Viertel nach zwei = 2:15, Viertel vor drei = 2:45.")
        st.write("Days: am Montag; Months: im Mai; Clock time: um acht Uhr.")
        if st.button("Open full time lesson"):open_page("time")
    with tabs[2]:quiz("numbers",c.build_practice("numbers",S.seed,15),str(S.seed))

def vocab():
    hero("Vocabulary studio","Learn words with articles, plural forms, visual cues, and pronunciation.")
    category=st.selectbox("Topic",["All topics"]+list(c.WORDS));words=c.ALL_WORDS if category=="All topics" else c.WORDS[category]
    tab,practice=st.tabs(["Word cards","Practice"])
    with tab:
        search=st.text_input("Search German or English",placeholder="e.g. Apfel / apple")
        pool=[w for w in words if search.lower() in (w.de+" "+w.en).lower()]
        if st.button("🔄 Refresh word cards"):reset_seed();st.rerun()
        order=random.Random(S.seed).sample(pool,len(pool))
        if pool:
            page=st.number_input("Card page",1,max(1,(len(pool)+5)//6),1,key="vpage_"+category+str(len(pool)))
            sample=order[(page-1)*6:page*6]
            for i,w in enumerate(sample):
                with st.container(border=True):
                    st.markdown(f'<div class="dvword">{esc(w.icon or "🪪")} {esc(w.de)}</div>',unsafe_allow_html=True)
                    if w.plural.strip():st.caption("Plural: "+w.plural);speaker(w.plural,f"plural_{w.de}")
                    speaker(w.de,f"vocab_{w.de}",True);translate(w.en,"transword_"+w.de)
        else:st.info("No matching words.")
    with practice:quiz("words",c.shuffled(c.word_questions(words),S.seed,15),f"{S.seed}_{category}")

def lesson(topic):
    title,theory,examples=c.LESSON_MAP[topic]
    index=[k for k,*_ in c.LESSONS].index(topic)
    hero(title,"Read the rule, listen to examples, then apply what you have learned.",f"A1 · Lesson {index+1} / {len(c.LESSONS)}")
    learn,pr=st.tabs(["Theory & examples","Practice"])
    with learn:
        st.markdown(theory)
        if topic=="pronouns":
            st.dataframe(pd.DataFrame(c.PRONOUNS,columns=["Nominative","English","Accusative","Dative"]),hide_index=True,use_container_width=True)
        if topic in ("sein_haben","regular","irregular","modal"):
            keys={"sein_haben":["sein","haben","werden"],"regular":["lernen","arbeiten","heißen"],"irregular":["lesen","essen","fahren","sprechen","sehen","nehmen","geben"],"modal":["können","müssen","wollen","dürfen","sollen","möchten","mögen"]}[topic]
            st.dataframe(pd.DataFrame({"Subject":c.SUBJECTS,**{k:c.VERBS[k] for k in keys}}),hide_index=True,use_container_width=True)
        if topic in ("articles","accusative","dative","demonstratives"):
            table=pd.DataFrame(c.ARTICLES).T
            table.columns=["Masculine","Feminine","Neuter","Plural"]
            st.caption("Definite articles · Genitive shown for reference (advanced practice later)")
            st.table(table)
            st.caption("Memory aid from your notes")
            st.table(pd.DataFrame([["R","E","S","E"],["N","E","S","E"],["M","R","M","N"],["S","R","S","R"]],index=["Nominative","Accusative","Dative","Genitive"],columns=table.columns))
            if topic!="demonstratives":st.table(pd.DataFrame(c.INDEF).T.rename(columns={"der":"Masculine","die":"Feminine","das":"Neuter"}))
        section("Worked examples")
        for i,(de,en) in enumerate(examples):
            with st.container(border=True):pair(de,en,f"example_{topic}_{i}",True)
        section("Try it in context")
        for item in c.shuffled(c.grammar_bank(topic),S.seed,3):
            with st.expander(item["prompt"]):
                st.write("Answer: "+item["answer"]);st.write(item["explanation"])
                pair(item["de"],item["en"],f"worked_{topic}_{item['prompt']}")
        st.caption("Open the Practice tab to answer questions and get feedback.")
    with pr:
        num=st.select_slider("Practice set length",options=[5,10,15,20],value=10,key=f"length_{topic}")
        bank=c.build_practice(topic,S.seed,num)
        st.caption(f"{len(c.grammar_bank(topic))} available exercises for this topic; the selected set samples distinct prompts.")
        quiz(topic,bank,f"{S.seed}_{num}")
    left,right=st.columns(2)
    if index>0:
        with left:
            if st.button("← Previous lesson",use_container_width=True):open_page(c.LESSONS[index-1][0])
    with right:
        if st.button("Next lesson →" if index<len(c.LESSONS)-1 else "A1 Mock tests →",type="primary",use_container_width=True):open_page(c.LESSONS[index+1][0] if index<len(c.LESSONS)-1 else "mock")

def reading():
    hero("Reading adventures","Fresh sentences, everyday stories, dialogues and paragraph cloze.")
    mode=st.selectbox("Reading type",["Sentences","Paragraphs","Stories","Dialogues","Fill in the story"])
    if st.button("🔄 Generate fresh content",type="primary"):
        reset_seed();S.practice.pop("reading_cloze",None);S.pop("ai_readings",None);st.rerun()
    if mode!="Fill in the story":
        if st.button("✨ Generate new reading with Gemini",help="Optional. Uses your configured API and may incur cost."):
            if time.time()-S.get("last_ai_request",0)<8:st.warning("Please wait a few seconds.")
            else:
                S.last_ai_request=time.time()
                with st.spinner("Generating A1 reading…"):
                    items,error=generate_readings(mode)
                if error:st.warning(error)
                else:
                    reset_seed();S.ai_readings=(mode,items);st.rerun()
    if mode=="Fill in the story":
        quiz("reading_cloze",c.build_practice("cloze",S.seed,15),str(S.seed));return
    content=c.read_set(S.seed,{"Sentences":"sentence","Paragraphs":"paragraph","Stories":"story","Dialogues":"dialogue"}[mode],6)
    if S.get("ai_readings") and S.ai_readings[0]==mode:
        st.warning("AI-generated A1 reading. Translations and language accuracy may need teacher review.")
        content=S.ai_readings[1]
    for i,x in enumerate(content):
        with st.container(border=True):
            st.markdown(f"### {i+1}. {x['title']}")
            st.write(x["de"]);speaker(x["de"],f"read_{S.seed}_{mode}_{i}",True)
            translate(x["en"],f"readtrans_{S.seed}_{mode}_{i}")
            item=x["questions"][0]
            opts=item["choices"][:];random.Random(S.seed+i).shuffle(opts)
            ans=st.radio(item["prompt"],opts,index=None,key=f"readq_{S.seed}_{mode}_{i}")
            if st.button("Check comprehension",key=f"readcheck_{S.seed}_{mode}_{i}",disabled=not ans or f"checked_{S.seed}_{mode}_{i}" in S):
                S[f"checked_{S.seed}_{mode}_{i}"]=ans
                db.record(S.pid,"reading",int(ans==item["answer"]),1)
                st.rerun()
            checked=S.get(f"checked_{S.seed}_{mode}_{i}")
            if checked:
                (st.success if checked==item["answer"] else st.error)(f"{'Correct!' if checked==item['answer'] else 'Correct answer: '+item['answer']} {item['explanation']}")

def pronunciation():
    hero("Pronunciation lab","Listen, repeat aloud, and receive word-level recognition feedback with pronunciation tips.")
    topic=st.selectbox("Practice sound",["Everyday words","Sentences","Sound pairs"])
    if st.button("Refresh speaking cards"):reset_seed();st.rerun()
    if topic=="Everyday words": items=[(x.de,x.en) for x in random.Random(S.seed).sample(c.ALL_WORDS,8)]
    elif topic=="Sentences":items=[(x["de"],x["en"]) for x in c.read_set(S.seed,"sentence",8)]
    else:items=[(x[1],x[3]) for x in c.SOUNDS]
    st.info("Listen to the German model, speak, and compare the recognized words. You receive practice tips based on the target text, not an acoustic accent or phoneme score. Your browser or speech provider may process microphone audio online; no Gemini request is made by this feature.")
    for i,(de,en) in enumerate(items):
        with st.container(border=True):pair(de,en,f"pron_{topic}_{S.seed}_{i}",True)

def composition():
    hero("Writing & composition","Build independent German sentences and short personal messages.")
    tabs=st.tabs(["Writing prompts","Sentence completion"])
    with tabs[0]:
        task_idx=st.selectbox("Choose a writing situation",range(len(c.WRITING_TASKS)),format_func=lambda i:c.WRITING_TASKS[i][0])
        task,model,en=c.WRITING_TASKS[task_idx];st.write(task)
        draft=st.text_area("Write your German response",height=160,key=f"composition_{task_idx}")
        if st.button("Compare with model answer",disabled=not draft):S[f"model_{task_idx}"]=True
        if S.get(f"model_{task_idx}"):
            st.markdown("#### Model response");pair(model,en,f"writing_model_{task_idx}")
            st.markdown("Check: greeting, information requested, correct verb position, noun capitalization, ending. Different correct answers are possible.")
            if st.button("Ask AI to review my writing",key="review_writing"):
                S["tutor_message"]="Review this A1 writing with simple explanations and corrected German: "+draft;open_page("tutor")
    with tabs[1]:quiz("composition_cloze",c.build_practice("cloze",S.seed,20),str(S.seed))

def mock():
    hero("A1 Mock test center","Build confidence through progressively tougher practice. These are original practice tasks, not official certification exams.")
    stage=st.radio("Choose stage",["1 · Foundations","2 · Applied grammar","3 · Context challenge"],horizontal=True)
    difficulty=int(stage[0]);n=[20,30,40][difficulty-1]
    st.caption("Guided mock: each answer is explained. Complete the writing and speaking practice below as well.")
    t1,t2,t3,t4=st.tabs(["Reading & grammar","Listening","Writing","Speaking"])
    with t1:quiz("mock",c.build_practice("mock",S.seed,n,difficulty),f"{S.seed}_{difficulty}")
    with t2:
        items=random.Random(S.seed+difficulty).sample(c.ALL_WORDS,5)
        for i,w in enumerate(items):
            with st.container(border=True):
                st.write(f"Listening question {i+1} — choose the meaning.")
                speaker(w.de,f"mocklisten_{S.seed}_{i}")
                opts=[w.en]+[x.en for x in c.ALL_WORDS if x.en!=w.en][:3];random.Random(S.seed+i).shuffle(opts)
                a=st.radio("Meaning",opts,index=None,key=f"listena_{S.seed}_{i}")
                if st.button("Check",key=f"listencheck_{S.seed}_{i}",disabled=not a or f"listenc_{S.seed}_{i}" in S):
                    S[f"listenc_{S.seed}_{i}"]=a
                    db.record(S.pid,"listening",int(a==w.en),1)
                    st.rerun()
                if f"listenc_{S.seed}_{i}" in S:
                    (st.success if S[f"listenc_{S.seed}_{i}"]==w.en else st.error)(f"{w.de} = {w.en}")
    with t3:
        st.write("Complete one short written message and compare it with the model. This is a self-assessed skill, not a scored exam.")
        if st.button("Open writing center"):open_page("composition")
    with t4:
        st.write("Practice introducing yourself, asking a question and describing your day aloud.")
        if st.button("Open speaking lab"):open_page("pronunciation")

def show_leaderboard(rows):
    rows=sorted(rows,key=lambda x:(-(x.get("score") if x.get("score") is not None else x.get("live_score") or 0),x.get("score") is None,x.get("elapsed") or x.get("live_elapsed") or 0))
    st.markdown("### Match leaderboard")
    data=[]
    for idx,x in enumerate(rows,1):
        final=x.get("score") is not None
        score=x.get("score") if final else x.get("live_score")
        elapsed=x.get("elapsed") if final else x.get("live_elapsed")
        answered=x.get("live_answered") or 0
        total=x.get("live_total") or x.get("total")
        progress="Finished" if final else (f"{answered}/{total} answers" if total else "Getting ready")
        data.append({"Position":str(idx),"Player":x["avatar"]+" "+x["name"],"Language points":score or 0,"Correct":x.get("correct") if final else x.get("live_correct"),"Status":progress,"Time (s)":round(elapsed,1) if elapsed is not None else None})
    st.dataframe(pd.DataFrame(data),hide_index=True,use_container_width=True)
    if data:st.bar_chart(pd.DataFrame(data).set_index("Player")["Language points"],horizontal=True)

def play_game(game,seed,match_id,room=None,bot=False):
    icon,title,desc=GAMES[game]
    from games import game_total, answered_units
    rounds=make_game(game,seed)
    language_total=game_total(rounds)
    rivals=[]
    if room:
        info,members=db.room_info(S.pid,room)
        rivals=[{k:m.get(k) for k in ("profile","name","avatar","score","live_score","live_answered")} for m in members if m["profile"]!=S.pid]
    result=interactive("game",key="game_"+match_id,game=game,rounds=rounds,match_id=match_id,title=title,avatar=P["avatar"],character=AVATARS.get(P["avatar"],"Guide"),seed=seed,room=bool(room),rivals=rivals,bots=bot_scores(seed,language_total) if bot else [])
    if isinstance(result,dict) and result.get("match_id")==match_id:
        answers=result.get("answers",[])
        if not isinstance(answers,list):return
        a,b,score=grade_game(game,seed,result);elapsed=result.get("elapsed",0)
        if not isinstance(elapsed,(int,float)) or not math.isfinite(elapsed):elapsed=0
        if result.get("event")=="progress":
            if room and len(answers)<=len(rounds):
                db.save_progress(S.pid,room,answered_units(rounds,answers),a,b,score,elapsed)
            return
        if result.get("event")!="finish" or len(answers)!=len(rounds):return
        if match_id not in S.processed:
            S.processed.add(match_id)
            if room:
                db.save_progress(S.pid,room,b,a,b,score,elapsed)
                db.submit(S.pid,room,a,b,score,elapsed)
            db.record(S.pid,"game_"+game,a,b,elapsed)
        st.success(f"Completed {title}: {a}/{b} correct · {score} points")
        if not room:
            results=[{"name":P["name"],"avatar":P["avatar"],"score":score,"correct":a,"elapsed":elapsed}]
            if bot:results+=bot_scores(seed,b)
            show_leaderboard(results)
            if st.button("Return to arcade",type="primary"):
                S.pop("solo",None);st.rerun()

def arcade_page():
    from pathlib import Path
    hero("DeutschVerse Arcade 2.1","Play original animated 3D worlds, action challenges and puzzles. Every stage teaches German A1.")
    if S.get("solo"):
        g,seed,mid,bot=S.solo
        if g not in GAMES:S.pop("solo",None);st.rerun()
        st.caption(GAMES[g][2])
        if st.button("← Exit match"):S.pop("solo",None);st.rerun()
        play_game(g,seed,mid,bot=bot);return
    bot=st.toggle("Compete against simulated bots",value=True,help="Visible animated local opponents in supported action worlds and simulated score benchmarks. Friend rooms have separate live score competition.")
    st.caption("Keyboard and touch controls · 7 WebGL 3D action games · 3 animated puzzle games")
    items=list(GAMES.items())
    for i in range(0,len(items),2):
        for col,(key,(icon,title,desc)) in zip(st.columns(2),items[i:i+2]):
            with col:
                with st.container(border=True):
                    preview=Path(__file__).parent/"arcade"/"frontend"/"previews"/(key+".webp")
                    if preview.exists():st.image(str(preview),use_container_width=True)
                    else:st.markdown(f'<div class="gameicon">{icon}</div>',unsafe_allow_html=True)
                    st.markdown(f"#### {title}")
                    st.write(desc)
                    if st.button("Play →",key="play_"+key,use_container_width=True):
                        S.solo=(key,secrets.randbelow(2**31),secrets.token_hex(8),bot);st.rerun()
    if st.button("Play with friends →",type="primary"):open_page("rooms")


@st.fragment(run_every=3)
def watch_lobby(code, previous_state, previous_count):
    room,members=db.room_info(S.pid,code)
    if room and (room["state"]!=previous_state or len(members)!=previous_count):
        st.rerun()
    st.caption("Lobby checks for changes every 3 seconds.")

@st.fragment(run_every=3)
def live_results(code):
    room,members=db.room_info(S.pid,code)
    if room:
        show_leaderboard(members)
        if room["state"]=="finished":st.success("All players have completed the match.")
        else:st.caption("Live round scores refresh every 3 seconds.")

def rooms():
    hero("Private friend rooms","Create a room for 2–5 players. Play the same language challenges in parallel and compare live progress.")
    if not S.room_code:
        a,b=st.columns(2)
        with a:
            with st.container(border=True):
                st.markdown("#### Create a room")
                title=st.text_input("Room name","German Study Club")
                cap=st.select_slider("Maximum players",options=[2,3,4,5],value=5)
                game=st.selectbox("Choose game",list(GAMES),format_func=lambda k:GAMES[k][1])
                if st.button("Create room",type="primary"):
                    S.room_code=db.new_room(S.pid,title,game,cap);st.rerun()
        with b:
            with st.container(border=True):
                st.markdown("#### Join a friend")
                code=st.text_input("Private room code",max_chars=8)
                if st.button("Join room",type="primary"):
                    try:S.room_code=db.join_room(S.pid,code);st.rerun()
                    except ValueError as e:st.error(str(e))
        st.caption("Friends must connect to the same running DeutschVerse server. Share the website address and room code, not your profile recovery key.")
        return
    room,members=db.room_info(S.pid,S.room_code)
    if not room:S.room_code=None;st.rerun()
    st.markdown(f"### {esc(room['title'])}")
    st.code(room["code"],language=None);st.caption(f"{len(members)} / {room['cap']} players · {GAMES[room['game']][1]} · {room['state']}")
    st.write(" · ".join(m["avatar"]+" "+m["name"] for m in members))
    if st.button("Refresh lobby / scores"):st.rerun()
    if room["state"]=="waiting":
        watch_lobby(room["code"],room["state"],len(members))
        if room["host"]==S.pid:
            title=st.text_input("Rename room",room["title"])
            if st.button("Save name"):db.rename_room(S.pid,room["code"],title);st.rerun()
            if st.button("Start match",type="primary",disabled=len(members)<2):
                try:db.start_room(S.pid,room["code"]);st.rerun()
                except ValueError as e:st.error(str(e))
        else:st.info("Waiting for the host to start. The lobby refreshes automatically.")
    elif room["state"]=="playing":
        me=next(m for m in members if m["profile"]==S.pid)
        if me["score"] is None:play_game(room["game"],room["seed"],room["code"]+"_"+S.pid,room=room["code"])
        else:st.success("Your result has been recorded. Refresh to see everyone's results.")
        # Reload after potential submission.
        live_results(room["code"])
    else:show_leaderboard(members)
    if st.button("Back to rooms (keep your seat)"):
        S.room_code=None;st.rerun()

def tutor_page():
    hero("Ask your German tutor","Get help with articles, word order, pronunciation guidance, or writing.")
    st.info("Optional online Gemini tutor. Local lessons and practice remain free to use without an API key. When configured, your tutor message is sent to Google Gemini. Do not include personal or sensitive information.")
    topic=st.selectbox("Topic",["General A1"]+[v[0] for v in c.LESSON_MAP.values()])
    quick=["Explain der, die and das","When do I use einen?","What is the difference between mir and mich?","How do I form a question?"]
    for col,question in zip(st.columns(2),quick[:2]):
        with col:
            if st.button(question,use_container_width=True):S["tutor_message"]=question
    for message in S.chat:
        with st.chat_message(message["role"]):st.markdown(message["content"])
    prompt=st.text_area("Ask your question",key="tutor_message",height=90)
    if st.button("Ask AI",type="primary",disabled=not prompt.strip()):
        if time.time()-S.get("last_ai_request",0)<8:
            st.warning("Please wait a few seconds before asking another question.");return
        S.last_ai_request=time.time()
        with st.spinner("Preparing an explanation…"):
            reply,error=ask(prompt,topic,S.chat)
        if error:st.warning(error)
        else:S.chat.extend([{"role":"user","content":prompt},{"role":"assistant","content":reply}]);st.rerun()
    with st.expander("Offline grammar help"):
        chosen=st.selectbox("Browse topic",list(c.LESSON_MAP),format_func=lambda k:c.LESSON_MAP[k][0])
        st.markdown(c.LESSON_MAP[chosen][1])
        for de,en in c.LESSON_MAP[chosen][2]:st.write(de+" — "+en)
    if st.button("Clear chat"):S.chat=[];st.rerun()

def progress():
    hero("Your learning progress","Track completed practice sessions and accuracy over time.")
    rows=db.attempts(S.pid);total,correct,completed=stats()
    a,b,cc=st.columns(3);a.metric("Questions answered",total);b.metric("Accuracy",f"{round(correct/total*100) if total else 0}%");cc.metric("Lessons mastered",completed)
    if not rows:st.info("Complete a practice session or game to see progress here.");return
    df=pd.DataFrame(rows);df["date"]=pd.to_datetime(df.created,unit="s",utc=True).dt.tz_convert("Asia/Kolkata")
    interval=st.radio("Period",["Daily","Weekly","Monthly"],horizontal=True)
    freq={"Daily":"D","Weekly":"W","Monthly":"ME"}[interval]
    grouped=df.set_index("date").resample(freq).agg({"correct":"sum","total":"sum","seconds":"sum"}).reset_index()
    grouped["accuracy"]=grouped.correct.div(grouped.total.where(grouped.total!=0)).fillna(0)*100
    grouped["minutes"]=grouped.seconds/60
    st.line_chart(grouped.set_index("date")["accuracy"]);st.bar_chart(grouped.set_index("date")["minutes"])
    st.markdown("#### Topic mastery");df["accuracy"]=(df.correct/df.total*100).round()
    df["topic"]=df.topic.map(lambda x:c.LESSON_MAP.get(x,(x.replace("_"," ").title(),))[0])
    st.dataframe(df[["topic","correct","total","accuracy","date"]],hide_index=True,use_container_width=True)

def profile_page():
    hero("Your learning profile","Choose an avatar and keep your progress when using another device.")
    st.write("Current profile:",P["avatar"],P["name"])
    if S.get("token"):
        st.warning("Save this private recovery key. It is shown only in the session that created it. Anyone with the key can access this learning profile.")
        st.code(S.token,language=None)
    a,b=st.columns(2)
    with a:
        with st.container(border=True):
            st.markdown("#### Create new profile")
            name=st.text_input("Display name",max_chars=32)
            avatar=st.selectbox("Character",list(AVATARS),format_func=lambda v:v+" "+AVATARS[v])
            if st.button("Create profile",type="primary",disabled=not name.strip()):
                S.pid,S.token=db.create_profile(name,avatar);S.practice={};S.room_code=None;S.pop("solo",None);S.chat=[];st.rerun()
    with b:
        with st.container(border=True):
            st.markdown("#### Recover existing profile")
            key=st.text_input("Recovery key",type="password")
            if st.button("Sign in",disabled=not key.strip()):
                pid=db.login(key)
                if not pid:st.error("Recovery key not recognized.")
                else:S.pid=pid;S.token=None;S.practice={};S.room_code=None;S.pop("solo",None);S.chat=[];st.rerun()
    st.caption("No email or password required for this local pilot. Public deployment should add proper account authentication and rate limits.")

pages={"home":dashboard,"alphabet":alphabet,"numbers":numbers,"words":vocab,"reading":reading,"pronunciation":pronunciation,"composition":composition,"mock":mock,"games":arcade_page,"rooms":rooms,"tutor":tutor_page,"progress":progress,"profile":profile_page}
if S.page in c.LESSON_MAP:lesson(S.page)
else:pages.get(S.page,dashboard)()
