"""Original, offline A1 course. All questions have explicit answers and explanations."""
from dataclasses import dataclass
import random, re

@dataclass(frozen=True)
class Word:
    de: str
    en: str
    plural: str = ""
    icon: str = ""

# Each line is a category of German | English | plural | visual cue.
RAW = {
"People & family": """der Mann|man|die Männer|👨
die Frau|woman|die Frauen|👩
das Kind|child|die Kinder|🧒
die Mutter|mother|die Mütter|👩
der Vater|father|die Väter|👨
die Schwester|sister|die Schwestern|👧
der Bruder|brother|die Brüder|👦
die Eltern|parents||👪
die Oma|grandmother|die Omas|👵
der Opa|grandfather|die Opas|👴
der Freund|male friend|die Freunde|🤝
die Freundin|female friend|die Freundinnen|🤝
die Familie|family|die Familien|🏡
der Lehrer|male teacher|die Lehrer|🧑‍🏫
die Lehrerin|female teacher|die Lehrerinnen|👩‍🏫
der Student|male university student|die Studenten|🎓
die Studentin|female university student|die Studentinnen|🎓
der Nachbar|male neighbor|die Nachbarn|🏘️
der Name|name|die Namen|🏷️
das Baby|baby|die Babys|👶""",
"Food & drink": """der Apfel|apple|die Äpfel|🍎
die Banane|banana|die Bananen|🍌
die Orange|orange|die Orangen|🍊
die Birne|pear|die Birnen|🍐
die Erdbeere|strawberry|die Erdbeeren|🍓
die Kartoffel|potato|die Kartoffeln|🥔
die Tomate|tomato|die Tomaten|🍅
die Gurke|cucumber|die Gurken|🥒
die Karotte|carrot|die Karotten|🥕
das Brot|bread|die Brote|🍞
das Brötchen|bread roll|die Brötchen|🥨
der Käse|cheese||🧀
das Ei|egg|die Eier|🥚
die Milch|milk||🥛
das Wasser|water||💧
der Tee|tea||🍵
der Kaffee|coffee||☕
der Saft|juice|die Säfte|🧃
die Suppe|soup|die Suppen|🥣
der Reis|rice||🍚
der Fisch|fish|die Fische|🐟
das Gemüse|vegetables||🥦
das Obst|fruit||🍇
der Kuchen|cake|die Kuchen|🍰
das Salz|salt||🧂
der Zucker|sugar||🍬
das Frühstück|breakfast||🍳
das Abendessen|dinner||🍽️""",
"Home": """das Haus|house|die Häuser|🏠
die Wohnung|apartment|die Wohnungen|🏢
das Zimmer|room|die Zimmer|🛋️
die Küche|kitchen|die Küchen|🍳
das Bad|bathroom|die Bäder|🚿
das Bett|bed|die Betten|🛏️
der Tisch|table|die Tische|🪑
der Stuhl|chair|die Stühle|🪑
das Sofa|sofa|die Sofas|🛋️
die Tür|door|die Türen|🚪
das Fenster|window|die Fenster|🪟
die Lampe|lamp|die Lampen|💡
der Schrank|cupboard|die Schränke|🚪
die Uhr|clock|die Uhren|🕰️
der Schlüssel|key|die Schlüssel|🔑
die Wand|wall|die Wände|🧱
der Garten|garden|die Gärten|🌱
das Buch|book|die Bücher|📚
die Flasche|bottle|die Flaschen|🧴
das Glas|glass|die Gläser|🥛""",
"School & work": """die Schule|school|die Schulen|🏫
die Universität|university|die Universitäten|🎓
das Büro|office|die Büros|💼
der Computer|computer|die Computer|💻
der Stift|pen|die Stifte|✏️
das Heft|notebook|die Hefte|📒
die Tasche|bag|die Taschen|🎒
der Rucksack|backpack|die Rucksäcke|🎒
die Frage|question|die Fragen|❓
die Antwort|answer|die Antworten|💬
der Kurs|course|die Kurse|📖
die Aufgabe|exercise|die Aufgaben|📝
die Arbeit|work|die Arbeiten|💼
der Beruf|profession|die Berufe|👩‍💼
die Pause|break|die Pausen|☕
der Termin|appointment|die Termine|📅
die E-Mail|email|die E-Mails|✉️
das Handy|mobile phone|die Handys|📱
das Papier|paper|die Papiere|📄
die Prüfung|exam|die Prüfungen|📝""",
"City & travel": """der Bahnhof|train station|die Bahnhöfe|🚉
der Zug|train|die Züge|🚆
der Bus|bus|die Busse|🚌
das Auto|car|die Autos|🚗
das Fahrrad|bicycle|die Fahrräder|🚲
die Straße|street|die Straßen|🛣️
die Stadt|city|die Städte|🏙️
das Dorf|village|die Dörfer|🏡
der Park|park|die Parks|🌳
die Bank|bank|die Banken|🏦
die Post|post office||📮
das Hotel|hotel|die Hotels|🏨
das Restaurant|restaurant|die Restaurants|🍽️
das Café|cafe|die Cafés|☕
der Supermarkt|supermarket|die Supermärkte|🛒
die Apotheke|pharmacy|die Apotheken|💊
der Flughafen|airport|die Flughäfen|✈️
die Fahrkarte|ticket|die Fahrkarten|🎫
die Haltestelle|stop|die Haltestellen|🚏
die Karte|map/card|die Karten|🗺️
die Reise|trip|die Reisen|🧳
der Koffer|suitcase|die Koffer|🧳
die Bibliothek|library|die Bibliotheken|📚
das Museum|museum|die Museen|🏛️""",
"Shopping & clothes": """das Geld|money||💶
der Preis|price|die Preise|🏷️
die Rechnung|bill|die Rechnungen|🧾
das Kleid|dress|die Kleider|👗
das Hemd|shirt|die Hemden|👔
die Hose|trousers|die Hosen|👖
der Schuh|shoe|die Schuhe|👟
die Jacke|jacket|die Jacken|🧥
der Mantel|coat|die Mäntel|🧥
der Pullover|sweater|die Pullover|🧶
die Farbe|color|die Farben|🎨
die Größe|size|die Größen|📏
der Laden|shop|die Läden|🏪
das Geschenk|gift|die Geschenke|🎁
die Brille|glasses|die Brillen|👓
der Hut|hat|die Hüte|🎩
der Rock|skirt|die Röcke|👗
die Socke|sock|die Socken|🧦
die Kasse|checkout|die Kassen|🛒
der Euro|euro|die Euro|💶""",
"Nature & animals": """der Hund|dog|die Hunde|🐕
die Katze|cat|die Katzen|🐈
der Vogel|bird|die Vögel|🐦
der Löwe|lion|die Löwen|🦁
der Bär|bear|die Bären|🐻
der Tiger|tiger|die Tiger|🐯
der Adler|eagle|die Adler|🦅
das Pferd|horse|die Pferde|🐎
die Kuh|cow|die Kühe|🐄
der Baum|tree|die Bäume|🌳
die Blume|flower|die Blumen|🌷
die Sonne|sun|die Sonnen|☀️
der Mond|moon|die Monde|🌙
der Regen|rain||🌧️
der Schnee|snow||❄️
der Wind|wind|die Winde|🌬️
der Berg|mountain|die Berge|⛰️
das Meer|sea|die Meere|🌊
der Wald|forest|die Wälder|🌲
das Wetter|weather||🌦️""",
"Body & health": """der Kopf|head|die Köpfe|🙂
das Auge|eye|die Augen|👁️
das Ohr|ear|die Ohren|👂
die Nase|nose|die Nasen|👃
der Mund|mouth|die Münder|👄
die Hand|hand|die Hände|✋
der Arm|arm|die Arme|💪
das Bein|leg|die Beine|🦵
der Fuß|foot|die Füße|🦶
der Bauch|stomach|die Bäuche|🫄
der Rücken|back|die Rücken|🧍
der Arzt|male doctor|die Ärzte|🩺
die Ärztin|female doctor|die Ärztinnen|🩺
das Krankenhaus|hospital|die Krankenhäuser|🏥
die Medizin|medicine||💊
das Fieber|fever||🌡️
der Schmerz|pain|die Schmerzen|🤕
die Hilfe|help||🤝
die Gesundheit|health||❤️
der Zahn|tooth|die Zähne|🦷""",
"Time & calendar": """der Montag|Monday||📅
der Dienstag|Tuesday||📅
der Mittwoch|Wednesday||📅
der Donnerstag|Thursday||📅
der Freitag|Friday||📅
der Samstag|Saturday||📅
der Sonntag|Sunday||📅
der Morgen|morning|die Morgen|🌅
der Abend|evening|die Abende|🌆
die Nacht|night|die Nächte|🌙
der Tag|day|die Tage|☀️
die Woche|week|die Wochen|📅
der Monat|month|die Monate|📆
das Jahr|year|die Jahre|🗓️
die Stunde|hour|die Stunden|⏰
die Minute|minute|die Minuten|⏱️
der Frühling|spring||🌸
der Sommer|summer||☀️
der Herbst|autumn||🍂
der Winter|winter||❄️""",
"Actions": """sein|to be
haben|to have
werden|to become
heißen|to be called
wohnen|to live (reside)
kommen|to come
gehen|to go
fahren|to travel/drive
lernen|to learn
arbeiten|to work
sprechen|to speak
lesen|to read
schreiben|to write
hören|to hear
sehen|to see
essen|to eat
trinken|to drink
kaufen|to buy
bezahlen|to pay
brauchen|to need
suchen|to look for
finden|to find
machen|to do/make
spielen|to play
schlafen|to sleep
stehen|to stand
sitzen|to sit
fragen|to ask
antworten|to answer
helfen|to help
warten|to wait
kochen|to cook
öffnen|to open
schließen|to close
besuchen|to visit
treffen|to meet
verstehen|to understand
wissen|to know (a fact)
kennen|to know (a person/place)
geben|to give
nehmen|to take
bringen|to bring
bleiben|to stay
lieben|to love
mögen|to like
wollen|to want
können|to be able to
müssen|to have to
dürfen|to be allowed to
sollen|to be supposed to
aufstehen|to get up
einkaufen|to shop
anrufen|to call
ankommen|to arrive
mitkommen|to come along
fernsehen|to watch TV""",
"Adjectives & essentials": """gut|good
schlecht|bad
groß|big
klein|small
alt|old
jung|young
neu|new
schön|beautiful
hässlich|ugly
teuer|expensive
billig|cheap
warm|warm
kalt|cold
heiß|hot
müde|tired
hungrig|hungry
durstig|thirsty
krank|ill
gesund|healthy
schnell|fast
langsam|slow
leicht|easy/light
schwer|difficult/heavy
laut|loud
leise|quiet
richtig|correct
falsch|wrong
offen|open
geschlossen|closed
freundlich|friendly
rot|red| |🔴
blau|blue| |🔵
grün|green| |🟢
gelb|yellow| |🟡
schwarz|black| |⚫
weiß|white| |⚪
heute|today
morgen|tomorrow
gestern|yesterday
jetzt|now
immer|always
oft|often
manchmal|sometimes
nie|never
hier|here
dort|there
links|left
rechts|right
geradeaus|straight ahead
bitte|please
danke|thank you
ja|yes
nein|no
vielleicht|maybe
auch|also
nur|only
sehr|very
zusammen|together
allein|alone"""
}

WORDS = {cat:[Word(*(line.split("|")+[""]*4)[:4]) for line in raw.strip().splitlines()] for cat,raw in RAW.items()}
ALL_WORDS = [w for ws in WORDS.values() for w in ws]
NOUNS = [w for w in ALL_WORDS if w.de.startswith(("der ","die ","das ")) and w.de!="die Eltern"]
SINGULAR = [w for w in NOUNS if w.plural.strip()]
ARTICLES = {
"Nominative": {"der":"der","die":"die","das":"das","pl":"die"},
"Accusative": {"der":"den","die":"die","das":"das","pl":"die"},
"Dative": {"der":"dem","die":"der","das":"dem","pl":"den"},
"Genitive": {"der":"des","die":"der","das":"des","pl":"der"}}
INDEF = {"Nominative":{"der":"ein","die":"eine","das":"ein"},"Accusative":{"der":"einen","die":"eine","das":"ein"},"Dative":{"der":"einem","die":"einer","das":"einem"}}
PRONOUNS=[("ich","I","mich","mir"),("du","you (informal singular)","dich","dir"),("er","he","ihn","ihm"),("sie","she","sie","ihr"),("es","it","es","ihm"),("wir","we","uns","uns"),("ihr","you (informal plural)","euch","euch"),("sie","they","sie","ihnen"),("Sie","you (formal)","Sie","Ihnen")]
SUBJECTS=["ich","du","er/sie/es","wir","ihr","sie/Sie"]
VERBS={
"sein":["bin","bist","ist","sind","seid","sind"],
"haben":["habe","hast","hat","haben","habt","haben"],
"werden":["werde","wirst","wird","werden","werdet","werden"],
"lernen":["lerne","lernst","lernt","lernen","lernt","lernen"],
"wohnen":["wohne","wohnst","wohnt","wohnen","wohnt","wohnen"],
"kommen":["komme","kommst","kommt","kommen","kommt","kommen"],
"spielen":["spiele","spielst","spielt","spielen","spielt","spielen"],
"machen":["mache","machst","macht","machen","macht","machen"],
"kaufen":["kaufe","kaufst","kauft","kaufen","kauft","kaufen"],
"suchen":["suche","suchst","sucht","suchen","sucht","suchen"],
"gehen":["gehe","gehst","geht","gehen","geht","gehen"],
"trinken":["trinke","trinkst","trinkt","trinken","trinkt","trinken"],
"arbeiten":["arbeite","arbeitest","arbeitet","arbeiten","arbeitet","arbeiten"],
"heißen":["heiße","heißt","heißt","heißen","heißt","heißen"],
"lesen":["lese","liest","liest","lesen","lest","lesen"],
"essen":["esse","isst","isst","essen","esst","essen"],
"fahren":["fahre","fährst","fährt","fahren","fahrt","fahren"],
"sprechen":["spreche","sprichst","spricht","sprechen","sprecht","sprechen"],
"sehen":["sehe","siehst","sieht","sehen","seht","sehen"],
"nehmen":["nehme","nimmst","nimmt","nehmen","nehmt","nehmen"],
"geben":["gebe","gibst","gibt","geben","gebt","geben"],
"können":["kann","kannst","kann","können","könnt","können"],
"müssen":["muss","musst","muss","müssen","müsst","müssen"],
"wollen":["will","willst","will","wollen","wollt","wollen"],
"dürfen":["darf","darfst","darf","dürfen","dürft","dürfen"],
"sollen":["soll","sollst","soll","sollen","sollt","sollen"],
"möchten":["möchte","möchtest","möchte","möchten","möchtet","möchten"],
"mögen":["mag","magst","mag","mögen","mögt","mögen"]}
ONES=["null","eins","zwei","drei","vier","fünf","sechs","sieben","acht","neun","zehn","elf","zwölf","dreizehn","vierzehn","fünfzehn","sechzehn","siebzehn","achtzehn","neunzehn"]
TENS={20:"zwanzig",30:"dreißig",40:"vierzig",50:"fünfzig",60:"sechzig",70:"siebzig",80:"achtzig",90:"neunzig"}
def number(n):
    if not 0<=n<=9999: raise ValueError(n)
    if n<20:return ONES[n]
    if n<100:return (("ein" if n%10==1 else ONES[n%10])+"und" if n%10 else "")+TENS[n//10*10]
    if n<1000:return ("ein" if n//100==1 else ONES[n//100])+"hundert"+(number(n%100) if n%100 else "")
    return ("ein" if n//1000==1 else ONES[n//1000])+"tausend"+(number(n%1000) if n%1000 else "")

ALPHABET = list(zip(list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")+["Ä","Ö","Ü","ß"], ["ah","beh","tseh","deh","eh","eff","geh","hah","ee","yot","kah","ell","emm","enn","oh","peh","koo","err","ess","teh","oo","fow","veh","iks","üpsilon","tsett","eh (open)","rounded e","rounded ee","Eszett"],
["Apfel","Brot","Café","Dach","Ei","Fisch","Garten","Haus","Igel","Jacke"," Katze","Lampe","Mutter","Nase","Orange","Park","Qualle","Rose","Sonne","Tisch","Uhr","Vogel","Wasser","Xylophon","Yoga","Zug","Äpfel","Öl","Über","Straße"],
["apple","bread","cafe","roof","egg","fish","garden","house","hedgehog","jacket","cat","lamp","mother","nose","orange","park","jellyfish","rose","sun","table","clock/watch","bird","water","xylophone","yoga","train","apples","oil","over","street"]))
SOUNDS=[
("ei","mein, klein","sounds roughly like English eye","my, small"),
("ie","Liebe, vier","long ee","love, four"),
("eu / äu","neun, Häuser","roughly oy","nine, houses"),
("sch","Schule, Fisch","sh","school, fish"),
("sp / st","Sport, Straße","at syllable starts often shp / sht","sport, street"),
("tsch","Tschüss, Deutsch","ch as in church","bye, German"),
("ch","ich, Milch","soft friction near the palate","I, milk"),
("ch","Bach, Buch","back-of-mouth friction after a, o, u, au","stream, book"),
("z","Zeit, zehn","ts","time, ten"),("w","Wasser, wir","roughly English v","water, we"),
("v","Vater, Video","often f; loanwords may use v","father, video"),
("ß","Straße, groß","unvoiced s; not b","street, big"),("ig","zwanzig, richtig","often soft ich-like sound in standard speech","twenty, correct"),
("ä / ö / ü","Äpfel, schön, müde","umlauts: listen, round lips for ö and ü","apples, beautiful, tired")]

# lesson: title, theory, examples (German, English), practice family
LESSONS = [
("greetings","Greetings & introductions","""Use **Hallo** with friends and **Guten Tag** politely. Ask **Wie heißt du?** informally and **Wie heißen Sie?** formally. German nouns start with a capital letter. **Sie** (capital S) means formal you; **sie** can mean she or they. At the beginning of a sentence, capitalization alone cannot distinguish them.""",[("Hallo! Ich heiße Lina.","Hello! My name is Lina."),("Ich komme aus Indien.","I come from India."),("Wie geht es Ihnen?","How are you? (formal)"),("Mir geht es gut, danke.","I'm fine, thanks."),("Auf Wiedersehen!","Goodbye!")]),
("pronouns","Personal pronouns","""A nominative personal pronoun replaces the subject. Use **ich, du, er, sie, es, wir, ihr, sie, Sie**. Noun gender determines er/sie/es for objects too. The verb agrees with the subject. Accusative and dative pronouns appear later.""",[("Ich bin Madhuri.","I am Madhuri."),("Wir lernen Deutsch.","We are learning German."),("Er wohnt hier.","He lives here."),("Ihr seid nett.","You all are nice.")]),
("sein_haben","Sein, haben & werden","""**sein** means to be; **haben** to have; **werden** to become. These are irregular: learn the table. In German use **Ich bin 31 Jahre alt**, not a have construction. **Ich habe Hunger** literally means I have hunger.""",[("Ich bin Studentin.","I am a university student."),("Du hast Zeit.","You have time."),("Wir sind müde.","We are tired."),("Er wird Arzt.","He is becoming a doctor.")]),
("regular","Present tense: regular verbs","""Remove -en from a regular infinitive and add **-e, -st, -t, -en, -t, -en**. After stems ending in -t/-d, some endings need an extra e (du arbeitest). With -s/-ß/-z stems, du may take just -t (du heißt).""",[("Ich lerne Deutsch.","I learn German."),("Du arbeitest heute.","You work today."),("Wir spielen Fußball.","We play football."),("Ihr wohnt in Zwickau.","You all live in Zwickau.")]),
("irregular","Present tense: stem changes","""Some verbs change their vowel for **du** and **er/sie/es**, not normally for ich, wir or ihr. lesen → du liest; fahren → du fährst; essen → er isst. Memorize individual patterns.""",[("Du liest ein Buch.","You read a book."),("Er fährt mit dem Bus.","He travels by bus."),("Sie isst einen Apfel.","She eats an apple."),("Wir sprechen Deutsch.","We speak German.")]),
("articles","Nouns & definite/indefinite articles","""Learn each noun together with its article: **der** masculine, **die** feminine, **das** neuter. Gender is grammatical, not always biological: das Mädchen. Definite articles mean the; indefinite **ein/eine/ein** mean a/an. Nominative marks the subject. The definite plural article is **die**, and there is no indefinite plural article.""",[("Der Mann ist groß.","The man is tall."),("Die Lehrerin ist klug.","The teacher is clever."),("Das Kind ist lustig.","The child is funny."),("Eine Katze schläft.","A cat is sleeping.")]),
("plural","Noun plurals","""German plural formation has several patterns: -e, -er, -(e)n, -s, unchanged, sometimes with umlaut. Learn the plural with the singular. In nominative and accusative the definite plural article is die.""",[("das Buch → die Bücher","book → books"),("die Frau → die Frauen","woman → women"),("das Auto → die Autos","car → cars"),("der Lehrer → die Lehrer","teacher → teachers")]),
("order","Sentence structure & verb position","""In an ordinary main clause the finite verb is in position two, not necessarily the second word. **Heute lerne ich Deutsch.** A time phrase can be first; the subject follows the verb. Yes/no questions put the verb first. Capitalize the first word and all nouns.""",[("Ich lerne heute Deutsch.","I learn German today."),("Heute lerne ich Deutsch.","Today I learn German."),("Lernst du Deutsch?","Do you learn German?")]),
("questions","W-questions & yes/no questions","""Use **wer** (who), **was** (what), **wo** (where), **woher** (from where), **wohin** (to where), **wann** (when), **wie** (how), **warum** (why), **wie viel** (how much). W-word + conjugated verb + subject (unless the W-word is the subject).""",[("Wo wohnst du?","Where do you live?"),("Woher kommst du?","Where are you from?"),("Wann kommst du?","When are you coming?"),("Wie viel kostet das?","How much does that cost?")]),
("negation","Negation: nicht & kein","""Use **kein** to negate a noun with an indefinite or no article: Ich habe kein Auto. It takes ein-type endings. Use **nicht** with a verb, adjective, definite noun or specific phrase: Das ist nicht teuer. Placement depends on what is negated.""",[("Ich habe keinen Hund.","I have no dog."),("Das ist keine Tasche.","That is not a bag."),("Ich komme heute nicht.","I am not coming today."),("Das Buch ist nicht teuer.","The book is not expensive.")]),
("accusative","Accusative: direct objects","""A direct object often receives the action. Masculine singular changes **der → den**, **ein → einen**; feminine, neuter and plural are unchanged from nominative. Example: Martin gibt Lisa einen Apfel. Apfel is the direct object; Lisa is the recipient. Memorize accusative pronouns mich, dich, ihn, sie, es, uns, euch, sie, Sie.""",[("Ich kaufe einen Apfel.","I buy an apple."),("Er sieht den Hund.","He sees the dog."),("Wir lesen das Buch.","We read the book."),("Sie besucht mich.","She visits me.")]),
("possessive","Possessive determiners","""mein, dein, sein, ihr, unser, euer, ihr, Ihr show ownership and decline like ein. The ending depends on the noun's gender, number and case, not the owner's gender. euer often becomes eure before an ending.""",[("Das ist meine Tasche.","This is my bag."),("Er hat seinen Schlüssel.","He has his key."),("Wo ist dein Buch?","Where is your book?"),("Unsere Freunde kommen.","Our friends are coming.")]),
("dative","Dative: recipients & fixed verbs","""The dative often marks a recipient; some verbs (helfen, danken, gefallen) require it. Masculine/neuter **dem**, feminine **der**, plural **den**, with an additional noun -n if possible (den Kindern; not den Autos). Indefinite einem/einer/einem. Pronouns mir, dir, ihm, ihr, ihm, uns, euch, ihnen, Ihnen.""",[("Ich helfe dem Mann.","I help the man."),("Sie gibt der Frau ein Buch.","She gives the woman a book."),("Das gefällt mir.","I like that."),("Wir helfen den Kindern.","We help the children.")]),
("prepositions","Prepositions: place, direction & time","""**mit, aus, bei, nach, von, zu** take dative; **für, ohne, durch, gegen, um** take accusative. Two-way place prepositions such as in, auf, an: location uses dative (wo?), destination accusative (wohin?). Common contractions: im = in dem, ins = in das, am = an dem, zum = zu dem.""",[("Ich fahre mit dem Bus.","I travel by bus."),("Ich gehe in den Park.","I am going into the park."),("Ich bin im Park.","I am in the park."),("Das Geschenk ist für dich.","The gift is for you.")]),
("modal","Modal verbs","""können (can), müssen (must), wollen (want), dürfen (may), sollen (should), mögen (like); **möchten** is a polite would like. Finite modal in position two and the bare infinitive at the end: Ich kann Deutsch sprechen. The main verb stays infinitive.""",[("Ich kann schwimmen.","I can swim."),("Du musst lernen.","You must study."),("Wir möchten einen Tee trinken.","We would like to drink tea."),("Darf ich hier sitzen?","May I sit here?")]),
("separable","Separable and inseparable verbs","""In simple main clauses separable prefixes (auf-, an-, ein-, mit-, fern-) go to the end. With a modal the infinitive stays together. Inseparable prefixes be-, ver-, er-, ent-, ge- stay with their verb.""",[("Ich stehe um sieben Uhr auf.","I get up at seven."),("Sie kauft heute ein.","She shops today."),("Wir rufen dich an.","We call you."),("Ich muss früh aufstehen.","I must get up early.")]),
("time","Time, dates & daily routine","""Use **um** for time, **am** for days and dates, **im** for months/seasons, **von … bis** for intervals. Official time: 14:30 = vierzehn Uhr dreißig. Informal halb drei means 2:30, not 3:30. Age: Ich bin … Jahre alt.""",[("Es ist acht Uhr.","It is eight o'clock."),("Um neun Uhr lerne ich.","I study at nine."),("Am Montag arbeite ich.","I work on Monday."),("Im Mai habe ich Geburtstag.","My birthday is in May.")]),
("adjectives","Describing people & things","""Predicative adjectives after sein have no ending: Der Hund ist klein. Before nouns, adjectives take endings: ein kleiner Hund, eine kleine Katze, ein kleines Kind. With definite nominative singular: der kleine Hund, die kleine Katze, das kleine Kind. Learn these patterns first; fuller declension comes later.""",[("Das Haus ist groß.","The house is big."),("Eine kleine Katze schläft.","A small cat sleeps."),("Der rote Bus kommt.","The red bus is coming."),("Ein neues Auto ist teuer.","A new car is expensive.")]),
("demonstratives","Dieser, jeder & welcher","""These der-type determiners follow article ending patterns: nominative **dieser, diese, dieses, diese**; accusative **diesen, diese, dieses, diese**. Your notes' R-E-S-E / N-E-S-E / M-R-M-N / S-R-S-R is a useful final-letter memory aid for definite articles, but learn complete forms too. jeder is normally singular; manche/welche can be plural.""",[("Jeder Tag ist lang.","Every day is long."),("Welche Farbe ist das?","Which color is that?"),("Dieses Auto ist neu.","This car is new."),("Welches Kind mag diesen Apfel?","Which child likes this apple?"),("Manche Leute mögen Tee.","Some people like tea.")]),
("imperative","Requests & imperative","""Use a verb-first command. Informal singular often removes -st and du: Komm! Informal plural: Kommt! Formal: Kommen Sie bitte! Use bitte for politeness. Some singular commands change stems: Lies! Iss! Nimm!""",[("Komm bitte hierher!","Please come here!"),("Lies das Buch!","Read the book!"),("Wartet bitte!","Please wait, everyone!"),("Sprechen Sie bitte langsam.","Please speak slowly.")]),
("perfect","Talking about the past: Perfekt","""Use **haben or sein + past participle**. Most verbs take haben; many intransitive movement/change-of-state verbs take sein. Regular participles often ge- + stem + -t (gelernt). Irregular forms must be learned (gegessen, gelesen, gefahren). Inseparable prefixes and -ieren verbs do not add ge-. The participle is at the end.""",[("Ich habe Deutsch gelernt.","I learned German."),("Wir sind nach Hause gegangen.","We went home."),("Sie hat einen Apfel gegessen.","She ate an apple."),("Er hat gestern eingekauft.","He shopped yesterday.")]),
("connectors","Connecting ideas","""**und, aber, oder, denn, sondern** join main clauses without changing their normal word order. **weil** introduces a subordinate clause with the finite verb at the end (an introduction here; more at A2).""",[("Ich lerne Deutsch und ich höre Musik.","I learn German and I listen to music."),("Ich möchte Tee, aber ich habe keinen Tee.","I want tea, but I have no tea."),("Ich bleibe zu Hause, weil ich krank bin.","I stay home because I am ill.")]),
("everyday","Everyday conversations","""Practice greetings, shopping, directions, appointments, restaurant orders and requests. Use **Ich hätte gern…**, **Ich möchte…**, **Entschuldigung**, **Wie viel kostet…?** and **Können Sie mir helfen?** Learn to ask for repetition: Können Sie das bitte wiederholen?""",[("Ich hätte gern einen Kaffee.","I would like a coffee."),("Wo ist der Bahnhof?","Where is the train station?"),("Kann ich mit Karte bezahlen?","May I pay by card?"),("Können Sie das bitte wiederholen?","Could you please repeat that?")]),
("writing","Writing messages & forms","""Write short, clear A1 messages: greeting, reason, useful details, closing. Formal: Sehr geehrte Frau … / Mit freundlichen Grüßen. Informal: Liebe … / Viele Grüße. Practice names, dates, addresses, appointments and invitations. Check verb position, noun capitalization and punctuation.""",[("Liebe Anna, ich komme am Samstag um zehn Uhr. Viele Grüße, Mia","Dear Anna, I am coming on Saturday at ten. Best wishes, Mia"),("Ich kann heute nicht kommen. Können wir morgen sprechen?","I cannot come today. Can we speak tomorrow?")]),
]
LESSON_MAP={k:(t,b,e) for k,t,b,e in LESSONS}

def q(prompt,answer,options,explanation,de="",en="",kind="choice"):
    return dict(prompt=prompt,answer=answer,choices=list(dict.fromkeys([answer]+[x for x in options if x!=answer]))[:4],explanation=explanation,de=de,en=en,kind=kind)

# Handwritten and independently authored contextual practice. prompt | answer | distractors | reason | completed German | English
FIXED = {
"greetings":"""Formal: Good morning!|Guten Morgen!|Gute Nacht!;Tschüss!;Bis morgen!|Guten Morgen is used in the morning.|Guten Morgen!|Good morning!
What is your name? (informal)|Wie heißt du?|Wo wohnst du?;Woher kommst du?;Wie geht es dir?|heißen asks someone's name.|Wie heißt du?|What is your name?
What do you say when leaving formally?|Auf Wiedersehen!|Hallo!;Guten Morgen!;Willkommen!|Auf Wiedersehen is a polite goodbye.|Auf Wiedersehen!|Goodbye!
Thank someone.|Danke!|Bitte!;Nein!;Guten Abend!|Danke means thank you.|Danke!|Thank you!
Introduce yourself: I am Lina.|Ich bin Lina.|Du bist Lina.;Er ist Lina.;Wir sind Lina.|Ich means I; bin agrees with ich.|Ich bin Lina.|I am Lina.
Ask how a friend is.|Wie geht es dir?|Wie heißen Sie?;Wo bist du?;Was kostet das?|dir is informal singular dative.|Wie geht es dir?|How are you?
I come from India.|Ich komme aus Indien.|Ich wohne in Indien.;Ich gehe nach Indien.;Ich bin müde.|aus indicates origin.|Ich komme aus Indien.|I come from India.
Say good night.|Gute Nacht!|Guten Tag!;Guten Morgen!;Hallo!|Nacht is feminine; Gute Nacht is the usual phrase.|Gute Nacht!|Good night!""",
"order":"""Heute ___ ich Deutsch.|lerne|lernen;lernst;lernt|The finite verb is in position two even when heute comes first.|Heute lerne ich Deutsch.|Today I learn German.
Choose the correct sentence.|Am Montag arbeite ich.|Am Montag ich arbeite.;Am arbeite Montag ich.;Ich am Montag arbeite.|Am Montag is position one; arbeite is position two.|Am Montag arbeite ich.|On Monday I work.
Choose the yes/no question.|Wohnst du hier?|Du hier wohnst?;Hier du wohnst?;Wohnst hier du?|The finite verb begins a yes/no question.|Wohnst du hier?|Do you live here?
Ich ___ morgen zum Arzt.|gehe|gehst;gehen;geht|Ich takes gehe; morgen is a time adverb.|Ich gehe morgen zum Arzt.|I am going to the doctor tomorrow.
Choose the correct sentence.|Wir kaufen heute ein.|Wir ein kaufen heute.;Wir heute kaufen ein.;Kaufen wir ein heute.|A separable verb splits in a main clause.|Wir kaufen heute ein.|We are shopping today.""",
"questions":"""___ wohnst du? — In Dresden.|Wo|Wer;Wann;Was|Wo asks location.|Wo wohnst du?|Where do you live?
___ kommst du? — Aus Indien.|Woher|Wohin;Was;Wer|Woher asks origin.|Woher kommst du?|Where are you from?
___ fährst du? — Nach Berlin.|Wohin|Woher;Wer;Warum|Wohin asks destination.|Wohin fährst du?|Where are you going?
___ beginnt der Kurs? — Um neun.|Wann|Wer;Was;Woher|Wann asks time.|Wann beginnt der Kurs?|When does the course start?
___ kostet das? — Fünf Euro.|Wie viel|Wie alt;Wie oft;Wie lange|Wie viel asks amount.|Wie viel kostet das?|How much does that cost?
___ ist das? — Meine Schwester.|Wer|Was;Wann;Wo|Wer asks a person's identity.|Wer ist das?|Who is that?
___ lernst du Deutsch? — Für mein Studium.|Warum|Woher;Wer;Welches|Warum asks reason.|Warum lernst du Deutsch?|Why are you learning German?
___ machst du? — Ich lese.|Was|Wer;Woher;Wo|Was asks what.|Was machst du?|What are you doing?""",
"negation":"""Ich bin ___ müde.|nicht|kein;keine;keinen|Negate an adjective with nicht.|Ich bin nicht müde.|I am not tired.
Das ist ___ teuer.|nicht|kein;keine;keinen|Use nicht before the predicative adjective.|Das ist nicht teuer.|That is not expensive.
Ich komme heute ___.|nicht|kein;keinen;keine|Nicht negates the action.|Ich komme heute nicht.|I am not coming today.
Wir trinken ___ Milch.|keine|kein;keinen;nicht eine|Milch is feminine; use keine for no milk.|Wir trinken keine Milch.|We do not drink milk.""",
"possessive":"""Das ist ___ (my) Tasche.|meine|mein;meinen;meinem|Tasche is feminine nominative.|Das ist meine Tasche.|This is my bag.
Wo ist ___ (your, informal singular) Buch?|dein|deine;deinen;deinem|Buch is neuter nominative.|Wo ist dein Buch?|Where is your book?
Er sucht ___ (his) Schlüssel.|seinen|sein;seine;seinem|Schlüssel is masculine accusative.|Er sucht seinen Schlüssel.|He is looking for his key.
___ (our) Freunde kommen.|Unsere|Unser;Unseren;Unserem|Freunde is nominative plural.|Unsere Freunde kommen.|Our friends are coming.
Ist das ___ (your, formal) Auto?|Ihr|Ihre;Ihren;Ihrem|Formal possessive Ihr is capitalized; Auto is neuter.|Ist das Ihr Auto?|Is that your car?
Kinder, wo sind ___ Bücher?|eure|euer;euren;eurem|Plural nominative takes -e: eure.|Kinder, wo sind eure Bücher?|Children, where are your books?""",
"prepositions":"""Ich fahre ___ dem Bus.|mit|für;ohne;durch|Mit takes dative and means with/by.|Ich fahre mit dem Bus.|I travel by bus.
Das Geschenk ist ___ meine Mutter.|für|mit;aus;bei|Für takes accusative and expresses recipient/purpose.|Das Geschenk ist für meine Mutter.|The gift is for my mother.
Ich komme ___ Indien.|aus|nach;für;um|Aus indicates origin and takes dative.|Ich komme aus Indien.|I come from India.
Ich fahre ___ Berlin.|nach|aus;bei;von|Nach is used for many city/country destinations.|Ich fahre nach Berlin.|I am traveling to Berlin.
Ich bin ___ Park.|im|in den;ins;auf den|Location uses dative: in dem = im.|Ich bin im Park.|I am in the park.
Ich gehe ___ Park.|in den|im;in dem;am|Destination into a place uses accusative.|Ich gehe in den Park.|I am going into the park.
Wir treffen uns ___ acht Uhr.|um|am;im;bei|Um introduces a specific clock time.|Wir treffen uns um acht Uhr.|We meet at eight.
Ich gehe ___ Arzt.|zum|zur;im;aus dem|Zu dem = zum; Arzt is masculine.|Ich gehe zum Arzt.|I am going to the doctor.
Er arbeitet ___ der Schule.|in|ins;im;in die|Location: in + dative feminine der.|Er arbeitet in der Schule.|He works in the school.""",
"separable":"""Ich stehe um sieben Uhr ___.|auf|an;ein;mit|aufstehen means get up.|Ich stehe um sieben Uhr auf.|I get up at seven.
Wir kaufen heute ___.|ein|auf;an;fern|einkaufen means shop.|Wir kaufen heute ein.|We are shopping today.
Ich rufe dich morgen ___.|an|auf;ein;fern|anrufen means call.|Ich rufe dich morgen an.|I will call you tomorrow.
Er sieht abends ___.|fern|auf;an;mit|fernsehen means watch TV.|Er sieht abends fern.|He watches TV in the evening.
Der Zug kommt um zehn Uhr ___.|an|auf;ein;fern|ankommen means arrive.|Der Zug kommt um zehn Uhr an.|The train arrives at ten.
Ich muss um sechs Uhr ___.|aufstehen|stehe auf;auf stehe;aufsteht|With a modal, use the complete infinitive.|Ich muss um sechs Uhr aufstehen.|I must get up at six.
Wir ___ Deutsch.|verstehen|stehen ver;ver stehen;versteht|ver- is inseparable; wir takes verstehen.|Wir verstehen Deutsch.|We understand German.""",
"adjectives":"""Das Haus ist ___. (big)|groß|große;großer;großes|After sein the adjective has no ending.|Das Haus ist groß.|The house is big.
Ein ___ Hund spielt. (small)|kleiner|kleine;kleines;kleinen|Ein + masculine nominative adjective uses -er.|Ein kleiner Hund spielt.|A small dog plays.
Eine ___ Katze schläft. (small)|kleine|kleiner;kleines;kleinen|Feminine nominative adjective after eine takes -e.|Eine kleine Katze schläft.|A small cat sleeps.
Ein ___ Auto ist teuer. (new)|neues|neuer;neue;neuen|Neuter nominative after ein takes -es.|Ein neues Auto ist teuer.|A new car is expensive.
Der ___ Bus kommt. (red)|rote|roter;rotes;roten|Definite article and masculine nominative singular take adjective -e.|Der rote Bus kommt.|The red bus arrives.
Die Suppe ist ___. (hot)|heiß|heiße;heißer;heißes|Predicative adjective has no ending.|Die Suppe ist heiß.|The soup is hot.""",
"imperative":"""___ bitte hierher! (du, kommen)|Komm|Kommt;Kommen Sie;Kommst|Informal du command uses Komm.|Komm bitte hierher!|Please come here!
___ bitte langsam! (Sie, sprechen)|Sprechen Sie|Sprich;Sprecht;Sprichst|Formal command: infinitive + Sie.|Sprechen Sie bitte langsam!|Please speak slowly!
___ das Buch! (du, lesen)|Lies|Lesen Sie;Lest;Liest|lesen has the irregular command Lies!|Lies das Buch!|Read the book!
___ bitte! (ihr, warten)|Wartet|Warte;Warten Sie;Wartest|ihr command uses the ihr stem without pronoun.|Wartet bitte!|Please wait, everyone!
___ den Apfel! (du, essen)|Iss|Esst;Essen Sie;Isst|essen has the singular imperative Iss.|Iss den Apfel!|Eat the apple!""",
"perfect":"""Ich habe Deutsch ___.|gelernt|lernen;lerne;gelernen|Regular participle of lernen: gelernt.|Ich habe Deutsch gelernt.|I learned German.
Wir ___ nach Hause gegangen.|sind|haben;seid;ist|gehen takes sein; wir sind.|Wir sind nach Hause gegangen.|We went home.
Sie hat einen Apfel ___.|gegessen|geesst;essen;isst|essen: gegessen.|Sie hat einen Apfel gegessen.|She ate an apple.
Er hat gestern ___.|eingekauft|geeinkauft;ein kaufen;kauft ein|einkaufen places ge between prefix and stem.|Er hat gestern eingekauft.|He shopped yesterday.
Ich ___ mit dem Zug gefahren.|bin|habe;sind;ist|Movement to somewhere with fahren normally uses sein.|Ich bin mit dem Zug gefahren.|I traveled by train.
Wir haben das Buch ___.|gelesen|gelest;lesen;liest|lesen: gelesen.|Wir haben das Buch gelesen.|We read the book.
Sie hat in Berlin ___.|studiert|gestudiert;studieren;studierte|Verbs in -ieren do not take ge-.|Sie hat in Berlin studiert.|She studied in Berlin.
Ich habe dich ___.|besucht|gebesucht;besuchen;besuchtet|Inseparable be- does not take ge-.|Ich habe dich besucht.|I visited you.""",
"connectors":"""Ich lerne Deutsch ___ ich höre Musik. (and)|und|aber;oder;weil|Und joins ideas without changing main-clause order.|Ich lerne Deutsch und ich höre Musik.|I learn German and listen to music.
Ich möchte Tee, ___ ich habe keinen Tee. (but)|aber|und;oder;weil|Aber expresses contrast.|Ich möchte Tee, aber ich habe keinen Tee.|I want tea, but I have no tea.
Möchtest du Tee ___ Kaffee? (or)|oder|und;denn;weil|Oder introduces an alternative.|Möchtest du Tee oder Kaffee?|Would you like tea or coffee?
Ich bleibe zu Hause, weil ich krank ___.|bin|bist;sein;sind|Weil puts the conjugated verb at the end.|Ich bleibe zu Hause, weil ich krank bin.|I stay home because I am ill.
Ich lerne, ___ ich habe morgen eine Prüfung. (because)|denn|aber;oder;weil|Denn is coordinating; the verb stays second in its clause.|Ich lerne, denn ich habe morgen eine Prüfung.|I am studying because I have an exam tomorrow.""",
"everyday":"""At a restaurant, order politely.|Ich hätte gern einen Tee.|Wo ist der Bahnhof?;Ich brauche einen Arzt.;Wie spät ist es?|Ich hätte gern is a polite ordering formula.|Ich hätte gern einen Tee.|I would like a tea.
Ask the price.|Wie viel kostet das?|Wie alt bist du?;Wie spät ist es?;Woher kommst du?|Wie viel kostet das? asks cost.|Wie viel kostet das?|How much does that cost?
Ask for directions to the station.|Wo ist der Bahnhof?|Wann ist Montag?;Wer ist das?;Was trinken Sie?|Wo asks location.|Wo ist der Bahnhof?|Where is the station?
Ask for repetition.|Können Sie das bitte wiederholen?|Kann ich bezahlen?;Guten Abend!;Ich bin müde.|wiederholen means repeat.|Können Sie das bitte wiederholen?|Could you repeat that, please?
Ask to pay by card.|Kann ich mit Karte bezahlen?|Ich esse Brot.;Ich wohne hier.;Wie heißt du?|mit Karte bezahlen means pay by card.|Kann ich mit Karte bezahlen?|May I pay by card?""",
"writing":"""Choose a formal email greeting.|Sehr geehrte Frau Müller,|Hallo Kumpel!;Tschüss!;Liebe Anna,|Sehr geehrte is a formal greeting.|Sehr geehrte Frau Müller,|Dear Ms. Müller,
Choose a formal closing.|Mit freundlichen Grüßen|Guten Morgen!;Hallo!;Bis später!|Mit freundlichen Grüßen is a formal closing.|Mit freundlichen Grüßen|Kind regards
Tell a friend you cannot come today.|Ich kann heute nicht kommen.|Ich heute kann nicht kommen.;Ich kann komme nicht heute.;Ich nicht kann kommen heute.|Modal in position two, infinitive at the end.|Ich kann heute nicht kommen.|I cannot come today.
Ask for a new appointment.|Haben Sie morgen Zeit?|Wie alt bist du?;Ich gehe einkaufen.;Was ist dein Name?|Zeit haben asks availability.|Haben Sie morgen Zeit?|Do you have time tomorrow?
Choose a friendly closing for a short message.|Viele Grüße|Sehr geehrter Herr;Guten Tag;Wie geht es?|Viele Grüße is a common informal closing.|Viele Grüße|Best wishes"""
}

def fixed(topic):
    return [q(p,a,o.split(";"),ex,de,en) for p,a,o,ex,de,en in (line.split("|") for line in FIXED.get(topic,"").splitlines() if line.strip())]

def word_questions(words=ALL_WORDS):
    rng=random.Random(12); out=[]
    for w in words:
        options=rng.sample([x for x in ALL_WORDS if x.en!=w.en and x.de!=w.de],3)
        out.append(q(f"What does „{w.de}“ mean?",w.en,[x.en for x in options],f"{w.de} = {w.en}. Learn nouns with their article.",w.de,w.en))
        out.append(q(f"Choose the German for: {w.en}",w.de,[x.de for x in options],f"{w.en} is „{w.de}“.",w.de,w.en))
    return out

def grammar_bank(topic):
    out=fixed(topic)
    if topic=="pronouns":
        for de,en,acc,dat in PRONOUNS:
            out.append(q(f"Subject pronoun: {en}",de,[x[0] for x in PRONOUNS if x[0]!=de][:3],f"{de} is the nominative pronoun for {en}.",de,en))
    if topic in ("sein_haben","regular","irregular","modal"):
        verbs={"sein_haben":["sein","haben","werden"],"regular":["lernen","wohnen","kommen","spielen","machen","kaufen","suchen","gehen","trinken","arbeiten","heißen"],"irregular":["lesen","essen","fahren","sprechen","sehen","nehmen","geben"],"modal":["können","müssen","wollen","dürfen","sollen","möchten","mögen"]}[topic]
        for verb in verbs:
            v_en=next((w.en for w in ALL_WORDS if w.de==verb),"would like")
            for i,(subject,ans) in enumerate(zip(SUBJECTS,VERBS[verb])):
                out.append(q(f"Conjugate {verb} ({v_en}): {subject} ___",ans,VERBS[verb],f"With {subject}, {verb} becomes {ans}.",f"{subject} {ans}",v_en))
    if topic in ("articles","accusative","dative","negation","demonstratives"):
        for w in SINGULAR:
            gender,noun=w.de.split(" ",1)
            if topic=="articles":
                out.append(q(f"___ {noun} ({w.en}) — definite article, subject",gender,["der","die","das"],f"{noun} is learned with {gender}.",w.de,w.en))
                a=INDEF["Nominative"][gender]
                out.append(q(f"___ {noun} (a/an {w.en}) — subject",a,["ein","eine","einen"],f"{gender} → {a} in nominative.",f"{a} {noun}",f"a/an {w.en}"))
            if topic=="accusative":
                a=ARTICLES["Accusative"][gender]
                out.append(q(f"Ich sehe ___ {noun}.",a,["der","die","das","den"],f"sehen takes accusative: {gender} → {a}.",f"Ich sehe {a} {noun}.",f"I see the {w.en}."))
            if topic=="dative":
                a=ARTICLES["Dative"][gender]
                out.append(q(f"Ich spreche über das Wort „{noun}“. Which dative definite article goes with it?",a,["dem","der","den","das"],f"{gender} → {a} in dative singular.",f"{a} {noun}",f"the {w.en} (dative form)"))
            if topic=="negation":
                a="k"+INDEF["Accusative"][gender]
                out.append(q(f"Ich habe ___ {noun}. (I don't have a/an {w.en}.)",a,["kein","keine","keinen","nicht"],f"haben takes accusative; {gender} → {a}.",f"Ich habe {a} {noun}.",f"I do not have a/an {w.en}."))
            if topic=="demonstratives":
                a={"der":"dieser","die":"diese","das":"dieses"}[gender]
                out.append(q(f"___ {noun} (this {w.en}) — subject",a,["dieser","diese","dieses","diesen"],f"Nominative {gender} takes {a}.",f"{a} {noun}",f"this {w.en}"))
        if topic in ("accusative","dative"):
            idx=2 if topic=="accusative" else 3
            for de,en,acc,dat in PRONOUNS:
                a=acc if idx==2 else dat
                out.append(q(f"{topic.title()} pronoun for {en}",a,[p[idx] for p in PRONOUNS],f"{de} → {a} in {topic}.",a,en))
    if topic=="plural":
        for w in SINGULAR:
            out.append(q(f"Plural of {w.de} ({w.en})?",w.plural,[x.plural for x in SINGULAR if x!=w][:3],f"Learn together: {w.de} → {w.plural}.",w.plural,f"plural of {w.en}"))
    if topic=="time":
        for hr in range(1,24):
            for minute in (0,15,30,45):
                a=("ein" if hr==1 else number(hr))+" Uhr"+(" "+number(minute) if minute else "")
                out.append(q(f"Read {hr:02d}:{minute:02d} in official time.",a,[("ein" if (hr+i)%24==1 else number((hr+i)%24))+" Uhr"+(" "+number(minute) if minute else "") for i in (1,2,3)],"Say the hour, Uhr, then the minutes.",f"Es ist {a}.",f"It is {hr:02d}:{minute:02d}."))
        for day in ["Montag","Dienstag","Mittwoch","Donnerstag","Freitag","Samstag","Sonntag"]:
            out.append(q(f"___ {day} lerne ich.", "Am",["Um","Im","Nach"],"Use am with days of the week.",f"Am {day} lerne ich.",f"I study on {day}."))
    return out

def numbers_bank():
    rng=random.Random(24);out=[]
    for n in range(0,1000):
        vals=rng.sample([x for x in range(max(0,n-12),n+13) if x!=n],3)
        out.append(q(f"Write the German number: {n}",number(n),[number(x) for x in vals], "For 21–99 say units before tens, joined by und; note irregular tens and spelling.",number(n),str(n)))
    return out

def alphabet_bank():
    return [q(f"Which word starts with {letter}?" if letter!="ß" else "Which word contains ß?",de.strip(),[x[2].strip() for x in ALPHABET if x[0]!=letter and not x[2].strip().startswith(letter) and (letter!="ß" or "ß" not in x[2])][:3],f"{de.strip()} means {en}; listen to the letter in the word.",de.strip(),en) for letter,tip,de,en in ALPHABET]

# Reusable parallel German-English readings with explicit comprehension facts.
PEOPLE=["Lina","Mia","Anna","Nina","Sara","Leo","Ben","Tom","Max","Ali","Amir","Noah"]
CITIES=["Berlin","Dresden","Leipzig","Zwickau","München","Hamburg","Bonn","Köln","Bremen"]
FOODS=[("einen Apfel","an apple"),("eine Banane","a banana"),("ein Brötchen","a bread roll"),("eine Suppe","a soup"),("einen Kuchen","a cake"),("einen Salat","a salad")]
DRINKS=[("Tee","tea"),("Kaffee","coffee"),("Wasser","water"),("Saft","juice"),("Milch","milk")]
PLACES=[("im Park","in the park"),("in der Bibliothek","in the library"),("im Café","in the cafe"),("am Bahnhof","at the train station"),("im Museum","in the museum")]
WEEKDAYS=[("Montag","Monday"),("Dienstag","Tuesday"),("Mittwoch","Wednesday"),("Donnerstag","Thursday"),("Freitag","Friday"),("Samstag","Saturday"),("Sonntag","Sunday")]

def read_set(seed,mode="paragraph",count=4):
    rng=random.Random(seed);out=[]
    for i in range(count):
        name,other=rng.sample(PEOPLE,2); city=rng.choice(CITIES); food,food_en=rng.choice(FOODS); drink,drink_en=rng.choice(DRINKS); place,place_en=rng.choice(PLACES); hr=rng.randint(7,18); day,day_en=rng.choice(WEEKDAYS); age=rng.randint(18,42); euros=rng.randint(2,18)
        theme=(seed+i)%8
        if mode=="dialogue":theme=7
        if mode=="sentence":
            snippets=[(f"{name} wohnt in {city}.",f"{name} lives in {city}.","Where does this person live?",city,[c for c in CITIES if c!=city][:3]),(f"{name} trinkt {drink}.",f"{name} drinks {drink_en}.","What does this person drink?",drink,[x[0] for x in DRINKS if x[0]!=drink]),(f"{name} ist {number(age)} Jahre alt.",f"{name} is {age} years old.","How old is this person?",str(age),[str(age+x) for x in (1,2,3)]),(f"Der Kurs beginnt um {number(hr)} Uhr.",f"The course begins at {hr}:00.","When does the course start?",str(hr)+":00",[str(hr+x)+":00" for x in (1,2,3)])]
            de,en,p,a,o=rng.choice(snippets); title="Sentence comprehension"
        elif theme==0:
            title="A new class";de=f"{name} wohnt in {city}. Der Deutschkurs beginnt um {number(hr)} Uhr. {name} lernt mit {other}. In der Pause trinken sie {drink}.";en=f"{name} lives in {city}. The German course starts at {hr}:00. {name} studies with {other}. During the break they drink {drink_en}.";p="Where does the learner live?";a=city;o=[c for c in CITIES if c!=city][:3]
        elif theme==1:
            title="At the cafe";de=f"{name} ist im Café. {name} bestellt {food} und trinkt {drink}. Das kostet {number(euros)} Euro. Danach geht {name} nach Hause.";en=f"{name} is in the cafe. {name} orders {food_en} and drinks {drink_en}. It costs {euros} euros. After that, {name} goes home.";p="How much does it cost?";a=f"{euros} Euro";o=[f"{euros+x} Euro" for x in (1,2,3)]
        elif theme==2:
            title="A trip";de=f"Am {day} fährt {name} nach {city}. Der Zug fährt um {number(hr)} Uhr. {other} fährt mit. Beide haben eine Fahrkarte.";en=f"On {day_en}, {name} travels to {city}. The train leaves at {hr}:00. {other} comes along. Both have a ticket.";p="On which day is the trip?";a=day;o=[x[0] for x in WEEKDAYS if x[0]!=day][:3]
        elif theme==3:
            title="Meeting a friend";de=f"{name} trifft {other} {place}. Sie treffen sich um {number(hr)} Uhr. Sie sprechen Deutsch und trinken {drink}. Danach gehen sie spazieren.";en=f"{name} meets {other} {place_en}. They meet at {hr}:00. They speak German and drink {drink_en}. Afterwards they go for a walk.";p="Where do they meet?";a=place;o=[x[0] for x in PLACES if x[0]!=place][:3]
        elif theme==4:
            title="A birthday";de=f"{name} hat heute Geburtstag. {name} ist jetzt {number(age)} Jahre alt. {other} bringt ein Geschenk. Am Abend essen sie zusammen.";en=f"Today is {name}'s birthday. {name} is now {age} years old. {other} brings a gift. They eat together in the evening.";p="How old is the birthday person?";a=str(age);o=[str(age+x) for x in (1,2,3)]
        elif theme==5:
            title="An appointment";de=f"{name} hat am {day} einen Termin. Der Termin ist um {number(hr)} Uhr. {name} fährt mit dem Bus. Danach kauft {name} {food}.";en=f"{name} has an appointment on {day_en}. It is at {hr}:00. {name} travels by bus. Afterwards {name} buys {food_en}.";p="What time is the appointment?";a=f"{hr}:00";o=[f"{hr+x}:00" for x in (1,2,3)]
        elif theme==6:
            title="A shopping list";de=f"{name} geht in den Supermarkt. {name} braucht {food} und {drink}. {other} kauft Brot. Zusammen bezahlen sie {number(euros)} Euro.";en=f"{name} goes to the supermarket. {name} needs {food_en} and {drink_en}. {other} buys bread. Together they pay {euros} euros.";p=f"What drink does {name} need?";a=drink;o=[x[0] for x in DRINKS if x[0]!=drink][:3]
        else:
            title="Making plans";de=f"{name}: Hallo {other}! Hast du am {day} Zeit?\n{other}: Ja, gern. Um wie viel Uhr?\n{name}: Um {number(hr)} Uhr, {place}.\n{other}: Super! Bis dann!";en=f"{name}: Hello {other}! Do you have time on {day_en}?\n{other}: Yes, gladly. At what time?\n{name}: At {hr}:00, {place_en}.\n{other}: Great! See you then!";p="What time do they plan to meet?";a=f"{hr}:00";o=[f"{hr+x}:00" for x in (1,2,3)]
        if mode=="story":
            de+="\nAm Ende sind alle zufrieden. Sie möchten sich bald wieder treffen." if theme in (0,3,4,6) else "\nDer Tag ist schön. Am Abend ist "+name+" müde, aber glücklich."
            en+="\nIn the end everyone is happy. They want to meet again soon." if theme in (0,3,4,6) else "\nThe day is nice. In the evening "+name+" is tired but happy."
        questions=[q(p,a,o,f"The text directly supplies the answer: {a}.",de,en)]
        if mode!="sentence":
            # Explicit facts drawn from the text, not guesses.
            names=[n for n in PEOPLE if n not in (name,other)]
            questions.append(q("Who is the first named person in the text?",name,names[:3],f"The opening line names {name}.",de,en))
        out.append(dict(title=title,de=de,en=en,questions=questions))
    return out

def cloze_bank(seed,count=30):
    rng=random.Random(seed);out=[]
    for i in range(count):
        n=rng.choice(PEOPLE); city=rng.choice(CITIES); drink,_=rng.choice(DRINKS)
        versions=[
        q(f"{n} wohnt in {city}. Jeden Morgen ___ {n} Deutsch. (lernen)", "lernt",["lerne","lernst","lernen"],f"{n} is third-person singular: lernt.",f"{n} wohnt in {city}. Jeden Morgen lernt {n} Deutsch.",f"{n} lives in {city}. Every morning {n} learns German."),
        q(f"{n} ist im Café. {n} bestellt ___ Tee. (a tea)", "einen",["ein","eine","einem"],"Tee is masculine; bestellen takes accusative.",f"{n} ist im Café. {n} bestellt einen Tee.",f"{n} is in the cafe. {n} orders a tea."),
        q(f"{n} trifft einen Freund. Sie trinken {drink}. Danach ___ sie nach Hause.", "gehen",["geht","gehe","gehst"],"sie refers to both people; plural subject takes gehen.",f"{n} trifft einen Freund. Sie trinken {drink}. Danach gehen sie nach Hause.",f"{n} meets a friend. They drink {next(en for de,en in DRINKS if de==drink)}. Afterwards they go home."),
        q(f"{n} hat morgen eine Prüfung. Heute ___ {n} lernen.", "muss",["musst","müssen","müsst"],"Third-person singular of müssen is muss; lernen comes at the end.",f"{n} hat morgen eine Prüfung. Heute muss {n} lernen.",f"{n} has an exam tomorrow. Today {n} must study."),
        q(f"{n} fährt mit ___ Bus nach {city}.", "dem",["der","die","den"],"Mit takes dative; Bus is masculine.",f"{n} fährt mit dem Bus nach {city}.",f"{n} travels to {city} by bus.")]
        out.append(versions[i%len(versions)])
    return out

def shuffled(questions,seed,n):
    rng=random.Random(seed)
    unique={x["prompt"]:x for x in questions}
    pool=list(unique.values())
    out=[]
    for item in rng.sample(pool,min(n,len(pool))):
        item=dict(item);item["choices"]=list(item["choices"]);rng.shuffle(item["choices"]);out.append(item)
    return out

def build_practice(topic,seed,n=12,difficulty=1):
    if topic=="alphabet":pool=alphabet_bank()
    elif topic=="numbers":pool=numbers_bank()
    elif topic=="words":pool=word_questions()
    elif topic=="cloze":pool=cloze_bank(seed,80)
    elif topic=="mock":
        # Stage 1: core recall; stage 2: cases + reading; stage 3: contextual mix.
        core=["greetings","pronouns","sein_haben","regular","articles","plural","questions","time"]
        advanced=["accusative","dative","modal","perfect","prepositions","possessive","connectors","separable","demonstratives"]
        keys=core if difficulty==1 else core+advanced if difficulty==2 else advanced+["everyday","writing","order"]
        rng=random.Random(seed);pool=[]
        for i,k in enumerate(keys):pool+=shuffled(grammar_bank(k),seed+i,4)
        pool += cloze_bank(seed,10 if difficulty>1 else 3)
        if difficulty>1:
            pool += [p for r in read_set(seed,"paragraph",12) for p in r["questions"]]
        return shuffled(pool,seed,n)
    else:pool=grammar_bank(topic)
    return shuffled(pool,seed,n)

WRITING_TASKS=[
("Invite a friend to a cafe on Saturday at 15:00. Give the time and place.","Liebe Anna, hast du am Samstag Zeit? Treffen wir uns um 15 Uhr im Café? Viele Grüße, Mia","Dear Anna, do you have time on Saturday? Shall we meet at 3 PM in the cafe? Best wishes, Mia"),
("Tell a teacher formally that you cannot attend class today and request another appointment.","Sehr geehrte Frau Müller, ich kann heute nicht zum Kurs kommen. Haben Sie morgen Zeit? Mit freundlichen Grüßen, Leo","Dear Ms. Müller, I cannot come to class today. Do you have time tomorrow? Kind regards, Leo"),
("Introduce yourself: name, age, city and hobby.","Ich heiße Nina. Ich bin zweiundzwanzig Jahre alt. Ich wohne in Dresden. Ich lese gern.","My name is Nina. I am 22 years old. I live in Dresden. I like reading."),
("Write a message to ask about a lost bag.","Guten Tag, ich suche meine Tasche. Sie ist blau. Haben Sie meine Tasche gesehen? Vielen Dank!","Hello, I am looking for my bag. It is blue. Have you seen my bag? Thank you!"),
("Ask a hotel for a room for two nights.","Guten Tag, ich möchte ein Zimmer für zwei Nächte. Wie viel kostet das Zimmer? Vielen Dank.","Hello, I would like a room for two nights. How much does it cost? Thank you."),
("Write a shopping message for a roommate.","Hallo Ben, wir brauchen Milch, Brot und Äpfel. Kannst du bitte einkaufen? Danke!","Hello Ben, we need milk, bread and apples. Can you please shop? Thanks!"),
]

# Expand short practice families with contextual, level-controlled variations.
_original_grammar_bank=grammar_bank
def grammar_bank(topic):
    out=_original_grammar_bank(topic)
    if topic=="order":
        for name in PEOPLE:
            for city in CITIES[:4]:
                a=f"Heute wohnt {name} in {city}."
                out.append(q("Choose the correct word order: heute / wohnen / "+name+" / in "+city,a,[f"Heute {name} wohnt in {city}.",f"Heute wohnen {name} in {city}.",f"Heute in {city} {name} wohnt."],"The time phrase fills position one, so wohnt must be second.",a,f"Today {name} lives in {city}."))
    if topic=="questions":
        for name in PEOPLE:
            for city in CITIES[:3]:
                out.append(q(f"___ wohnt {name}? — In {city}.","Wo",["Wann","Wer","Woher"],"Wo asks where someone lives.",f"Wo wohnt {name}?",f"Where does {name} live?"))
    if topic=="possessive":
        owners=[("my","mein"),("your (du)","dein"),("his","sein"),("her","ihr"),("our","unser"),("their","ihr"),("your (formal)","Ihr")]
        for w in SINGULAR[:70]:
            gender,noun=w.de.split(" ",1)
            for owner,base in owners:
                ending={"der":"","die":"e","das":""}[gender];a=base+ending
                out.append(q(f"Das ist ___ {noun}. ({owner} {w.en})",a,[base,base+"e",base+"en",base+"em"],f"{noun} is {gender}; nominative uses {a}.",f"Das ist {a} {noun}.",f"That is {owner} {w.en}."))
    if topic=="prepositions":
        for city in CITIES:
            out.append(q(f"Ich fahre ___ {city}.","nach",["von","bei","mit"],"Nach is used for destinations such as cities.",f"Ich fahre nach {city}.",f"I travel to {city}."))
            out.append(q(f"Ich komme ___ {city}. (from)","aus",["nach","für","durch"],"Aus expresses origin.",f"Ich komme aus {city}.",f"I come from {city}."))
        for w in SINGULAR[:65]:
            g,n=w.de.split(" ",1);a=ARTICLES["Accusative"][g]
            out.append(q(f"für ___ {n} (for the {w.en})",a,["der","die","das","den"],"Für requires accusative.",f"für {a} {n}",f"for the {w.en}"))
    if topic=="separable":
        for n in PEOPLE:
            for hr in (6,7,8,9):
                out.append(q(f"{n} steht um {number(hr)} Uhr ___. (gets up)","auf",["an","ein","fern"],"aufstehen separates: steht ... auf.",f"{n} steht um {number(hr)} Uhr auf.",f"{n} gets up at {hr}."))
    if topic=="adjectives":
        for noun,gender,en in [("Hund","der","dog"),("Katze","die","cat"),("Haus","das","house"),("Auto","das","car"),("Tasche","die","bag"),("Stuhl","der","chair"),("Tisch","der","table"),("Zimmer","das","room")]:
            for adj,adj_en in [("klein","small"),("groß","big"),("neu","new"),("rot","red"),("alt","old")]:
                bare=INDEF["Nominative"][gender].capitalize(); ending={"der":"er","die":"e","das":"es"}[gender];a=adj+ending
                out.append(q(f"{bare} ___ {noun}. ({adj_en})",a,[adj,adj+"e",adj+"er",adj+"es",adj+"en"],f"{gender} + indefinite nominative adjective takes -{ending}.",f"{bare} {a} {noun}.",f"A {adj_en} {en}."))
    if topic=="imperative":
        verbs=[("kommen","Komm","Kommt","come"),("lernen","Lerne","Lernt","study"),("warten","Warte","Wartet","wait"),("lesen","Lies","Lest","read"),("essen","Iss","Esst","eat"),("trinken","Trink","Trinkt","drink"),("gehen","Geh","Geht","go"),("schreiben","Schreib","Schreibt","write"),("nehmen","Nimm","Nehmt","take")]
        for inf,sing,plural,en in verbs:
            formal=inf.capitalize()+" Sie"
            for pron,a in [("du",sing),("ihr",plural),("Sie",formal)]:
                out.append(q(f"Command ({pron}): {en}!",a,[sing,plural,formal],f"Imperative of {inf} for {pron}: {a}.",a+" bitte!",f"Please {en}!"))
    if topic=="perfect":
        verbs=[("lernen","gelernt","haben"),("machen","gemacht","haben"),("spielen","gespielt","haben"),("kaufen","gekauft","haben"),("wohnen","gewohnt","haben"),("arbeiten","gearbeitet","haben"),("schreiben","geschrieben","haben"),("trinken","getrunken","haben"),("lesen","gelesen","haben"),("kommen","gekommen","sein"),("gehen","gegangen","sein"),("bleiben","geblieben","sein")]
        for verb,part,aux in verbs:
            for name in PEOPLE[:6]:
                helper="hat" if aux=="haben" else "ist";a=f"{helper} ... {part}"
                en=next((w.en for w in ALL_WORDS if w.de==verb),verb)
                out.append(q(f"Perfekt: {name} ({verb})",a,[f"{'ist' if helper=='hat' else 'hat'} ... {part}",f"{helper} ... {verb}",f"{helper} ... ge{verb}"],f"{verb} takes {aux}; participle {part}.",f"{name} {helper} {part}.",f"{name} completed the action: {en}."))
    if topic=="connectors":
        for n in PEOPLE:
            for verb,en in [("lernt","studies"),("arbeitet","works"),("liest","reads")]:
                out.append(q(f"{n} {verb}, ___ {n} ist müde. (but)","aber",["oder","denn","weil"],"Aber expresses contrast; main-clause word order stays normal.",f"{n} {verb}, aber {n} ist müde.",f"{n} {en}, but {n} is tired."))
    if topic=="everyday":
        for city in CITIES:
            out.append(q(f"Ask: Where is the train station in {city}?",f"Wo ist der Bahnhof in {city}?",[f"Wann ist der Bahnhof in {city}?",f"Wer ist der Bahnhof in {city}?",f"Was ist der Bahnhof in {city}?"],"Wo asks a location.",f"Wo ist der Bahnhof in {city}?",f"Where is the train station in {city}?"))
    if topic=="writing":
        for day,day_en in WEEKDAYS:
            for hr in (8,10,14,16):
                a=f"Ich komme am {day} um {number(hr)} Uhr."
                out.append(q(f"Write: I am coming on {day_en} at {hr}:00.",a,[f"Ich komme um {day} am {number(hr)} Uhr.",f"Ich komme im {day} um {number(hr)} Uhr.",f"Ich am {day} komme um {number(hr)} Uhr."],"Use am for a weekday, um for the clock time, and the verb in position two.",a,f"I am coming on {day_en} at {hr}:00."))
    return out

# Larger vocabulary and useful expressions for A1 situations.
EXTRA = {
"Months & dates": """der Januar|January
der Februar|February
der März|March
der April|April
der Mai|May
der Juni|June
der Juli|July
der August|August
der September|September
der Oktober|October
der November|November
der Dezember|December
der Geburtstag|birthday|die Geburtstage|🎂
das Datum|date|die Daten|📅
das Wochenende|weekend|die Wochenenden|📅
vorgestern|the day before yesterday
übermorgen|the day after tomorrow
früh|early
spät|late
mittags|at midday
abends|in the evening""",
"Free time & hobbies": """die Musik|music||🎵
das Lied|song|die Lieder|🎶
der Film|film|die Filme|🎬
das Kino|cinema|die Kinos|🎦
der Sport|sport||⚽
der Fußball|football||⚽
das Spiel|game|die Spiele|🎮
das Hobby|hobby|die Hobbys|🎨
die Zeitung|newspaper|die Zeitungen|📰
das Foto|photo|die Fotos|📸
die Party|party|die Partys|🎉
das Konzert|concert|die Konzerte|🎵
tanzen|to dance
singen|to sing
schwimmen|to swim
wandern|to hike
zeichnen|to draw
reisen|to travel
fotografieren|to take photographs
spazieren gehen|to go for a walk
gern|gladly / like to
lieber|preferably""",
"Conversation & essentials": """Guten Morgen!|Good morning!
Guten Tag!|Hello! (polite)
Guten Abend!|Good evening!
Gute Nacht!|Good night!
Auf Wiedersehen!|Goodbye! (formal)
Tschüss!|Bye!
Bis morgen!|See you tomorrow!
Entschuldigung!|Excuse me!
Kein Problem.|No problem.
Vielen Dank!|Many thanks!
Wie geht es dir?|How are you? (informal)
Wie geht es Ihnen?|How are you? (formal)
Ich verstehe nicht.|I do not understand.
Noch einmal, bitte.|Once more, please.
Wo ist die Toilette?|Where is the restroom?
Was bedeutet das?|What does that mean?
Können Sie mir helfen?|Can you help me?
Alles klar.|All clear.
Viel Glück!|Good luck!
Herzlich willkommen!|A warm welcome!
die Adresse|address|die Adressen|🏠
die Telefonnummer|telephone number|die Telefonnummern|📱
die Sprache|language|die Sprachen|💬
das Land|country|die Länder|🌍
die Nationalität|nationality|die Nationalitäten
der Vorname|first name|die Vornamen
der Nachname|surname|die Nachnamen
die Hausnummer|house number|die Hausnummern
die Postleitzahl|postal code|die Postleitzahlen"""
}
for cat,raw in EXTRA.items():
    WORDS[cat]=[Word(*(line.split("|")+[""]*4)[:4]) for line in raw.splitlines()]
ALL_WORDS[:]=[w for ws in WORDS.values() for w in ws]
# Existing default arguments point to this list, so preserve its identity.
SINGULAR[:]=[w for w in ALL_WORDS if w.de.startswith(("der ","die ","das ")) and w.plural.strip() and w.de!="die Eltern"]

# Richer story themes, all assembled from explicit bilingual facts.
_original_read_set=read_set
def read_set(seed,mode="paragraph",count=4):
    if mode not in ("story","paragraph"):return _original_read_set(seed,mode,count)
    rng=random.Random(seed);out=[]
    for i in range(count):
        # Mix independently authored templates with the original themes.
        if (i+seed)%3==0:
            out.extend(_original_read_set(seed+i,mode,1));continue
        n,m=rng.sample(PEOPLE,2);city=rng.choice(CITIES);hr=rng.randint(7,17);day,day_en=rng.choice(WEEKDAYS);drink,drink_en=rng.choice(DRINKS);food,food_en=rng.choice(FOODS);price=rng.randint(3,14)
        variants=[
        ("The lost key",f"{n} steht vor der Tür. Der Schlüssel ist nicht in der Tasche. {m} findet den Schlüssel auf dem Tisch. {n} sagt: Danke! Jetzt können sie nach Hause gehen.",f"{n} is standing in front of the door. The key is not in the bag. {m} finds the key on the table. {n} says: Thank you! Now they can go home.","Where is the key?","auf dem Tisch",["in der Tasche","im Bus","im Garten"]),
        ("Rainy afternoon",f"Es regnet in {city}. {n} möchte spazieren gehen, aber das Wetter ist schlecht. Deshalb bleibt {n} zu Hause. {n} liest ein Buch und trinkt {drink}. Am Abend kommt {m} zu Besuch.",f"It is raining in {city}. {n} wants to go for a walk, but the weather is bad. Therefore {n} stays home. {n} reads a book and drinks {drink_en}. In the evening, {m} comes to visit.","What is the weather like?","Es regnet.",["Es schneit.","Die Sonne scheint.","Es ist sehr heiß."]),
        ("Where is the bus?",f"{n} muss um {number(hr)} Uhr in der Schule sein. Der Bus kommt nicht. {m} hat ein Fahrrad. Beide fahren mit dem Fahrrad zur Schule. Sie kommen pünktlich an.",f"{n} must be at school at {hr}:00. The bus does not come. {m} has a bicycle. Both go to school by bicycle. They arrive on time.","How do they go to school?","mit dem Fahrrad",["mit dem Bus","mit dem Zug","mit dem Auto"]),
        ("A gift for a friend",f"Am {day} hat {m} Geburtstag. {n} geht in einen Laden. Dort kostet ein Buch {number(price)} Euro. {n} kauft das Buch. {m} freut sich über das Geschenk.",f"On {day_en}, it is {m}'s birthday. {n} goes to a shop. A book costs {price} euros there. {n} buys the book. {m} is happy about the gift.","What does the person buy?","ein Buch",["ein Auto","eine Jacke","eine Lampe"]),
        ("At the animal park",f"{n} und {m} besuchen einen Tierpark. Sie sehen einen Bären, einen Tiger und viele Vögel. {n} macht Fotos. Um {number(hr)} Uhr gehen sie ins Café. Dort trinken sie {drink}.",f"{n} and {m} visit an animal park. They see a bear, a tiger and many birds. {n} takes photos. At {hr}:00 they go to the cafe. There they drink {drink_en}.","Which animal do they see?","einen Tiger",["eine Kuh","ein Pferd","einen Hund"]),
        ("The language partner",f"{n} lernt Deutsch. {m} spricht Deutsch und Englisch. Sie treffen sich jeden {day}. Zuerst lesen sie einen Text. Dann fragen und antworten sie auf Deutsch.",f"{n} studies German. {m} speaks German and English. They meet every {day_en}. First they read a text. Then they ask and answer questions in German.","When do they meet?",day,[x[0] for x in WEEKDAYS if x[0]!=day][:3]),
        ("A crowded shop",f"{n} braucht {food}. Im Supermarkt sind viele Leute. {n} wartet an der Kasse. Der Einkauf kostet {number(price)} Euro. Danach geht {n} zu Fuß nach Hause.",f"{n} needs {food_en}. There are many people in the supermarket. {n} waits at the checkout. The shopping costs {price} euros. Afterwards {n} walks home.","Where does the person wait?","an der Kasse",["am Bahnhof","im Garten","in der Schule"]),
        ("The appointment",f"{n} ist krank und ruft die Arztpraxis an. Der Termin ist am {day} um {number(hr)} Uhr. {m} geht mit. Nach dem Termin ruhen sie sich zu Hause aus.",f"{n} is sick and calls the doctor's office. The appointment is on {day_en} at {hr}:00. {m} comes along. After the appointment they rest at home.","Why does the person call?", "weil die Person krank ist",["weil die Person Hunger hat","weil das Auto kaputt ist","weil der Zug zu spät ist"]),
        ("A new flat",f"{n} zieht nach {city}. Die Wohnung hat zwei Zimmer und eine kleine Küche. {m} hilft beim Umzug. Am Abend essen sie zusammen.",f"{n} moves to {city}. The apartment has two rooms and a small kitchen. {m} helps with the move. In the evening they eat together.","How many rooms does the flat have?","zwei",["eins","drei","vier"]),
        ("A library visit",f"Am {day} geht {n} in die Bibliothek. {n} sucht ein deutsches Buch. {m} hilft bei der Suche. Sie lesen zusammen und lernen neue Wörter.",f"On {day_en}, {n} goes to the library. {n} looks for a German book. {m} helps with the search. They read together and learn new words.","What are they learning?","neue Wörter",["Autofahren","Kochen","Schwimmen"]),
        ("A surprise breakfast",f"{n} steht früh auf. In der Küche ist {m}. Auf dem Tisch stehen Brot, Milch und Obst. {n} ist froh. Beide frühstücken zusammen.",f"{n} gets up early. {m} is in the kitchen. Bread, milk and fruit are on the table. {n} is happy. Both have breakfast together.","What meal do they eat?","Frühstück",["Abendessen","Mittagessen","Kuchen"]),
        ("The wrong train",f"{n} möchte nach {city} fahren. Am Bahnhof steht ein Zug. {n} fragt eine Frau: Fährt dieser Zug nach {city}? Die Frau sagt: Nein. {n} nimmt einen anderen Zug.",f"{n} wants to travel to {city}. There is a train at the station. {n} asks a woman: Does this train go to {city}? The woman says: No. {n} takes another train.","What is the destination?",city,[x for x in CITIES if x!=city][:3])
        ]
        title,de,en,p,a,o=variants[(seed+i)%len(variants)]
        if mode=="story":
            de+=" Am Ende des Tages ist "+n+" müde, aber zufrieden."
            en+=" At the end of the day, "+n+" is tired but content."
        out.append(dict(title=title,de=de,en=en,questions=[q(p,a,o,"Read the corresponding detail in the text again. The answer is "+a+".",de,en)]))
    return out
