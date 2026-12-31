"""DeutschVerse Arcade 2: original game modes, deterministic A1 language challenges."""
import random
from course import ALL_WORDS, read_set, q, grammar_bank
GAMES={
"delivery":("🏎️","Alpine Courier Rally","3D racing • steer your electric kart, dodge road markers and collect the correct language cargo."),
"buzzer":("🤖","Robo Rumble","3D friendly arena • run around animated robot dummies and punch the matching vocabulary or grammar target."),
"tiles":("💎","Crystal Cascade","Match-three learning quests • collect vocabulary, remember der/die/das and complete grammar sentences."),
"maze":("🌉","Skybridge Sprint","3D platformer • run, jump and reach the platform carrying the correct German answer."),
"orchard":("🍓","Fruitfall Frenzy","3D catch challenge • run beneath falling fruits and catch the one matching the English clue."),
"launch":("🪐","Orbit Sling Lab","3D projectile challenge • aim, charge and release an energy orb toward moving language beacons."),
"ghost":("🕯️","Lantern Labyrinth","3D exploration • discover new mazes, walk past spirits safely, and deliberately interact with the correct answer."),
"memory":("🃏","Rune Memory Vault","3D-flip memory puzzle • reveal hidden bilingual runes and collect all the matching pairs."),
"builder":("🧩","Sentence Forge","Conveyor word puzzle • drag and snap German blocks into the correct sentence order."),
"listen":("🎧","Echo Range","3D listening action • hear a German word, track airborne targets and fire a harmless pulse at its meaning."),
}
AVATARS={"🦁":"Leo the Lion","🐻":"Bruno the Bear","🐯":"Tara the Tiger","🦅":"Ada the Eagle","👧":"Mia","👦":"Ben","🧒":"Alex","👩":"Lina","👨":"Noah","🦊":"Finn the Fox"}

# Crystal Cascade: each mission contains several independent match-three
# decisions. Its vocabulary is drawn from the course, with singular nouns
# only. English clues are disambiguated and noun genders are never inferred
# from natural gender or a spelling heuristic.
from course import Word
GENDER_NAMES={"der":"masculine","die":"feminine","das":"neuter"}
DEFINITE={
    "nominative":{"der":"der","die":"die","das":"das"},
    "accusative":{"der":"den","die":"die","das":"das"},
    "dative":{"der":"dem","die":"der","das":"dem"},
}
ENDINGS={
    "nominative":{"der":"er","die":"e","das":"es"},
    "accusative":{"der":"en","die":"e","das":"es"},
}
# Extra difficult yet common singular nouns, included even if the old course
# did not list them as vocabulary cards. All gender and plural forms explicit.
EXTRA_GENDER=[Word("das Mädchen","girl","die Mädchen","👧"),Word("der Löffel","spoon","die Löffel","🥄"),Word("die Gabel","fork","die Gabeln","🍴"),Word("das Messer","knife","die Messer","🍴")]
def crystal_nouns():
    words={}
    for w in [*ALL_WORDS,*EXTRA_GENDER]:
        if w.de.startswith(("der ","die ","das ")) and w.de!="die Eltern" and len(w.de)<=22 and w.en:
            words.setdefault(w.de,w)
    return list(words.values())

def gender_tip(w):
    article,noun=w.de.split(" ",1)
    base=f"{w.de} is {GENDER_NAMES[article]} in German. Learn the article and the noun together."
    if noun in {"Mädchen","Brötchen"}:
        base+=" Diminutives ending in -chen are neuter, even when referring to a person."
    elif noun.endswith(("ung","heit","keit","schaft","tion","ität")) and article=="die":
        base+=" The suffix in this word is a useful feminine-gender pattern."
    elif noun=="Krankenhaus":
        base+=" The last noun in this compound is das Haus, so Krankenhaus is also neuter."
    elif noun in {"Sonne","Mond"}:
        base+=" Gender is grammatical: die Sonne (sun), der Mond (moon)."
    if w.plural:base+=f" Plural: {w.plural}."
    return base

def crystal_task(prompt,choices,answer,de,en,explanation,icon="",capital=False):
    assert answer in choices
    return dict(prompt=prompt,choices=list(choices),answer=answer,de=de,en=en,explanation=explanation,icon=icon,capital=capital)

def crystal_mission(title,tasks,template=None,de="",en=""):
    return dict(kind="crystal",prompt=title,tasks=tasks,answer=[t["answer"] for t in tasks],
                template=template,choices=[],de=de or ". ".join(t["de"] for t in tasks),
                en=en or "; ".join(t["en"] for t in tasks),
                explanation="Each correct match earns its own language points. Review the correct forms below.")
def make_crystal(seed):
    r=random.Random(seed)
    pool=crystal_nouns()
    groups={a:[w for w in pool if w.de.startswith(a+" ")] for a in GENDER_NAMES}
    # Introduce three words, then recall their articles from meaning and noun.
    first=[r.choice(groups[a]) for a in GENDER_NAMES];r.shuffle(first)
    vocabulary=[]
    for w in first:
        candidates=[x for x in pool if x.de!=w.de and x.en.casefold()!=w.en.casefold()]
        others=r.sample(candidates,3)
        choices=[w.de,*[x.de for x in others]];r.shuffle(choices)
        vocabulary.append(crystal_task(f"Find the German for: {w.en}",choices,w.de,w.de,w.en,gender_tip(w),w.icon))
    def gender(w):
        article,noun=w.de.split(" ",1)
        return crystal_task(f"___ {noun}  ·  {w.en}",["der","die","das"],article,w.de,w.en,gender_tip(w),w.icon)
    recall=first[:];r.shuffle(recall)
    challenging=[w for w in pool if w.de in {"das Mädchen","das Brötchen","das Krankenhaus","das Messer","die Wohnung","die Zeitung","die Universität","die Sonne","die Gabel","der Mond","der Löffel","der Schlüssel","der Bahnhof"} and w not in first]
    fresh=[]
    for a in GENDER_NAMES:
        candidates=[w for w in challenging if w.de.startswith(a+" ")] or [w for w in groups[a] if w not in first]
        fresh.append(r.choice(candidates if r.random()<.65 else [w for w in groups[a] if w not in first]))
    r.shuffle(fresh)
    # Carefully selected referents avoid weak-masculine noun endings and
    # unidiomatic generated examples. Determiners remain uncapitalized in
    # answer tokens; the sentence template handles initial capitalization.
    people=[("der","Mann","man"),("die","Frau","woman"),("das","Kind","child"),("der","Vater","father"),("die","Mutter","mother"),("das","Mädchen","girl"),("der","Lehrer","teacher"),("die","Lehrerin","teacher")]
    seen=[("der","Hund","dog"),("die","Katze","cat"),("das","Auto","car"),("der","Bus","bus"),("die","Tasche","bag"),("das","Fahrrad","bicycle"),("der","Mann","man"),("die","Frau","woman")]
    gifts=[("der","Apfel","apple"),("die","Banane","banana"),("das","Buch","book"),("der","Stift","pen"),("die","Tasche","bag"),("das","Foto","photo"),("der","Schlüssel","key"),("die","Blume","flower"),("das","Spiel","game")]
    subj=r.choice(people);obj=r.choice([w for w in seen if w[1]!=subj[1]])
    s,sn,se=subj;o,on,oe=obj
    ending1=ENDINGS["nominative"][s];ending2=ENDINGS["accusative"][o]
    de=f"Welch{ending1} {sn} sieht dies{ending2} {on}?"
    en=f"Which {se} sees this {oe}?"
    ending_tasks=[
        crystal_task(f"Blank 1: Welch___ {sn} — subject",["er","e","es","en"],ending1,f"Welch{ending1} {sn}",f"which {se}",f"{s} {sn} is {GENDER_NAMES[s]}; the subject takes nominative. Welch- + {ending1} = Welch{ending1} here."),
        crystal_task(f"Blank 2: dies___ {on} — direct object",["er","e","es","en"],ending2,f"dies{ending2} {on}",f"this {oe}",f"{o} {on} is {GENDER_NAMES[o]}; sehen takes an accusative object. Dies- + {ending2} = dies{ending2}.")
    ]
    subject,recipient=r.sample(people,2);gift=r.choice(gifts)
    template=["",f" {subject[1]} gibt ",f" {recipient[1]} "," "+gift[1]+"."]
    cases=["nominative","dative","accusative"];roles=["subject","recipient","direct object"]
    options=[["der","die","das"],["dem","der","den","die"],["den","die","das","der"]]
    articles=[]
    for i,((a,n,meaning),case,role) in enumerate(zip([subject,recipient,gift],cases,roles)):
        correct=DEFINITE[case][a]
        articles.append(crystal_task(f"Blank {i+1}: ___ {n} — {role}",options[i],correct,f"{correct} {n}",f"the {meaning}",f"{a} {n} is {GENDER_NAMES[a]}. Here it is the {role} ({case}), so its definite article is {correct}.",capital=i==0))
    sentence=f"{articles[0]['answer'].capitalize()} {subject[1]} gibt {articles[1]['de']} {articles[2]['de']}."
    english=f"The {subject[2]} gives the {recipient[2]} the {gift[2]}."
    return [
        crystal_mission("Vocabulary • collect three different nouns",vocabulary),
        crystal_mission("Gender recall • der, die or das?",[gender(w) for w in recall]),
        crystal_mission("Gender challenge • three new nouns",[gender(w) for w in fresh]),
        crystal_mission("Sentence puzzle • nominative and accusative endings",ending_tasks,["Welch",f" {sn} sieht dies",f" {on}?"],de,en),
        crystal_mission("Sentence puzzle • subject, recipient and object",articles,template,sentence,english)
    ]

def units_for_round(q):return len(q["tasks"]) if q["kind"]=="crystal" else 1
def game_total(rounds):return sum(units_for_round(x) for x in rounds)
def answered_units(rounds,answers):return game_total(rounds[:len(answers)])

def make_game(game,seed):
    if game=="tiles":return make_crystal(seed)
    r=random.Random(seed)
    # Prefer concise words suited to action-world labels. No answer ambiguity among distractors.
    pool=[w for w in ALL_WORDS if len(w.de)<=21 and len(w.en)<=24 and w.de and w.en]
    if game=="memory":
        distinct=[];used_de=set();used_en=set()
        for w in r.sample(pool,len(pool)):
            if w.de.casefold() not in used_de and w.en.casefold() not in used_en:
                distinct.append(w);used_de.add(w.de.casefold());used_en.add(w.en.casefold())
            if len(distinct)==12:break
        return [dict(kind="pairs",pairs=[dict(de=w.de,en=w.en) for w in distinct[i:i+4]],answer="matched",prompt="Match each German rune to its English meaning.",explanation="These are the corresponding German and English word pairs.") for i in range(0,12,4)]
    if game=="builder":
        out=[]
        for item in read_set(seed,"sentence",6):
            de=item["de"];tokens=de.rstrip(".").split()
            order=r.sample(tokens,len(tokens))
            if order==tokens and len(set(tokens))>1:order=order[1:]+order[:1]
            out.append(dict(kind="builder",prompt=item["en"],de=de,en=item["en"],answer=" ".join(tokens),tokens=order,choices=[],explanation="Model sentence: "+de+" — the finite verb normally occupies position two."))
        return out[:5]
    out=[]
    words=r.sample(pool,6)
    for w in words:
        candidates=[x for x in pool if x.de.casefold()!=w.de.casefold() and x.en.casefold()!=w.en.casefold()]
        distract=[];seen={w.en.casefold() if game=="listen" else w.de.casefold()}
        for x in r.sample(candidates,len(candidates)):
            k=x.en.casefold() if game=="listen" else x.de.casefold()
            if k not in seen:
                seen.add(k);distract.append(x)
            if len(distract)==3:break
        if game=="listen":
            item=q("Listen to the German word, then hit its English meaning.",w.en,[x.en for x in distract],f"{w.de} means {w.en}.",w.de,w.en)
        else:
            item=q("Find the German for: "+w.en,w.de,[x.de for x in distract]+[],f"{w.en} = {w.de}. Learn nouns with their articles.",w.de,w.en)
        r.shuffle(item["choices"])
        out.append(item)
    # Mix authentic A1 grammar into action challenges, rather than making
    # every game only a vocabulary drill. Keep clear four-target layouts.
    if game in ("buzzer","maze","ghost","launch"):
        grammar_rng=random.Random(seed+718)
        topics=grammar_rng.sample(["pronouns","sein_haben","regular","irregular","questions","negation","accusative","possessive","dative","prepositions","modal","separable","adjectives","demonstratives","perfect","connectors"],2)
        for index,topic in zip((2,4),topics):
            bank=[x for x in grammar_bank(topic) if len(x["choices"])==4 and len(set(x["choices"]))==4 and all(len(v)<=24 for v in x["choices"])]
            if bank:
                item=dict(grammar_rng.choice(bank));item["choices"]=list(item["choices"]);grammar_rng.shuffle(item["choices"]);out[index]=item
    return out

def normalize(s):return " ".join(str(s).strip().casefold().split()).rstrip(".")
def grade_game(game,seed,result):
    rounds=make_game(game,seed)
    answers=result.get("answers",[])
    if not isinstance(answers,list):answers=[]
    correct=0
    for i,x in enumerate(rounds):
        if i>=len(answers):continue
        a=answers[i]
        if x["kind"]=="crystal":
            if isinstance(a,list):
                correct+=sum(isinstance(v,str) and normalize(v)==normalize(t["answer"]) for v,t in zip(a,x["tasks"]))
            continue
        if x["kind"]=="pairs":
            expected=sorted((p["de"],p["en"]) for p in x["pairs"])
            try:valid=sorted((p["de"],p["en"]) for p in a)==expected
            except (ValueError,TypeError,KeyError):valid=False
        else:valid=normalize(a)==normalize(x["answer"])
        correct+=int(valid)
    total=game_total(rounds)
    return correct,total,round(1000*correct/total) if total else 0

def bot_scores(seed,total):
    r=random.Random(seed+734)
    return [{"name":name,"avatar":avatar,"correct":c,"score":round(1000*c/total)} for name,avatar,prob in [("Mia (bot)","👧",.65),("Leo (bot)","🦁",.80),("Bruno (bot)","🐻",.50)] for c in [sum(r.random()<prob for _ in range(total))]]
