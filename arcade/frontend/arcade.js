/* Streamlit bridge, game lifecycle, feedback, accessibility and audio. */
(function(){
"use strict";
const app=document.getElementById("app"), el=(tag,text="",cls="")=>{const e=document.createElement(tag);if(text!==null&&text!=="")e.textContent=text;if(cls)e.className=cls;return e};
const send=(type,data={})=>parent.postMessage({isStreamlitMessage:true,type,...data},"*");
const height=()=>send("streamlit:setFrameHeight",{height:Math.max(42,Math.ceil(document.body.scrollHeight+4))});
const setValue=value=>send("streamlit:setComponentValue",{value,dataType:"json"});
const btn=(text,fn,cls="btn")=>{const b=el("button",text,cls);b.type="button";b.onclick=fn;return b};
const meta={
 delivery:{icon:"🏎️",sub:"3D RACING",how:"Pilot your kart into the lane containing the correct German cargo. Road markers slow you down. Animated rival karts race in solo bot mode.",keys:"← / → or A / D • W accelerates • S brakes",control:"Arrows to steer • Up accelerates • Down brakes",time:26,pad:["left","right","up","down"]},
 buzzer:{icon:"🤖",sub:"3D FRIENDLY ACTION",how:"Run through the training arena and get close to the robot carrying the correct word. Punch it to collect the answer. No real violence, only cartoon practice dummies.",keys:"WASD / Arrows • Space to punch",control:"Move to the matching robot • Punch when close",time:40,pad:["up","left","down","right","action"],action:"Punch"},
 orchard:{icon:"🍓",sub:"3D REFLEX CHALLENGE",how:"Run under the falling fruit with the correct German word. Catch it when it reaches your character. Missed fruit returns in a new wave.",keys:"WASD / Arrows to move",control:"Run beneath the correct fruit • Catch it as it falls",time:35,pad:["up","left","down","right"]},
 launch:{icon:"🪐",sub:"3D PROJECTILE LAB",how:"Find the matching beacon, move your aim, then charge and release the glowing orb. Account for the beacon's gentle movement.",keys:"← / → or A / D to aim • Hold and release Space",control:"Move the golden aim ring • Hold and release Launch",time:40,pad:["left","right","action"],action:"Hold / Launch"},
 ghost:{icon:"🕯️",sub:"3D MAZE ADVENTURE",how:"Explore a new maze every round. All four spirits are in reachable alcoves. Walk freely past any answer without losing points. Move close to the matching spirit, then deliberately confirm it.",keys:"WASD / Arrows to explore • E or Space to confirm",control:"Move near a spirit • E / Space / Confirm answer",time:65,pad:["up","left","down","right","action"],action:"Confirm answer"},
 maze:{icon:"🌉",sub:"3D PLATFORMER",how:"Run and jump between colorful sky platforms. Find the one carrying the correct word and land on it. You can jump from higher platforms.",keys:"← / → or A / D • Space or Up to jump",control:"Run left/right • Jump onto the matching platform",time:42,pad:["left","right","action"],action:"Jump"},
 listen:{icon:"🎧",sub:"3D AUDIO ACTION",how:"Press Listen to hear a German word. Track the moving drones, aim at its English meaning, and fire a harmless glowing pulse.",keys:"Mouse/tap to aim • Click or Space to fire • Arrows move reticle",control:"Listen, aim at a drone and fire • Tap targets on touch",time:40,pad:["up","left","down","right","action"],action:"Fire"},
 memory:{icon:"🃏",sub:"3D-FLIP MEMORY",how:"Turn over two hidden runes. Pair each German word with its English meaning before the timer runs out. Wrong pairs flip back.",keys:"Click / tap to reveal • remember each card position",control:"Match all four bilingual pairs",time:70,pad:[]},
 tiles:{icon:"💎",sub:"MATCH-THREE LANGUAGE QUEST",how:"Five missions: collect three vocabulary words, recall their grammatical genders, discover three new nouns, and complete two sentences with multiple blanks. Match three or more of the answer crystal. Each decision earns points separately, and feedback pauses the round clock.",keys:"Tap two adjacent crystals, or swipe • read feedback • advance",control:"Match 3+ of the answer • Every blank counts • Invalid swaps cost no points",time:140,pad:[]},
 builder:{icon:"🧩",sub:"WORD ORDER PUZZLE",how:"Build the German sentence from the shuffled word blocks. Drag or tap blocks to place them into the sentence slots, then check your sentence.",keys:"Drag and drop or tap • Check sentence to submit",control:"Place words in the correct order",time:55,pad:[]}
};
let args={},currentId=null,state=null,frame=0,last=0,engine=null,overlay=null,stage=null,hud={},raceCards=[],keys=new Set(),deferred=new Set(),audio=null,soundOn=true,screen=null;
function norm(v){return String(v??"").trim().toLocaleLowerCase("de").replace(/\s+/g," ").replace(/\.$/,"")}
function units(q){return q.kind==="crystal"?q.tasks.length:1}
function totalUnits(){return args.rounds.reduce((sum,q)=>sum+units(q),0)}
function submittedUnits(){return args.rounds.slice(0,state.answers.length).reduce((sum,q)=>sum+units(q),0)}
function correctUnits(q,a){
 if(q.kind==="crystal")return Array.isArray(a)?q.tasks.filter((t,i)=>typeof a[i]==="string"&&norm(a[i])===norm(t.answer)).length:0;
 if(q.kind==="pairs")return +(Array.isArray(a)&&q.pairs.length===a.length&&q.pairs.every(p=>a.some(x=>x&&x.de===p.de&&x.en===p.en)));
 return +(norm(q.answer)===norm(a))
}
function speech(text,rate=1,lang="de-DE",done){
 if(!window.speechSynthesis){done?.("Speech playback is unsupported in this browser.");return}
 try{
  speechSynthesis.cancel();let voice=speechSynthesis.getVoices().find(v=>v.lang.toLowerCase()==="de-de")||speechSynthesis.getVoices().find(v=>v.lang.toLowerCase().startsWith("de"));
  const u=new SpeechSynthesisUtterance(text);u.lang=lang;u.rate=rate;
  if(lang==="de-DE"&&voice)u.voice=voice;
  const pitch={"🦁":.75,"🐻":.68,"🐯":1.12,"🦅":.98,"👧":1.23,"👦":1.08,"🧒":1.17,"🦊":1.19};
  if(args.mode==="game")u.pitch=pitch[args.avatar]||1;
  u.onend=()=>done?.("");u.onerror=()=>done?.("Speech playback unavailable. Check your device's German speech voice.");
  speechSynthesis.speak(u)
 }catch(e){done?.("Speech unavailable.")}
}
function speechMode(){
 stopGame();
 if(!window.DVPronunciation){app.replaceChildren(el("div","Pronunciation update not loaded. Refresh the browser.","speech"));height();return}
 window.DVPronunciation.render({app,args,speech,height});
}
function fx(kind){
 if(!soundOn)return;
 try{
  audio=audio||new(window.AudioContext||window.webkitAudioContext)();if(audio.state==="suspended")audio.resume();
  const now=audio.currentTime,osc=audio.createOscillator(),gain=audio.createGain();
  const tones={collect:[740,1100,.16],bump:[170,80,.12],jump:[240,540,.13],launch:[420,160,.17],swing:[290,115,.11],flip:[480,610,.075],success:[650,950,.18],wrong:[190,130,.18],start:[540,820,.16]};
  const [a,b,d]=tones[kind]||tones.flip;osc.type=kind==="bump"?"triangle":"sine";osc.frequency.setValueAtTime(a,now);osc.frequency.exponentialRampToValueAtTime(b,now+d);gain.gain.setValueAtTime(.065,now);gain.gain.exponentialRampToValueAtTime(.001,now+d);osc.connect(gain);gain.connect(audio.destination);osc.start();osc.stop(now+d);
 }catch(e){}
}
function defer(fn,ms){const id=setTimeout(()=>{deferred.delete(id);if(state&&!state.finished)fn()},ms);deferred.add(id);return id}
function clearDeferred(){for(const x of deferred)clearTimeout(x);deferred.clear()}
function releaseAll(){for(const k of keys){try{engine?.release?.(k)}catch(e){}}keys.clear();document.querySelectorAll(".pad button").forEach(b=>b.classList.remove("pressed"))}
function stopGame(){cancelAnimationFrame(frame);frame=0;clearDeferred();releaseAll();if(engine){try{engine.destroy()}catch(e){}engine=null}state=null;overlay=null}
function active(){return !!(state&&state.live&&!state.paused&&!state.answered&&!state.finished)}
function press(k){if(!active())return;if(!keys.has(k)){keys.add(k);engine?.press?.(k)}}
function release(k){if(keys.has(k)){keys.delete(k);engine?.release?.(k)}}
function mapKey(k){if(args.game==="ghost"&&k.toLowerCase()==="e")return "action";return({ArrowUp:"up",w:"up",W:"up",ArrowDown:"down",s:"down",S:"down",ArrowLeft:"left",a:"left",A:"left",ArrowRight:"right",d:"right",D:"right"," ":"action",Spacebar:"action"})[k]}
document.addEventListener("keydown",e=>{if(args.mode!=="game"||!state)return;if(e.key==="Escape"&&state.live&&!state.answered){e.preventDefault();togglePause();return}const k=mapKey(e.key);if(k&&meta[args.game].pad.length&&active()){e.preventDefault();press(k)}});
document.addEventListener("keyup",e=>{const k=mapKey(e.key);if(k){if(active()&&meta[args.game]?.pad.length)e.preventDefault();release(k)}});
window.addEventListener("blur",()=>{if(state&&active()){state.paused=true;keys.clear();pauseModal()}});
document.addEventListener("visibilitychange",()=>{if(document.hidden&&state&&active()){state.paused=true;keys.clear();pauseModal()}});
function toast(text){if(!stage)return;const d=el("div",text,"toast");stage.append(d);defer(()=>d.remove(),1100)}
function makeModal(title,emoji,message,buttons,extra=null){
 if(overlay)overlay.remove();overlay=el("div","","overlay");const m=el("div","","modal");m.append(el("div",emoji,"mascot"),el("h2",title),el("p",message));
 if(extra)m.append(extra);const row=el("div","","buttons");for(const item of buttons)row.append(btn(item[0],item[1],item[2]||"btn"));m.append(row);overlay.append(m);stage.append(overlay);height();return m
}
function hideModal(){if(overlay){overlay.remove();overlay=null}stage?.focus({preventScroll:true})}
function pauseModal(){if(!state||state.answered||state.finished)return;makeModal("Paused","⏸️","Take a breath. Your round timer is paused.",[["Resume",()=>{state.paused=false;hideModal();last=performance.now()}, "btn gold"]]);}
function togglePause(){if(!state||!state.live||state.answered||state.finished)return;state.paused=!state.paused;keys.clear();if(state.paused)pauseModal();else hideModal()}
function currentRound(){return args.rounds[state.index]}
function progressPayload(event){return {event,match_id:args.match_id,answers:state.answers,elapsed:Math.round(state.elapsed*10)/10}}
function updateHUD(){
 if(!state)return;hud.round.textContent=(Math.min(state.index+1,args.rounds.length))+" / "+args.rounds.length;hud.points.textContent=Math.round(1000*state.correct/totalUnits());hud.combo.textContent=state.streak+"×";hud.time.textContent=Math.max(0,Math.ceil(state.remaining))+"s";hud.time.style.color=state.remaining<10?"#ffc2a7":"#ffd981";hud.pause.textContent=state.paused?"▶ Resume":"⏸ Pause";
 raceCards.forEach(c=>{
  if(c.type==="me"){const n=Math.round(1000*state.correct/totalUnits());c.score.textContent=n+" pts";c.line.style.width=(submittedUnits()/totalUnits()*100)+"%"}
  else if(c.type==="bot"){const duration=totalUnits()*17+c.index*5;const fraction=Math.min(1,state.elapsed/duration);const pts=Math.min(c.data.score,Math.round(c.data.score*fraction/10)*10);c.score.textContent=pts+" pts";c.line.style.width=(fraction*100)+"%"}
  else {const data=(args.rivals||[]).find(x=>x.name===c.data.name&&x.profile===c.data.profile)||c.data;c.score.textContent=Math.round(data.score??data.live_score??0)+" pts";c.line.style.width=(Math.min(1,(data.live_answered??(data.score!=null?totalUnits():0))/totalUnits())*100)+"%"}
 });
}
function createRace(){
 const r=el("div","","race"),rows=[{type:"me",data:{name:args.character||"You",avatar:args.avatar}},...(args.bots||[]).map((b,i)=>({type:"bot",data:b,index:i})),...(args.rivals||[]).map(b=>({type:"friend",data:b}))];
 raceCards=rows.map((row)=>{const card=el("div","","racecard "+row.type),name=el("div","","name"),lab=el("span",row.type==="me"?args.avatar+" YOU":row.data.avatar+" "+row.data.name),score=el("span","0 pts","points"),track=el("div","","track"),line=el("div","","line");line.style.width="0%";name.append(lab,score);track.append(line);card.append(name,track);r.append(card);return {...row,score,line}});
 return r;
}
function buildScreen(){
 app.replaceChildren();screen=el("section","","arc"+(args.game==="tiles"?" crystalArc":""));
 const top=el("header","","top"),brand=el("div","","brand"),icon=el("div",meta[args.game].icon,"brandIcon"),copy=el("div");copy.append(el("div",args.title,"heading"),el("div",meta[args.game].sub,"sub"));brand.append(icon,copy);
 const tools=el("div","","tools");const sound=btn("🔊 Sound",()=>{soundOn=!soundOn;sound.textContent=soundOn?"🔊 Sound":"🔇 Sound";if(!soundOn)window.speechSynthesis?.cancel()},"btn secondary small");
 hud.pause=btn("⏸ Pause",togglePause,"btn secondary small");tools.append(sound,hud.pause);top.append(brand,tools);
 const h=el("div","","hud");
 for(const [key,label,cls] of [["round",args.game==="tiles"?"Mission":"Round",""],["points","Language points",""],["combo","Streak",""],["time","Time","timer"]]){const b=el("div","","hudBox "+cls),v=el("strong","—");hud[key]=v;b.append(el("span",label),v);h.append(b)}
 const qs=el("div","","question");qs.append(el("div","📘","questionIcon"));const questionText=el("div","","questionText");questionText.append(el("small","A1 LANGUAGE MISSION"));hud.question=el("div","");questionText.append(hud.question);qs.append(questionText);
 if(args.game==="listen"){qs.append(btn("🔊 Listen",()=>speech(currentRound().de),"btn gold small"),btn("🐢 Slow",()=>speech(currentRound().de,.72),"btn secondary small"))}
 stage=el("div","","stage");stage.tabIndex=0;stage.setAttribute("aria-label","Game play area");
 const controls=el("div","","controls"),pad=el("div","","pad"),hint=el("span",meta[args.game].control,"hint");
 const labels={up:"↑",left:"←",down:"↓",right:"→",action:meta[args.game].action||"Action"};
 for(const k of meta[args.game].pad){const b=el("button",labels[k],k==="action"?"long":"");b.type="button";b.setAttribute("aria-label",k==="action"?meta[args.game].action:k);
  b.onpointerdown=e=>{e.preventDefault();b.setPointerCapture(e.pointerId);b.classList.add("pressed");press(k)};
  b.onpointerup=b.onpointercancel=e=>{e.preventDefault();b.classList.remove("pressed");release(k);stage.focus({preventScroll:true})};pad.append(b)}
 controls.append(hint,pad);screen.append(top,h,qs,stage,controls,createRace());
 if((args.bots||[]).length)screen.append(el("div","Bot race indicators are simulated benchmarks; your final language score is validated by Python.","legend"));
 if((args.rivals||[]).length)screen.append(el("div","Friend-room scores update during the match. Each player runs the same challenge in their own game world.","legend"));
 app.append(screen);height();
}
function newRound(showIntro=false){
 clearDeferred();keys.clear();if(engine){engine.destroy();engine=null}
 stage.replaceChildren();overlay=null;state.answered=false;state.paused=false;state.live=!showIntro;state.remaining=meta[args.game].time;
 const q=currentRound();hud.question.textContent=q.prompt;
 const ctx={keys,seed:(Number(args.seed)||12345)+state.index*99,avatar:args.avatar,bots:args.bots||[],complete,toast,fx,defer,isActive:active,say:text=>speech(text)};
 try{engine=(["tiles","memory","builder"].includes(args.game)?window.DVPuzzles:window.DVWorld).create(stage,args.game,q,ctx)}
 catch(e){console.error(e);state.live=false;makeModal("3D graphics unavailable","⚠️","This browser could not initialize the game. Enable hardware acceleration and reload, or use Crystal Cascade, Rune Memory Vault or Sentence Forge.",[]);updateHUD();height();return}
 if(showIntro){const extra=el("div",meta[args.game].keys,"keys");
  makeModal(args.title,meta[args.game].icon,meta[args.game].how,[["Start game",()=>{
   state.live=true;state.paused=false;hideModal();fx("start");last=performance.now();if(args.game==="listen")speech(q.de)
  },"btn gold"]],extra)
 }else{stage.focus({preventScroll:true});if(args.game==="listen"&&soundOn)speech(q.de)}
 try{engine?.tick(0,state.anim,false)}catch(e){console.error(e)}
 updateHUD();height()
}
function complete(answer,actionText=""){
 if(!state||!state.live||state.answered||state.finished)return;
 state.answered=true;state.live=false;state.paused=false;keys.clear();
 const q=currentRound(),gained=correctUnits(q,answer),right=gained===units(q);state.answers.push(answer);state.correct+=gained;if(right){state.streak++}else state.streak=0;fx(right?"success":"wrong");
 if(args.room) setValue(progressPayload("progress"));
 const extra=el("div");let rightAnswer=q.kind==="pairs"?q.pairs.map(p=>p.de+" — "+p.en).join(" • "):q.kind==="crystal"?q.de:q.answer;
 const ans=el("div",rightAnswer,"correct-answer");extra.append(ans,el("p",q.explanation||"Review the model answer."));if(q.en&&q.kind!=="pairs")extra.append(el("p","English: "+q.en));
 if(q.kind==="crystal"){
  const review=el("div","","questReview");
  q.tasks.forEach((t,i)=>{
   const chosen=Array.isArray(answer)?answer[i]:null,ok=typeof chosen==="string"&&norm(chosen)===norm(t.answer);
   const line=el("div","","questReviewItem");
   line.append(el("strong",(ok?"✓ ":"✗ ")+t.de),el("p",(ok?"":("Your match: "+(chosen??"not answered")+". "))+t.explanation));review.append(line)
  });extra.append(review)
 }
 const buttons=[["🔊 Hear German",()=>speech(q.de||q.pairs?.map(p=>p.de).join(". ")||q.answer),"btn secondary small"],[state.index===args.rounds.length-1?"Finish match →":"Next challenge →",()=>{
   state.index++;if(state.index>=args.rounds.length)finish();else newRound(false)
 },"btn gold"]];
 makeModal(right?"Correct!":"Keep learning!",right?"🌟":"💡",(actionText? actionText+" ":"")+(right?"Excellent German!":"Here's the correct answer."),buttons,extra);
 const h=overlay?.querySelector("h2");if(h)h.classList.add(right?"success":"wrong");
 updateHUD();
}
function finish(){
 if(state.finished)return;state.finished=true;state.live=false;clearDeferred();keys.clear();if(engine){engine.destroy();engine=null}
 stage.replaceChildren();const done=el("div","","result-screen"),inner=el("div");
 inner.append(el("div","🏆","medal"),el("h2","Match complete!"),el("p",state.correct+" / "+totalUnits()+" language challenges correct"),el("h2",Math.round(1000*state.correct/totalUnits())+" pts"),el("p","Your result has been sent to the scoreboard."));done.append(inner);stage.append(done);
 updateHUD();setValue(progressPayload("finish"));height()
}
function loop(now){
 if(!state)return;const dt=Math.min(.06,Math.max(0,(now-last)/1000));last=now;
 if(active()){if(!engine?.reviewing?.()){state.elapsed+=dt;state.remaining-=dt}state.anim+=dt;if(state.remaining<=0){const a=engine?.timeout?.()??"";complete(a,"Time is up!")}}
 if(engine&&active())try{engine.tick(dt,state.anim,true)}catch(e){console.error("Game engine error:",e);state.live=false;makeModal("Game paused","⚠️","A graphics error interrupted this round. Exit the match and try again.",[])}
 if(state)updateHUD();frame=requestAnimationFrame(loop)
}
function launchGame(){
 stopGame();state={index:0,answers:[],correct:0,streak:0,elapsed:0,anim:0,live:false,paused:false,answered:false,finished:false,remaining:0};hud={};buildScreen();newRound(true);last=performance.now();frame=requestAnimationFrame(loop)
}
window.addEventListener("message",e=>{
 if(e.source!==parent||e.data?.type!=="streamlit:render")return;
 args=e.data.args||{};
 if(args.mode==="speech"){if(currentId!==null)currentId=null;speechMode()}
 else if(args.mode==="game"&&Array.isArray(args.rounds)&&args.rounds.length){
  window.DVPronunciation?.close();
  if(currentId!==args.match_id){currentId=args.match_id;launchGame()}else{updateHUD();height()}
 }
});
send("streamlit:componentReady",{apiVersion:1});height();new ResizeObserver(height).observe(app);
})();
