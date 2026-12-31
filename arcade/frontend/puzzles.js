/* Original bilingual puzzle engines. No external game artwork or code. */
(function(){
"use strict";
const el=(tag,text="",cls="")=>{const e=document.createElement(tag);if(text)e.textContent=text;if(cls)e.className=cls;return e};
function seeded(seed){let a=Number(seed)||123456;return ()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}
function memory(stage,q,ctx){
 const root=el("div","","puzzle");stage.append(root);
 const intro=el("p","Flip one German rune and its matching English rune. Remember their locations!","puzzleTitle");root.append(intro);
 const status=el("div","0 / "+q.pairs.length+" pairs • 0 misses","memoryStatus");root.append(status);
 const grid=el("div","","memoryGrid");root.append(grid);
 const rng=seeded(ctx.seed),cards=shuffle(q.pairs.flatMap((p,i)=>[{id:i,side:"de",text:p.de},{id:i,side:"en",text:p.en}]),rng);
 const matched=new Set();let first=null,busy=false,misses=0;
 const renderStatus=()=>status.textContent=matched.size+" / "+q.pairs.length+" pairs • "+misses+" misses";
 const nodes=cards.map((c,i)=>{const b=el("button","","rune");b.type="button";b.setAttribute("aria-label","Hidden rune "+(i+1));
  const inner=el("div","","runeInner"),back=el("div",["✧","◇","✦","⬡"][i%4],"runeFace runeBack"),front=el("div",c.text,"runeFace runeFront");
  inner.append(back,front);b.append(inner);grid.append(b);
  b.onclick=()=>{
   if(!ctx.isActive()||busy||matched.has(c.id)||first===i)return;
   b.classList.add("flipped");b.setAttribute("aria-label",c.text);ctx.fx("flip");
   if(first===null){first=i;return}
   const other=first;first=null;const a=cards[other];
   if(a.id===c.id&&a.side!==c.side){matched.add(c.id);b.classList.add("matched");nodes[other].classList.add("matched");b.disabled=true;nodes[other].disabled=true;ctx.fx("collect");ctx.toast("Rune pair unlocked!");renderStatus();
    if(matched.size===q.pairs.length)ctx.defer(()=>ctx.complete(q.pairs,"All four rune pairs recovered!"),450);
   }else{busy=true;misses++;renderStatus();ctx.fx("bump");ctx.defer(()=>{[b,nodes[other]].forEach(n=>{n.classList.remove("flipped");n.setAttribute("aria-label","Hidden rune")});busy=false},820)}
  };return b
 });
 return {tick(){},timeout:()=>q.pairs.filter((_,i)=>matched.has(i)),destroy:()=>root.remove()}
}
const N=6;
function matches(board){
 const found=new Set();
 for(let row=0;row<N;row++)for(let j=0;j<N-2;j++){const i=row*N+j;if(board[i]===board[i+1]&&board[i]===board[i+2]){found.add(i);found.add(i+1);found.add(i+2)}}
 for(let col=0;col<N;col++)for(let j=0;j<N-2;j++){const i=j*N+col;if(board[i]===board[i+N]&&board[i]===board[i+N*2]){found.add(i);found.add(i+N);found.add(i+N*2)}}
 return found;
}
const adj=(a,b)=>Math.abs(Math.floor(a/N)-Math.floor(b/N))+Math.abs(a%N-b%N)===1;
function legalMoves(board){
 const moves=[];
 for(let i=0;i<board.length;i++)for(const j of [i+1,i+N]){
  if(j>=board.length||!adj(i,j)||board[i]===board[j])continue;
  const b=board.slice();[b[i],b[j]]=[b[j],b[i]];
  const found=matches(b),types=[...new Set([...found].map(k=>b[k]))];
  if(types.length)moves.push({i,j,types})
 }
 return moves
}
function validBoard(board,n){const types=new Set(legalMoves(board).filter(m=>m.types.length===1).map(m=>m.types[0]));return matches(board).size===0&&types.size===n}
function newBoard(r,n){
 if(n!==3&&n!==4)throw Error("A crystal board needs three or four answer types.");
 // Every choice, including distractors, must have a real, unambiguous legal
 // swap. No answer can be inferred from which crystal is possible to match.
 for(let attempt=0;attempt<180;attempt++){
  const b=[];
  for(let i=0;i<N*N;i++){
   const row=Math.floor(i/N),col=i%N;
   const types=Array.from({length:n},(_,v)=>v).filter(v=>!(col>=2&&b[i-1]===v&&b[i-2]===v)&&!(row>=2&&b[i-N]===v&&b[i-2*N]===v));
   b.push(types[Math.floor(r()*types.length)])
  }
  if(validBoard(b,n))return b
 }
 // Deterministic verified fallback boards, shuffled by color. No dead end.
 const fallback=n===3?[1,1,2,2,0,1,0,1,2,1,0,2,2,0,0,2,2,1,0,1,2,0,1,0,0,0,1,2,1,0,1,2,1,2,0,1]:[2,1,3,2,0,2,1,2,3,1,0,3,2,1,0,2,3,2,0,1,3,0,2,0,1,0,0,3,2,0,0,3,1,3,0,2];
 if(!validBoard(fallback,n))throw Error("Crystal fallback invariant failed");
 const permutation=shuffle(Array.from({length:n},(_,i)=>i),r);return fallback.map(i=>permutation[i])
}
function crystal(stage,q,ctx){
 if(q.kind!=="crystal"||!q.tasks?.length)throw Error("Crystal mission content missing. Restart the server after installing the update.");
 const root=el("div","","puzzle crystalQuest"),header=el("div","","questHead"),title=el("div","","questTitle"),mission=el("div","","questProgress"),sentence=el("div","","questSentence"),clue=el("div","","questClue");
 header.append(title,mission);root.append(header,sentence);
 if(q.template){
  const transRow=el("div","","questTranslation"),trans=el("span",q.en,"translationText"),toggle=el("button","Show English","btn secondary small");toggle.type="button";trans.hidden=true;
  toggle.onclick=()=>{trans.hidden=!trans.hidden;toggle.textContent=trans.hidden?"Show English":"Hide English";toggle.setAttribute("aria-expanded",String(!trans.hidden))};
  toggle.setAttribute("aria-expanded","false");transRow.append(toggle,trans);root.append(transRow)
 }
 root.append(clue);stage.append(root);
 const layout=el("div","","crystalQuestLayout"),grid=el("div","","gemGrid"),side=el("div","","questSide");layout.append(grid,side);root.append(layout);
 const status=el("div","","questStatus"),card=el("div","","questFeedback"),choices=el("div","","questChoice"),advance=el("button","Next puzzle →","btn gold");advance.type="button";advance.hidden=true;
 side.append(status,card,choices,advance);
 const colors=[["#3b82cd","#205496","◆"],["#d65d83","#9d375f","⬢"],["#39aa89","#237658","✦"],["#d89b41","#9a651c","●"]];
 const rng=seeded(ctx.seed);let step=0,board=[],selected=null,locked=false,answers=[],moves=0,down=null,suppressClick=false,nodes=[],picked=null,ended=false;
 const task=()=>q.tasks[step];
 const display=(t,answer)=>t.capital?answer[0]?.toUpperCase()+answer.slice(1):answer;
 const correctCount=()=>answers.reduce((sum,a,i)=>sum+(a===q.tasks[i].answer?1:0),0);
 function paintHeader(){
  title.textContent="Puzzle "+(step+1)+" / "+q.tasks.length;
  mission.replaceChildren();q.tasks.forEach((t,i)=>{const dot=el("span",i<answers.length?(answers[i]===t.answer?"✓":"×"):String(i+1),"questDot"+(i<answers.length?(answers[i]===t.answer?" good":" wrong"):i===step?" active":""));dot.setAttribute("aria-label",i<answers.length?(answers[i]===t.answer?"Correct":"Incorrect"):("Puzzle "+(i+1)));mission.append(dot)});
  sentence.replaceChildren();sentence.hidden=!q.template;
  if(q.template){
   sentence.append(document.createTextNode(q.template[0]));
   for(let i=0;i<q.tasks.length;i++){
    const solved=i<answers.length;
    const blank=el("span",solved?display(q.tasks[i],q.tasks[i].answer):"___","questBlank"+(solved?" solved":i===step?" current":""));
    blank.setAttribute("aria-label",solved?"Correct form "+display(q.tasks[i],q.tasks[i].answer):"Blank "+(i+1));sentence.append(blank,document.createTextNode(q.template[i+1]))
   }
  }
  clue.replaceChildren();if(task().icon)clue.append(el("span",task().icon,"questIcon"));clue.append(el("span",task().prompt));
  status.textContent=correctCount()+" / "+q.tasks.length+" correct · "+moves+" swaps"
 }
 function render(animate=false){
  grid.replaceChildren();nodes=board.map((v,i)=>{
   const b=el("button","","gem"+(selected===i?" sel":"")+(animate?" drop":""));b.type="button";const c=colors[v];
   b.style.background="linear-gradient(145deg,"+c[0]+","+c[1]+")";
   b.append(el("span",c[2],"crystal"),el("span",task().choices[v]));b.setAttribute("aria-label",task().choices[v]+", row "+(Math.floor(i/N)+1)+" column "+(i%N+1));
   b.onclick=()=>{if(suppressClick){suppressClick=false;return}choose(i)};
   b.onpointerdown=e=>{if(!ctx.isActive()||locked)return;suppressClick=false;down={i,x:e.clientX,y:e.clientY};try{b.setPointerCapture(e.pointerId)}catch(_){}};
   b.onpointerup=e=>{
    if(!down)return;
    const dx=e.clientX-down.x,dy=e.clientY-down.y,start=down.i;down=null;
    if(Math.max(Math.abs(dx),Math.abs(dy))>15){
     const next=Math.abs(dx)>Math.abs(dy)?start+(dx>0?1:-1):start+(dy>0?N:-N);
     if(next>=0&&next<board.length&&adj(start,next)){suppressClick=true;swap(start,next)}
    }
   };
   b.onpointercancel=()=>{down=null};grid.append(b);return b
  });paintHeader()
 }
 function choose(i){
  if(!ctx.isActive()||locked||ended)return;
  if(selected===null){selected=i;render();return}
  if(selected===i){selected=null;render();return}
  if(adj(selected,i))swap(selected,i);else{selected=i;render()}
 }
 function swap(i,j){
  if(!ctx.isActive()||locked||ended)return;
  selected=null;locked=true;moves++;[board[i],board[j]]=[board[j],board[i]];
  render();const found=matches(board);
  if(!found.size){
   ctx.fx("bump");ctx.toast("No triple — try a different swap. No points lost.");
   ctx.defer(()=>{[board[i],board[j]]=[board[j],board[i]];locked=false;render()},220);return
  }
  const types=[...new Set([...found].map(k=>board[k]))];
  if(types.length>1){
   // A double match must not accidentally submit the wrong answer. Let the
   // player deliberately choose which of the matched groups to collect.
   card.replaceChildren(el("strong","Two groups matched!"),el("p","Choose which matched crystal to collect."));
   choices.replaceChildren();
   for(const v of types){
    const b=el("button",task().choices[v],"questSelect");b.type="button";b.onclick=()=>{if(ctx.isActive()&&picked===null){choices.replaceChildren();collect(v,found)}};choices.append(b)
   }
   return
  }
  collect(types[0],found);
 }
 function collect(type,found){
  if(picked!==null||ended)return;
  picked=task().choices[type];const t=task(),right=picked===t.answer;
  // Register the deliberate selection immediately. A timeout during the
  // visual effect cannot erase an answer the student has already submitted.
  answers.push(picked);paintHeader();
  for(const i of found)nodes[i]?.classList.add("pop");
  ctx.fx(right?"collect":"bump");
  ctx.defer(()=>{
   // Actual gravity drops after a matched group. Cascading matches are visual
   // bonus effects; they never become extra unrequested answers.
   drop(found,0,()=>{
    card.replaceChildren(el("strong",right?"Correct!":"Not quite — learn the form",right?"goodText":"wrongText"),el("div",t.de,"questAnswer"),el("p",right?t.explanation:("You matched: "+picked+". "+t.explanation)));
    const hear=el("button","🔊 Hear German","btn secondary small");hear.type="button";hear.onclick=()=>ctx.say?.(t.de);card.append(hear);
    advance.textContent=step===q.tasks.length-1?"Review mission →":"Next puzzle →";advance.hidden=false;advance.scrollIntoView({block:"nearest",behavior:"smooth"});
   });
  },250)
 }
 function drop(found,depth,done){
  for(let c=0;c<N;c++){
   let keep=[];for(let r=N-1;r>=0;r--){const i=r*N+c;if(!found.has(i))keep.push(board[i])}
   for(let r=N-1;r>=0;r--)board[r*N+c]=keep.length?keep.shift():Math.floor(rng()*task().choices.length)
  }
  render(true);const extra=matches(board);
  if(extra.size&&depth<2){ctx.defer(()=>{for(const i of extra)nodes[i]?.classList.add("pop");ctx.defer(()=>drop(extra,depth+1,done),235)},260)}
  else done()
 }
 function newTask(){
  selected=null;locked=false;picked=null;down=null;suppressClick=false;choices.replaceChildren();advance.hidden=true;
  card.replaceChildren(el("strong","Match 3 or more"),el("p","Swap neighbouring crystals. Collect the group that correctly answers the clue. Invalid swaps cost no points."));
  if(!q.template&&task().choices.join(",")==="der,die,das"){
   const guide=el("div","","genderGuide");
   [["der","masculine"],["die","feminine"],["das","neuter"]].forEach(([a,g],i)=>{
    const chip=el("span",a+" · "+g,"genderChip");chip.style.borderColor=colors[i][0];guide.append(chip)
   });card.append(guide)
  }
  board=newBoard(rng,task().choices.length);render(true);
 }
 advance.onclick=()=>{
  if(!ctx.isActive()||picked===null||ended)return;
  if(step===q.tasks.length-1){ended=true;ctx.complete(answers.slice(),"Mission complete: "+correctCount()+" of "+q.tasks.length+" answers correct.");return}
  step++;newTask()
 };
 newTask();
 return {tick(){},reviewing:()=>picked!==null,timeout:()=>{ended=true;return answers.slice()},destroy:()=>root.remove()}
}
function forge(stage,q,ctx){
 const root=el("div","","puzzle"),wrap=el("div","","forge");root.append(wrap);stage.append(root);
 wrap.append(el("p","Drag the moving blocks into the sentence slots. Tap blocks to move them if you prefer.","puzzleTitle"));
 const slots=el("div","","forgeSlots"),pool=el("div","","forgePool"),actions=el("div","","forgeControls");wrap.append(slots,pool,actions);
 const original=q.tokens.map((text,id)=>({id,text}));let remaining=original.slice(),placed=[];
 const check=el("button","Check sentence","btn gold"),reset=el("button","Reset blocks","btn secondary");actions.append(check,reset);
 function move(id,to){if(!ctx.isActive())return;const source=to==="slot"?remaining:placed,dest=to==="slot"?placed:remaining;const i=source.findIndex(x=>x.id===id);if(i<0)return;dest.push(source.splice(i,1)[0]);ctx.fx("flip");render()}
 function block(token,to){const b=el("button",token.text,"forgeBlock");b.draggable=true;b.type="button";b.onclick=()=>move(token.id,to);b.ondragstart=e=>{e.dataTransfer.setData("text/plain",String(token.id));e.dataTransfer.effectAllowed="move"};return b}
 function dropOn(node,to){node.ondragover=e=>e.preventDefault();node.ondrop=e=>{e.preventDefault();move(Number(e.dataTransfer.getData("text/plain")),to)}}
 dropOn(slots,"slot");dropOn(pool,"pool");
 function render(){slots.replaceChildren();pool.replaceChildren();for(const t of placed)slots.append(block(t,"pool"));for(let i=placed.length;i<original.length;i++)slots.append(el("div",String(i+1),"forgeSlot"));for(const t of remaining)pool.append(block(t,"slot"));check.disabled=placed.length!==original.length}
 check.onclick=()=>{if(ctx.isActive()&&!check.disabled)ctx.complete(placed.map(x=>x.text).join(" "),"Sentence assembled!")};reset.onclick=()=>{if(ctx.isActive()){placed=[];remaining=original.slice();render()}};render();
 return {tick(){},timeout:()=>placed.map(x=>x.text).join(" "),destroy:()=>root.remove()}
}
window.DVPuzzles={create(stage,id,q,ctx){return ({memory,tiles:crystal,builder:forge})[id](stage,q,ctx)},_matches:matches,_newBoard:newBoard,_seeded:seeded,_legalMoves:legalMoves,_validBoard:validBoard};
})();
