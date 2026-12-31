/* DeutschVerse pronunciation coach. Transcript comparison, not acoustic scoring. */
(function(){
"use strict";
const make=(tag,text="",cls="")=>{const e=document.createElement(tag);if(text)e.textContent=text;if(cls)e.className=cls;return e};
const button=(text,fn,cls="")=>{const b=make("button",text,cls);b.type="button";b.onclick=fn;return b};
const ONES=["null","eins","zwei","drei","vier","fünf","sechs","sieben","acht","neun","zehn","elf","zwölf","dreizehn","vierzehn","fünfzehn","sechzehn","siebzehn","achtzehn","neunzehn"];
const TENS=["","","zwanzig","dreißig","vierzig","fünfzig","sechzig","siebzig","achtzig","neunzig"];
function number(n){
 if(!Number.isInteger(n)||n<0||n>9999)return String(n);
 if(n<20)return ONES[n];
 if(n<100)return (n%10?(n%10===1?"ein":ONES[n%10])+"und":"")+TENS[Math.floor(n/10)];
 if(n<1000)return (Math.floor(n/100)===1?"ein":ONES[Math.floor(n/100)])+"hundert"+(n%100?number(n%100):"");
 return (Math.floor(n/1000)===1?"ein":ONES[Math.floor(n/1000)])+"tausend"+(n%1000?number(n%1000):"");
}
function normalize(text){
 let s=String(text??"").normalize("NFC").toLocaleLowerCase("de-DE").trim();
 // Speech services often format spoken numbers and official clock times as
 // digits. Expand only these explicit equivalents for text comparison.
 s=s.replace(/\b(\d{1,2}):(\d{2})(?:\s*uhr\b)?/g,(full,h,m)=>{
  const hour=Number(h),minute=Number(m);return hour<=23&&minute<60?(hour===1?"ein":number(hour))+" uhr"+(minute?" "+number(minute):""):full
 });
 s=s.replace(/\b1\s+(uhr|jahr)\b/g,"ein $1")
    .replace(/\b\d{1,4}\b/g,n=>number(Number(n)));
 // Preserve umlauts and sharp S; do not silently conflate words.
 return s.replace(/[^\p{L}\p{N}\p{M}\s]+/gu," ").replace(/\s+/g," ").trim()
}
function tokens(text){const s=normalize(text);return s?s.split(" "):[]}
function compare(target,heard){
 const a=tokens(target),b=tokens(heard),n=a.length,m=b.length;
 if(!n||!m)return {status:"empty",target:a,heard:b,ops:[],matched:0,total:n};
 // Levenshtein alignment at word level; a correct token costs zero.
 const d=Array.from({length:n+1},()=>Array(m+1).fill(0));
 for(let i=0;i<=n;i++)d[i][0]=i;
 for(let j=0;j<=m;j++)d[0][j]=j;
 for(let i=1;i<=n;i++)for(let j=1;j<=m;j++)d[i][j]=Math.min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+(a[i-1]===b[j-1]?0:1));
 let i=n,j=m;const ops=[];
 while(i||j){
  if(i&&j&&a[i-1]===b[j-1]&&d[i][j]===d[i-1][j-1]){ops.push({kind:"same",expected:a[--i],heard:b[--j]});continue}
  if(i&&j&&d[i][j]===d[i-1][j-1]+1){ops.push({kind:"different",expected:a[--i],heard:b[--j]});continue}
  if(i&&d[i][j]===d[i-1][j]+1){ops.push({kind:"missing",expected:a[--i],heard:""});continue}
  ops.push({kind:"extra",expected:"",heard:b[--j]})
 }
 ops.reverse();
 return {status:d[n][m]===0?"match":"retry",target:a,heard:b,ops,matched:ops.filter(x=>x.kind==="same").length,total:n}
}
const EXACT={
 woche:["Woche · /ˈvɔxə/","W sounds like English v. Use a short open o, then the back-of-mouth ch sound as in Bach. The last e is soft and unstressed."],
 ich:["ich · /ɪç/","Use a short i. Bring the middle of your tongue close to the hard palate and let air pass gently for ch; do not replace it with a k."],
 nicht:["nicht · /nɪçt/","Start with a short i, then the soft ich-like ch, and finish with a light t."],
 milch:["Milch · /mɪlç/","The i is short. Finish with soft ch after l, using airflow near the hard palate."],
 buch:["Buch · /buːx/","Hold the u vowel, then make a gentle back-of-mouth ch sound. Do not close it into k."],
 bach:["Bach · /bax/","After a, make ch with airflow at the back of the mouth."],
 deutsch:["Deutsch · /dɔʏtʃ/","eu sounds roughly like English oy. Finish with tsch, similar to the ch in church."],
 tschüss:["Tschüss · /tʃʏs/","Begin with tsch. Keep the tongue near a short i sound but round the lips for ü. End with a clear s."],
 mädchen:["Mädchen · /ˈmɛːtçən/","Stress the first syllable; ä is an open e-like vowel. Keep the ch in -chen soft."],
 schön:["schön · /ʃøːn/","sch is sh. Hold an e-like vowel with rounded lips for ö."],
 müde:["müde · /ˈmyːdə/","Stress the first syllable. Hold an ee-like tongue position and round the lips for ü; finish with a light unstressed e."],
 zwanzig:["zwanzig · /ˈtsvant͡sɪç/","Start with ts, then a v sound for w. In common standard German, final -ig has the soft ich-like ending; regional alternatives exist."],
 richtig:["richtig · /ˈʁɪçtɪç/","The first ch is soft. In common standard German, the -ig ending is also soft; regional variants are valid."],
 die:["die · /diː/","Hold the long ee sound represented by ie."],
 der:["der","Listen for the long e-like vowel and the ending. Learn the article together with its noun."],
 das:["das · /das/","Keep the a vowel short and finish with an unvoiced s."],
 wasser:["Wasser · /ˈvasɐ/","In German, W normally sounds like English v. Stress the first syllable and keep its a short."],
 vater:["Vater · /ˈfaːtɐ/","The V in Vater is pronounced f. Hold the a in the stressed first syllable."],
 vogel:["Vogel · /ˈfoːɡəl/","The V in Vogel is pronounced f. Hold the o vowel in the first syllable."],
 vier:["vier · /fiːɐ/","V here is f. Keep the ie vowel long."],
 straße:["Straße · /ˈʃtʁaːsə/","At the beginning, str starts with sht. The ß is an unvoiced s, and final e is unstressed."],
 schule:["Schule · /ˈʃuːlə/","sch sounds like sh. Hold the u vowel and keep the final e soft."],
 guten:["guten","Start with a hard g and a long u vowel. Keep the unstressed ending light."],
 früh:["früh · /fʁyː/","Keep the tongue in an ee-like position and round your lips for long ü. The h is not a separate sound here."],
};
function tipsFor(word){
 const w=String(word).normalize("NFC").toLocaleLowerCase("de-DE");
 if(EXACT[w]&&EXACT[w][0])return [{title:EXACT[w][0],text:EXACT[w][1]}];
 const t=[];const add=(title,text)=>{if(t.length<3)t.push({title,text})};
 if(/tsch/.test(w))add("tsch","Similar to the ch in English church.");
 else if(/sch/.test(w))add("sch","Usually the sound sh, as in English ship.");
 if(/^(sp|st)/.test(w))add("sp / st","At the beginning of many German words or syllables, these sound like shp / sht.");
 if(/(?:au|[aou])ch/.test(w))add("ch after a, o, u or au","Often the back-of-mouth ch sound as in Bach. Let air pass at the back of the mouth.");
 else if(/(?:[eiäöü]|[lnr])ch/.test(w))add("Soft ch","Often the soft ich-like sound. Let air pass between the tongue and the hard palate; listen to the model.");
 if(/ei|ai/.test(w))add("ei / ai","Usually a diphthong roughly like English eye.");
 if(/ie/.test(w))add("ie","Often represents the long ee sound, as in Liebe.");
 if(/eu|äu/.test(w))add("eu / äu","Usually a diphthong roughly like oy.");
 if(/ü/.test(w))add("ü","Move the tongue toward an ee-like position, then round the lips. Compare the sound with the model.");
 if(/ö/.test(w))add("ö","Keep an e-like tongue position and round the lips.");
 if(/ä/.test(w)&&!w.includes("äu"))add("ä","Listen for an e-like vowel; it can be short or long.");
 if(/w/.test(w))add("w","German w usually sounds like English v.");
 if(/z/.test(w)&&!w.includes("tsch"))add("z","German z usually has the ts sound.");
 if(/v/.test(w))add("v","V often sounds like f in words such as Vater; loanwords may use v. Listen to the model for this word.");
 if(/ß/.test(w))add("ß","An unvoiced s sound, not a b sound.");
 if(/ig$/.test(w))add("Final -ig","Often ends with the soft ich-like sound in common standard German; regional pronunciations vary.");
 if(/e$/.test(w)&&!/[ie]e$/.test(w))add("Final -e","In many unstressed word endings this is a light schwa sound, not a strong vowel.");
 if(!t.length)add("Listen and repeat","Listen slowly to this word. Repeat the syllables, then say the whole word at a natural pace.");
 return t
}
const SMALL=new Set(["der","die","das","ein","eine","einen","dem","den","des","ich","du","er","es","sie","wir","ihr","und","in","im","am","an","zu","ist"]);
function focusWords(result){
 let w=result.ops.filter(x=>x.kind==="different"||x.kind==="missing").map(x=>x.expected);
 if(!w.length){w=result.target.filter(x=>!SMALL.has(x));if(!w.length)w=result.target.slice()}
 // Give the clearest word-specific advice and avoid showing an entire paragraph
 // of tips for a sentence that the browser already understood.
 const unique=[...new Set(w)];
 if(result.status==="match")unique.sort((a,b)=>(EXACT[b]?1:0)-(EXACT[a]?1:0)||(tipsFor(b)[0].title==="Listen and repeat"?0:1)-(tipsFor(a)[0].title==="Listen and repeat"?0:1)||b.length-a.length);
 return unique.slice(0,result.status==="match"?1:3)
}
const messages={
 "not-allowed":"Microphone permission was not granted. Allow microphone access for this app in your browser, then try again.",
 "service-not-allowed":"Your browser or speech service blocked speech recognition. Try a browser with German speech recognition enabled.",
 "audio-capture":"No usable microphone was found. Check your Windows microphone input and browser permissions.",
 "no-speech":"No speech was recognized. Move closer to the microphone and try again.",
 "network":"The browser's speech recognition service could not connect. Check your connection and retry.",
 "language-not-supported":"German speech recognition is unavailable in this browser.",
 "aborted":"Listening was stopped. Try again whenever you are ready."
};
let session=null;
function close(){
 if(!session)return;
 session.dispose();session=null
}
function render({app,args,speech,height}){
 const text=String(args.text??""),repeat=!!args.repeat,key=JSON.stringify([text,repeat]);
 if(session&&session.key===key&&session.row.isConnected){height();return}
 close();app.replaceChildren();
 const row=make("div","","speech dvPronCoach"),controls=make("div","","dvPronControls"),status=make("div","","dvPronStatus"),feedback=make("div","","dvPronFeedback");
 status.setAttribute("role","status");status.setAttribute("aria-live","polite");status.hidden=true;
 feedback.hidden=true;feedback.setAttribute("aria-live","polite");
 let mic=null,disposed=false,busy=false,listening=false,received=false,timer=0,sequence=0;
 const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
 function settle(){
  clearTimeout(timer);timer=0;busy=false;listening=false;if(speakBtn){speakBtn.textContent="🎙 Speak & compare";speakBtn.setAttribute("aria-pressed","false")}
 }
 function writeStatus(s,kind=""){
  if(disposed)return;status.textContent=s;status.className="dvPronStatus"+(kind?" "+kind:"");status.hidden=!s;height()
 }
 function stopMic(){
  sequence++;const r=mic;mic=null;settle();if(r){try{r.abort()}catch(_){}}
 }
 function play(t,rate=1){
  if(busy){stopMic();writeStatus("Listening stopped. Press Speak & compare after hearing the model.")}
  speech(t,rate,"de-DE",s=>{if(s&&!disposed&&!busy)writeStatus(s,"dvPronError")})
 }
 const normal=button("🔊 Listen",()=>play(text)),slow=button("🐢 Slower",()=>play(text,.72));
 controls.append(normal,slow);
 const speakBtn=repeat?button("🎙 Speak & compare",start,"dvPronMic"):null;
 if(speakBtn){speakBtn.setAttribute("aria-pressed","false");controls.append(speakBtn)}
 function detail(result,heard){
  feedback.replaceChildren();feedback.hidden=false;const good=result.status==="match";feedback.className="dvPronFeedback "+(good?"dvPronGood":"dvPronRetry");
  const h=make("strong",good?"✓ Correct — understood!":"↻ Try again — different words recognized","dvPronHeading");
  feedback.append(h,make("div",good?"The browser recognized your target words.":"Compare what the browser heard with the model.","dvPronSummary"));
  const compareBox=make("div","","dvPronComparison");
  function field(label,value){const box=make("div","","dvPronField");box.append(make("span",label),make("strong",value));return box}
  compareBox.append(field("Target",text),field("Heard",heard));feedback.append(compareBox);
  if(!good){
   const diff=make("div","","dvPronDiff");
   result.ops.filter(x=>x.kind!=="same").slice(0,6).forEach(op=>{
    const line=make("div","","dvPronDiffLine");
    if(op.kind==="different")line.textContent="Expected: "+op.expected+"  •  Recognized: "+op.heard;
    else if(op.kind==="missing")line.textContent="Not recognized: "+op.expected;
    else line.textContent="Extra recognized word: "+op.heard;
    diff.append(line)
   });feedback.append(diff)
  }
  const focus=focusWords(result);
  if(focus.length){
   feedback.append(make("div",good?"Pronunciation tip":"Practice these target sounds","dvPronTipTitle"));
   for(const w of focus){
    const item=make("div","","dvPronTip");
    const display=(text.match(/[\p{L}\p{M}\p{N}]+/gu)||[]).find(x=>normalize(x)===w)||w;
    const top=make("div","","dvPronTipTop");top.append(make("strong",display),button("🔊 Hear word",()=>play(display,.82),"dvPronSmall"));item.append(top);
    tipsFor(w).forEach(t=>item.append(make("div",t.title+": "+t.text,"dvPronTipText")));
    feedback.append(item)
   }
  }
  const actions=make("div","","dvPronActions");
  actions.append(button("🐢 Hear full target slowly",()=>play(text,.72)),button("↻ Speak again",()=>start()));
  feedback.append(actions,make("div","This compares recognized words, not your exact accent or individual sounds. Tips are based on the target wording; recognition can make mistakes.","dvPronDisclaimer"));
  height()
 }
 function start(){
  if(disposed||!repeat)return;
  if(busy){if(mic&&listening){try{mic.stop();writeStatus("Checking what was heard…")}catch(_){stopMic();writeStatus("Listening stopped. Try again.")}}else{stopMic();writeStatus("Listening stopped. Try again.")}return}
  if(!SR){writeStatus("Speech recognition is not supported here. Try Chrome or Edge, or use Listen and repeat aloud.","dvPronError");return}
  try{
   // Never let model playback be picked up as the learner's speech.
   window.speechSynthesis?.cancel();feedback.hidden=true;feedback.replaceChildren();feedback.className="dvPronFeedback";
   received=false;busy=true;listening=false;
   const r=new SR(),generation=++sequence;mic=r;r.lang="de-DE";r.continuous=false;r.interimResults=false;r.maxAlternatives=1;
   const valid=()=>!disposed&&generation===sequence;
   speakBtn.textContent="■ Stop listening";speakBtn.setAttribute("aria-pressed","true");writeStatus("Starting microphone…");
   r.onstart=()=>{if(valid()){listening=true;writeStatus("🎙 Listening… say the German target aloud.","dvPronListening")}};
   r.onresult=e=>{
    if(!valid())return;
    const heard=Array.from(e.results||[]).filter(x=>x.isFinal!==false).map(x=>String(x[0]?.transcript??"")).join(" ").trim();
    if(!heard)return;
    received=true;const result=compare(text,heard);settle();mic=null;
    if(result.status==="empty"){writeStatus("No comparable words were recognized. Say the target again.","dvPronError");return}
    writeStatus("");detail(result,heard)
   };
   r.onerror=e=>{if(!valid()||received)return;received=true;settle();mic=null;writeStatus(messages[e.error]||"Speech recognition could not complete. Please retry.","dvPronError")};
   r.onend=()=>{if(!valid())return;settle();mic=null;if(!received)writeStatus("No speech was recognized. Try speaking a little more clearly or closer to the microphone.","dvPronError")};
   timer=setTimeout(()=>{if(valid()&&!received){stopMic();writeStatus("Listening timed out. Press Speak & compare to try again.","dvPronError")}},30000);
   r.start()
  }catch(e){stopMic();writeStatus("Microphone access or speech recognition is unavailable. Check your browser permissions and try again.","dvPronError")}
 }
 row.append(controls,status,feedback);app.append(row);
 session={key,row,dispose:()=>{disposed=true;stopMic()}};
 height()
}
window.DVPronunciation={render,close,compare,normalize,tipsFor,focusWords};
window.addEventListener?.("pagehide",close);
})();
