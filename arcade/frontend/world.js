/* Original low-poly WebGL environments. Three.js is bundled locally under MIT. */
(function(){
"use strict";
const T=window.THREE;
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const v=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
const palette={
 delivery:{sky:0xa7d8e9,floor:0x659b66,dark:0x234b36,accent:0xffc971},
 buzzer:{sky:0x163752,floor:0x365f70,dark:0x243b57,accent:0x86edcd},
 orchard:{sky:0xa6dbe7,floor:0x71af6b,dark:0x2c6949,accent:0xffcf61},
 maze:{sky:0x9cc9eb,floor:0x77ad9a,dark:0x286958,accent:0xe4c675},
 ghost:{sky:0x15283f,floor:0x314e58,dark:0x465c72,accent:0xffd982},
 launch:{sky:0x14253f,floor:0x394a68,dark:0x293e59,accent:0xa4daff},
 listen:{sky:0x1a405d,floor:0x376780,dark:0x2a4e66,accent:0x9de9e2}
};
const colors=[0xfdbe57,0x59cbb4,0xd390db,0x7ea6ec];
const mat=(color,other={})=>new T.MeshStandardMaterial({color,roughness:.73,metalness:.04,...other});
function mesh(g,geo,color,x=0,y=0,z=0,other={}){
 const m=new T.Mesh(geo,mat(color,other));m.position.set(x,y,z);g.add(m);return m;
}
function box(g,w,h,d,c,x=0,y=0,z=0){return mesh(g,new T.BoxGeometry(w,h,d),c,x,y,z)}
function sphere(g,r,c,x=0,y=0,z=0,sx=1,sy=1,sz=1){const m=mesh(g,new T.SphereGeometry(r,16,10),c,x,y,z);m.scale.set(sx,sy,sz);return m}
function cyl(g,r1,r2,h,c,x=0,y=0,z=0,n=12){return mesh(g,new T.CylinderGeometry(r1,r2,h,n),c,x,y,z)}
function cone(g,r,h,c,x=0,y=0,z=0,n=10){return mesh(g,new T.ConeGeometry(r,h,n),c,x,y,z)}
function ring(g,r,t,c,x=0,y=0,z=0){return mesh(g,new T.TorusGeometry(r,t,8,28),c,x,y,z)}
function group(parent,x=0,y=0,z=0){const g=new T.Group();g.position.set(x,y,z);parent.add(g);return g}
function disk(g,r,x,z,c=0x1a453c){const m=mesh(g,new T.CircleGeometry(r,24),c,x,.018,z,{transparent:true,opacity:.28,depthWrite:false});m.rotation.x=-Math.PI/2;return m}
function tree(g,x,z,color=0x3d8f60,height=2.5){
 const t=group(g,x,0,z);cyl(t,.12,.18,height*.52,0x8a6243,0,height*.26,0);cone(t,.8,height*.9,color,0,height*.73,0);cone(t,.61,height*.72,color,0,height*1.02,0);return t;
}
function cabin(g,x,z,col=0xe7c294){const b=group(g,x,0,z);box(b,2,1.5,2,col,0,.75,0);const roof=cone(b,1.72,1.2,0xaa6147,0,2.05,0,4);roof.rotation.y=Math.PI/4;box(b,.45,.77,.06,0x3a5c62,0,.4,1.03);box(b,.45,.42,.07,0xa1d5ed,-.6,1,1.03);return b;}
function robot(parent,color=0x91d7bd,kind="robot"){
 const g=group(parent);const shadow=disk(g,.62,0,0);
 const model=group(g);const body=group(model,0,.85,0);
 const base=kind==="human"?0xf4c4a4:kind==="lion"?0xeec16d:kind==="bear"?0x986c4d:kind==="tiger"?0xf3a64b:kind==="eagle"?0xaaadba:kind==="fox"?0xe79653:0x91d0cc;
 const dark=kind==="human"?0x49362c:kind==="eagle"?0xf0e4cf:kind==="lion"?0x9e6637:kind==="fox"?0x934e2b:0x594738;
 // Torso, layered chest, waist and stylized head.
 sphere(body,.45,color,0,0,0,.88,1.15,.75);box(body,.55,.26,.47,color,0,-.32,0);sphere(body,.15,0xeaf3d3,0,.05,.31,1,1,.3);
 const head=group(model,0,1.56,0);sphere(head,.39,base,0,0,0,1.05,1.04,.92);
 if(kind==="lion"){sphere(head,.44,dark,0,0,-.12,1.2,1.13,.46);sphere(head,.36,base,0,0,.075,1,1,.85);}
 if(["bear","lion","tiger","fox"].includes(kind)){
  [-1,1].forEach(s=>{if(kind==="fox"){const m=cone(head,.15,.35,base,s*.28,.36,0,5);m.rotation.z=-s*.23}else{sphere(head,.15,dark,s*.28,.29,0);sphere(head,.095,base,s*.28,.3,.105)}})
  sphere(head,.19,0xffeac5,0,-.13,.29,1.32,.8,.65);sphere(head,.075,0x403a37,0,-.055,.42,1.2,.85,.8);
  if(kind==="tiger"){[-1,1].forEach(s=>{for(let i=0;i<2;i++){const a=box(head,.045,.12,.025,dark,s*(.24+i*.04),.13-i*.14,.3);a.rotation.z=s*.7}})}
 }else if(kind==="eagle"){
  sphere(head,.32,0xf2f0e1,0,.06,.045,1.05,1,.94);const beak=cone(head,.14,.26,0xf3b446,0,-.06,.39,7);beak.rotation.x=Math.PI/2;
 }else if(kind==="human"){sphere(head,.36,dark,0,.15,-.035,1.02,.63,.97);sphere(head,.07,base,0,-.055,.36,.85,1,.85)}
 else {box(head,.55,.21,.06,0x1a3e4c,0,.035,.365);sphere(head,.05,0xffd47a,0,.47,0);cyl(head,.022,.022,.2,0xe6eed8,0,.37,0);}
 for(const s of [-1,1]){sphere(head,.055,0x18333d,s*.135,.04,.36,.88,1.22,.7);sphere(head,.019,0xffffed,s*.135-.013,.055,.409)}
 const arms=[],legs=[];
 for(const s of [-1,1]){
   const a=group(model,s*.43,1.06,0);sphere(a,.125,color,0,-.23,0,.92,1.8,.95);sphere(a,.14,base,0,-.43,0);arms.push(a);
   const l=group(model,s*.2,.48,0);sphere(l,.13,color,0,-.18,0,.96,1.5,1);box(l,.26,.18,.4,0x253d45,0,-.39,.08);legs.push(l);
 }
 g.userData={model,body,arms,legs,head,shadow,phase:Math.random()*6,punch:0};
 return g;
}
function charKind(avatar){return ({"🦁":"lion","🐻":"bear","🐯":"tiger","🦅":"eagle","🦊":"fox","👧":"human","👦":"human","🧒":"human","👩":"human","👨":"human"})[avatar]||"human"}
function animateChar(g,t,walking,punch=0){
 const d=g.userData;if(!d.model)return;
 const speed=walking?10:2.5,swing=walking?.67:.07,p=t*speed+d.phase;
 d.arms[0].rotation.x=Math.sin(p)*swing;d.arms[1].rotation.x=-Math.sin(p)*swing;
 d.legs[0].rotation.x=-Math.sin(p)*swing;d.legs[1].rotation.x=Math.sin(p)*swing;
 d.model.position.y=walking?Math.abs(Math.sin(p))*.055:Math.sin(p)*.012;
 d.head.rotation.y=Math.sin(t*1.7+d.phase)*.075;
 if(punch>0){d.arms[1].rotation.x=-Math.sin(Math.PI*clamp(punch/.35,0,1))*1.75;d.body.rotation.y=-punch*.6}else d.body.rotation.y=0;
}
class World{
 constructor(stage,id,cam){
  this.stage=stage;this.id=id;this.p=palette[id];this.scene=new T.Scene();this.scene.background=new T.Color(this.p.sky);
  this.scene.fog=new T.Fog(this.p.sky,24,65);
  this.camera=new T.PerspectiveCamera(43,1,.1,120);
  this.camera.position.set(...cam.pos);this.camera.lookAt(...cam.look);this.cam=cam;
  this.renderer=new T.WebGLRenderer({antialias:true,alpha:false,powerPreference:"low-power"});
  this.renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.5));
  this.renderer.outputColorSpace=T.SRGBColorSpace;
  this.renderer.toneMapping=T.ACESFilmicToneMapping;this.renderer.toneMappingExposure=1.18;
  this.renderer.domElement.className="world-canvas";this.renderer.domElement.tabIndex=0;this.renderer.domElement.setAttribute("aria-label","Interactive 3D game world");
  stage.append(this.renderer.domElement);
  this.labelLayer=document.createElement("div");this.labelLayer.className="labels";stage.append(this.labelLayer);
  const hemi=new T.HemisphereLight(0xffffef,0x35474e,2.45);this.scene.add(hemi);const sun=new T.DirectionalLight(0xffe7ba,2.1);sun.position.set(-5,12,8);this.scene.add(sun);
  this.floor=box(this.scene,90,.15,92,this.p.floor,0,-.12,0);
  this.labels=[];this.particles=[];this.vec=v();this.resizeObserver=new ResizeObserver(()=>this.resize());this.resizeObserver.observe(stage);this.resize();
 }
 resize(){let w=this.stage.clientWidth||640,h=this.stage.clientHeight||480;this.renderer.setSize(w,h,false);this.camera.aspect=w/h;this.camera.fov=w/h<1.1?60:(w/h<1.4?50:43);this.camera.updateProjectionMatrix()}
 label(node,text,offset=1.1,style="word"){
  const d=document.createElement("div");d.className="world-label "+style;d.textContent=text;this.labelLayer.append(d);
  this.labels.push({node,offset,d});return d
 }
 unlabel(node){this.labels=this.labels.filter(l=>{if(l.node===node){l.d.remove();return false}return true})}
 burst(x,y,z,color=0xffdc7e){for(let i=0;i<13;i++){const m=sphere(this.scene,.09,color,x,y,z);this.particles.push({m,v:v((Math.random()-.5)*5,Math.random()*3+.4,(Math.random()-.5)*5),life:.55+Math.random()*.4})}}
 update(dt){
  for(let i=this.particles.length-1;i>=0;i--){const p=this.particles[i];p.life-=dt;p.v.y-=dt*4;p.m.position.addScaledVector(p.v,dt);p.m.scale.setScalar(Math.max(0,p.life));if(p.life<=0){this.scene.remove(p.m);p.m.geometry.dispose();p.m.material.dispose();this.particles.splice(i,1)}}
  this.scene.updateMatrixWorld(true);this.camera.updateMatrixWorld();
  const cw=this.stage.clientWidth||640,ch=this.stage.clientHeight||480;
  for(const l of this.labels){
    l.node.getWorldPosition(this.vec);this.vec.y+=l.offset;this.vec.project(this.camera);
    if(this.vec.z>1||this.vec.z< -1||Math.abs(this.vec.x)>1.14||Math.abs(this.vec.y)>1.16){l.d.style.display="none";continue}
    l.d.style.display="block";l.d.style.left=((this.vec.x+1)*cw/2)+"px";l.d.style.top=((1-this.vec.y)*ch/2)+"px";
  }
  this.renderer.render(this.scene,this.camera)
 }
 destroy(){this.resizeObserver.disconnect();this.scene.traverse(o=>{if(o.geometry)o.geometry.dispose();if(o.material){if(Array.isArray(o.material))o.material.forEach(m=>m.dispose());else o.material.dispose()}});this.renderer.dispose();this.renderer.forceContextLoss();this.renderer.domElement.remove();this.labelLayer.remove()}
}
function moveChar(p,keys,dt,speed,bounds,collide=null){
 let dx=(keys.has("right")?1:0)-(keys.has("left")?1:0),dz=(keys.has("down")?1:0)-(keys.has("up")?1:0);
 if(dx||dz){const len=Math.hypot(dx,dz);dx/=len;dz/=len;let x=clamp(p.position.x+dx*dt*speed,bounds[0],bounds[1]),z=clamp(p.position.z+dz*dt*speed,bounds[2],bounds[3]);
  if(!collide||!collide(x,p.position.z))p.position.x=x;if(!collide||!collide(p.position.x,z))p.position.z=z;
  p.rotation.y=Math.atan2(dx,dz);return true}return false
}
function addScenery(w,theme){
 const g=group(w.scene);
 if(theme==="forest"||theme==="orchard"){for(let i=0;i<13;i++){const z=-10+i*1.8;tree(g,-9,z,i%2?0x397f5b:0x588f50,2.3+(i%3)*.3);tree(g,9,z,0x447e55,2.6)}}
 if(theme==="space"){for(let i=0;i<22;i++){const x=(i%2?1:-1)*(8+Math.sin(i)*1.5),z=-15+i*1.5;const s=cone(g,.4,1.1,colors[i%4],x,.55,z,5);s.rotation.y=i}}
 if(theme==="city"){for(let i=0;i<9;i++){const z=-21+i*4.8;cabin(g,-8.5,z,0xe5bd93);cabin(g,8.5,z,0xb4d3cd);tree(g,-11,z+2,0x427b54);tree(g,11,z+2,0x639557)}}
 return g
}
function avatar(w,ctx,x,z,color=0x77d6a8){const a=robot(w.scene,color,charKind(ctx.avatar));a.position.set(x,0,z);w.label(a,"YOU",2.12,"you");return a}
function crowd(w,ctx,positions){return (ctx.bots||[]).slice(0,3).map((b,i)=>{const a=robot(w.scene,[0xcda6e1,0xf6b46e,0x83bade][i],charKind(b.avatar));a.position.set(...positions[i]);w.label(a,b.name.replace(" (bot)","")+" • BOT",2.15,"bot");return a})}
function targetBox(w,c,index,x,z,y=.6){const g=group(w.scene,x,y,z);box(g,1.15,1.1,1.05,colors[index%4]);box(g,.18,1.14,1.08,0xfaf0c7);box(g,1.17,.13,1.08,0xfaf0c7,0,.35,0);w.label(g,c,1.06);return g}
function setNote(stage,text){const n=document.createElement("div");n.className="sceneNote";n.textContent=text;stage.append(n);return n}
function roadKart(g,color,kind){
 const a=group(g);box(a,1.28,.38,1.72,color,0,.44,0);box(a,1.05,.33,.95,0x233b42,0,.62,.18);box(a,1.23,.1,.22,0xffe4ab,0,.45,-.85);
 const wheels=[];for(const x of [-.74,.74])for(const z of [-.55,.55]){const wh=cyl(a,.29,.29,.2,0x24333c,x,.28,z,12);wh.rotation.z=Math.PI/2;wheels.push(wh);const cap=cyl(a,.13,.13,.22,0xbedbd8,x,.28,z,10);cap.rotation.z=Math.PI/2}
 const driver=robot(a,color,kind);driver.scale.setScalar(.56);driver.position.set(0,.58,.07);driver.rotation.y=Math.PI;
 a.userData={wheels,driver};return a;
}
function courier(stage,q,ctx){
 const w=new World(stage,"delivery",{pos:[0,10.8,15.8],look:[0,0,-5.5]});addScenery(w,"city");
 box(w.scene,13,.11,70,0x354d54,0,.02,-11);
 for(const x of [-6.5,6.5])box(w.scene,.26,.13,70,0xe6dba5,x,.04,-11);
 let lines=[];for(const x of [-3,0,3])for(let i=0;i<18;i++)lines.push(box(w.scene,.11,.025,1.4,0xf1e6ce,x,.1,-32+i*3.3));
 const lanes=[-4.5,-1.5,1.5,4.5];let selected=1,turnLock=0,pace=1,flash=0;
 const player=roadKart(w.scene,0x67d3a1,charKind(ctx.avatar));player.position.set(lanes[selected],0,5);w.label(player,"YOU",2,"you");
 const parcels=q.choices.map((c,i)=>targetBox(w,c,i,lanes[i],-22));
 const obstacles=[{x:lanes[0],z:-10},{x:lanes[2],z:-14},{x:lanes[1],z:-28}].map(({x,z},i)=>{const g=group(w.scene,x,0,z);cone(g,.37,.8,0xff884d,0,.4,0,10);box(g,.75,.1,.75,0x24383d,0,.06,0);return {g,used:false}});
 const bots=(ctx.bots||[]).map((b,i)=>{const bot=roadKart(w.scene,[0xe8a86b,0x9ca7e4,0xca84c5][i],charKind(b.avatar));bot.position.set(lanes[(i+2)%4],0,3-i*2);w.label(bot,b.avatar+" BOT",2,"bot");return bot});
 let resolved=false;const note=setNote(stage,"Checkpoint approaching • steer into the correct cargo lane");
 function press(k){if(k==="left"){selected=clamp(selected-1,0,3);turnLock=.22}if(k==="right"){selected=clamp(selected+1,0,3);turnLock=.22}}
 return {tick(dt,t,active){if(active&&!resolved){
   if(turnLock<=0){if(ctx.keys.has("left")){selected=clamp(selected-1,0,3);turnLock=.20}if(ctx.keys.has("right")){selected=clamp(selected+1,0,3);turnLock=.20}}else turnLock-=dt;
   const desired=lanes[selected];const diff=desired-player.position.x;player.position.x+=diff*Math.min(1,dt*8);player.rotation.z=-diff*.045;
   pace+=dt*(1-pace)*2;if(flash>0)flash-=dt;
   const speed=7.4*pace+(ctx.keys.has("up")?1.6:0)-(ctx.keys.has("down")?2:0);
   lines.forEach(l=>{l.position.z+=speed*dt;if(l.position.z>22)l.position.z-=59.4});
   parcels.forEach(p=>{p.position.z+=speed*dt;p.rotation.y=Math.sin(t*1.5)*.08});
   for(const o of obstacles){o.g.position.z+=speed*dt;if(!o.used&&Math.abs(o.g.position.z-5)<.7&&Math.abs(o.g.position.x-player.position.x)<.82){o.used=true;pace=.42;flash=.4;ctx.toast("Road marker! Slowdown");w.burst(player.position.x,.4,5,0xffb283);ctx.fx("bump")}}
   bots.forEach((b,i)=>{b.position.x+=(lanes[(i+2+Math.floor(t/3))%4]-b.position.x)*dt*1.8;b.position.z=2.1-i*1.8+Math.sin(t*.7+i)*2;animateChar(b.userData.driver,t,true)});
   animateChar(player.userData.driver,t,true);
   if(parcels[0].position.z>=4.8){resolved=true;const nearest=parcels.reduce((a,b)=>Math.abs(a.position.x-player.position.x)<Math.abs(b.position.x-player.position.x)?a:b);const i=parcels.indexOf(nearest);w.burst(nearest.position.x,.65,5,colors[i]);ctx.fx("collect");ctx.complete(q.choices[i],"Cargo collected!")}
 }w.update(dt)},press,destroy:()=>w.destroy()}
}
function orchard(stage,q,ctx){
 const w=new World(stage,"orchard",{pos:[0,9.4,13.6],look:[0,1.4,0]});addScenery(w,"orchard");
 box(w.scene,13,.1,11,0x95c98a,0,.006,0);
 for(let x=-5;x<=5;x+=2)for(let z=-4;z<=4;z+=2)disk(w.scene,.26,x,z,0x508957);
 const player=avatar(w,ctx,0,2.2);const bots=crowd(w,ctx,[[-5,0,3],[5,0,2],[-4,0,-3]]);
 const slots=[[-4,-1.3],[-1.3,1.15],[1.4,-.8],[4,1.25]];
 const fruits=q.choices.map((c,i)=>{const [x,z]=slots[i];const a=group(w.scene,x,6.3+i*.27,z);sphere(a,.48,[0xf16f66,0xf4c763,0xc487e2,0x70c884][i],0,0,0,1,1,1);cyl(a,.05,.07,.22,0x77523e,0,.46,0);const leaf=sphere(a,.17,0x327c45,.11,.48,0,1.4,.45,.65);leaf.rotation.z=.4;w.label(a,c,.85);disk(w.scene,.53,x,z,0x2a794f);return a});
 let resolved=false,wave=0;setNote(stage,"Catch the fruit as it reaches the ground!");
 return {tick(dt,t,active){if(active&&!resolved){
   const walking=moveChar(player,ctx.keys,dt,5.4,[-5.4,5.4,-3.8,3.8]);animateChar(player,t,walking);
   bots.forEach((b,i)=>{b.position.x=slots[(i+1)%4][0]+Math.sin(t+i)*.65;b.position.z=slots[(i+1)%4][1]+1+Math.sin(t*1.2+i)*.55;b.rotation.y=Math.sin(t+i);animateChar(b,t,true)});
   for(let i=0;i<fruits.length;i++){const f=fruits[i];f.rotation.y=t*1.3+i;f.position.y-=dt*(1.48+wave*.06);
    const dx=f.position.x-player.position.x,dz=f.position.z-player.position.z;
    if(f.position.y<1.32&&f.position.y>.22&&Math.hypot(dx,dz)<.96){resolved=true;w.burst(f.position.x,1,f.position.z,0xffd475);ctx.fx("collect");ctx.complete(q.choices[i],"Fruit caught!");break}
   }
   if(!resolved&&fruits.every(f=>f.position.y<-.5)){wave++;fruits.forEach((f,i)=>f.position.y=5.5+i*.23);ctx.toast("New fruit wave!")}
 }w.update(dt)},destroy:()=>w.destroy()}
}
function arena(stage,q,ctx){
 const w=new World(stage,"buzzer",{pos:[0,10.5,13.6],look:[0,.3,0]});
 box(w.scene,14,.14,13,0x3c737d,0,.03,0);for(let i=-6;i<=6;i+=2){box(w.scene,.045,.02,13,0x75919e,i,.11,0);box(w.scene,14,.02,.045,0x75919e,0,.11,i)}
 for(let i=0;i<4;i++){const x=i%2?6.8:-6.8,z=i<2?-6.2:6.2;cyl(w.scene,.26,.36,1.8,0xfec86e,x,.9,z);sphere(w.scene,.18,0xb7e5db,x,1.9,z)}
 const player=avatar(w,ctx,0,4.4,0x75d7a4);let punch=0,resolved=false;
 const bases=[[-4.5,-2.6],[-1.6,-2.1],[1.6,-2.5],[4.4,-2.6]];
 const targets=q.choices.map((txt,i)=>{const r=robot(w.scene,colors[i],"robot");r.position.set(bases[i][0],0,bases[i][1]);w.label(r,txt,2.22);return r});
 const bots=crowd(w,ctx,[[-5,0,4],[5,0,4],[0,0,-4.5]]);const note=setNote(stage,"Move close to a practice robot • Space / Punch");
 function press(k){if(k!=="action"||punch>0||resolved)return;punch=.35;ctx.fx("swing");let best=null,min=99;
  targets.forEach((r,i)=>{const d=r.position.distanceTo(player.position);if(d<min){min=d;best=i}});
  if(min<1.6){resolved=true;const target=targets[best];player.rotation.y=Math.atan2(target.position.x-player.position.x,target.position.z-player.position.z);w.burst(target.position.x,1.3,target.position.z,0xffd979);ctx.fx("collect");ctx.defer(()=>ctx.complete(q.choices[best],"Friendly practice hit!"),300)}
  else{ctx.toast("Move closer to a robot.")}
 }
 return {tick(dt,t,active){if(active){
   if(!resolved){const walking=moveChar(player,ctx.keys,dt,4.5,[-6,6,-5.2,5.2]);animateChar(player,t,walking,punch);punch=Math.max(0,punch-dt)}
   else {animateChar(player,t,false,punch);punch=Math.max(0,punch-dt)}
   targets.forEach((r,i)=>{const b=bases[i];r.position.x=b[0]+Math.sin(t*.95+i*1.2)*.45;r.position.z=b[1]+Math.cos(t*.85+i)*.6;r.rotation.y=Math.sin(t*.6+i)*.75;animateChar(r,t,true)});
   bots.forEach((b,i)=>{b.position.x=Math.cos(t*.6+i*2.1)*4.5;b.position.z=Math.sin(t*.6+i*2.1)*3.6;b.rotation.y=-t*.6;animateChar(b,t,true,Math.sin(t*2+i)>.9?.22:0)});
 }w.update(dt)},press,destroy:()=>w.destroy()}
}
// Build a seeded tree of accessible corridors. Only dead-end alcoves hold
// answer spirits, so the path to one never has to pass through another.
function labyrinthLayout(seed){
 let state=(Number(seed)>>>0)||123456;
 const rand=()=>{state=(state+0x6D2B79F5)|0;let t=Math.imul(state^(state>>>15),1|state);t=(t+Math.imul(t^(t>>>7),61|t))^t;return ((t^(t>>>14))>>>0)/4294967296};
 const shuffled=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(rand()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
 const start=[7,1],startId=12,pos=i=>[1+2*Math.floor(i/4),1+2*(i%4)];
 const edges=[];
 for(let i=0;i<16;i++){if(i%4<3)edges.push([i,i+1]);if(i<12)edges.push([i,i+4])}
 for(let tries=0;tries<150;tries++){
  const map=Array.from({length:9},()=>Array(9).fill("#")),parent=Array.from({length:16},(_,i)=>i),degree=Array(16).fill(0);
  const find=i=>{while(parent[i]!==i)i=parent[i];return i};
  for(let i=0;i<16;i++){const [r,c]=pos(i);map[r][c]="."}
  for(const [a,b] of shuffled(edges)){
   const pa=find(a),pb=find(b);if(pa===pb)continue;
   parent[pa]=pb;degree[a]++;degree[b]++;
   const [ar,ac]=pos(a),[br,bc]=pos(b);map[(ar+br)/2][(ac+bc)/2]="."
  }
  const leaves=degree.map((d,i)=>d===1&&i!==startId?i:-1).filter(i=>i>=0);
  if(leaves.length>=4)return {map:map.map(row=>row.join("")),start,locations:shuffled(leaves).slice(0,4).map(pos)}
 }
 // A known, connected branching map with four dead-end target alcoves.
 return {map:["#########","#.....#.#","#.###.#.#","#.#.....#","#.###.#.#","#.#...#.#","#.#.#.#.#","#.#.#.#.#","#########"],start,locations:[[7,5],[7,3],[7,7],[3,3]]}
}
function labyrinth(stage,q,ctx){
 const w=new World(stage,"ghost",{pos:[0,14,12],look:[0,0,0]});
 const {map,start,locations}=labyrinthLayout(ctx.seed),unit=1.43;
 const pos=(r,c)=>[(c-4)*unit,(r-4)*unit];
 for(let r=0;r<9;r++)for(let c=0;c<9;c++){
  const [x,z]=pos(r,c);
  if(map[r][c]==="#"){
   box(w.scene,unit-.035,.95,unit-.035,0x40576d,x,.48,z);
   box(w.scene,unit-.1,.14,unit-.1,0x678899,x,1.03,z)
  }else{
   box(w.scene,unit-.025,.07,unit-.025,(r+c)%2?0x476166:0x3f575d,x,.035,z)
  }
 }
 const [sx,sz]=pos(...start);const player=avatar(w,ctx,sx,sz,0x8ed7bb);player.scale.setScalar(.77);
 const spirits=q.choices.map((c,i)=>{
  const [x,z]=pos(...locations[i]);const g=group(w.scene,x,.5,z);
  const marker=ring(w.scene,.46,.055,colors[i],x,.09,z);marker.rotation.x=-Math.PI/2;
  sphere(g,.43,colors[i],0,.18,0,1,1.2,1);cyl(g,.33,.45,.44,colors[i],0,-.08,0);
  sphere(g,.06,0x263a50,-.13,.25,.37);sphere(g,.06,0x263a50,.13,.25,.37);
  const halo=ring(g,.45,.04,0xffd58a,0,.8,0);halo.rotation.x=Math.PI/2;
  sphere(g,.1,0xffdb94,0,.9,0);const label=w.label(g,c,1.12);
  return {g,label,marker,i}
 });
 const wall=(x,z)=>[[-.29,-.29],[.29,-.29],[-.29,.29],[.29,.29]].some(([dx,dz])=>{
  const c=Math.round((x+dx)/unit+4),r=Math.round((z+dz)/unit+4);
  return !map[r]||map[r][c]!=="."
 });
 let resolved=false;const note=setNote(stage,"Walk freely • move near a spirit, then press E or Space to confirm");
 function nearby(){
  let best=null,dist=.96;
  for(const s of spirits){const d=Math.hypot(s.g.position.x-player.position.x,s.g.position.z-player.position.z);if(d<dist){best=s;dist=d}}
  return best
 }
 function press(k){
  if(k!=="action"||resolved)return;
  const s=nearby();
  if(!s){ctx.toast("Get closer to a lantern spirit first. No points lost.");return}
  resolved=true;w.burst(s.g.position.x,1,s.g.position.z,0xffcb73);ctx.fx("collect");
  ctx.complete(q.choices[s.i],"Lantern answer confirmed!");
 }
 return {tick(dt,t,active){
  if(active&&!resolved){
   const moving=moveChar(player,ctx.keys,dt,3.7,[-5.2,5.2,-5.2,5.2],wall);animateChar(player,t,moving);
   const near=nearby();
   spirits.forEach(s=>{s.g.position.y=.6+Math.sin(t*2+s.i)*.22;s.g.rotation.y=Math.sin(t+s.i)*.35;s.label.classList.toggle("nearSpirit",near===s);s.marker.scale.setScalar(near===s?1.16+Math.sin(t*5)*.06:1)});
   const message=near?"Near: "+q.choices[near.i]+" • E / Space / Confirm answer":"Walk freely • touching a spirit does not select it";
   if(note.textContent!==message)note.textContent=message
  }
  w.update(dt)
 },press,destroy:()=>w.destroy()}
}
function platform(stage,q,ctx){
 const w=new World(stage,"maze",{pos:[0,6.6,19.5],look:[0,2.1,0]});
 // Floating stone platforms and a deep-looking cyan landscape.
 w.floor.position.y=-1.35;for(let i=0;i<16;i++){const x=-20+i*2.7;cone(w.scene,2.2,4+(i%3),0x7ea5a6,x,-.9,-8-(i%3)*2,4)}
 box(w.scene,16,.4,3.9,0x376a61,0,-.2,0);
 for(let i=0;i<16;i++)box(w.scene,.9,.07,3.7,0x75a99b,-7.5+i,.025,0);
 const spots=[[-5.85,1.0],[-1.95,1.78],[1.95,1.45],[5.85,.95]];
 const blocks=spots.map(([x,h],i)=>{box(w.scene,2.75,.45,2.9,0x385c61,x,h-.225,0);box(w.scene,2.76,.10,2.92,colors[i],x,h-.04,0);box(w.scene,.2,h+.3,.2,0x456b6e,x,h*.5-1,-.85);const g=group(w.scene,x,h+.5,0);const gem=mesh(g,new T.OctahedronGeometry(.39,0),colors[i],0,.17,0);w.label(g,q.choices[i],1.0);return {x,h,g,gem}});
 const player=avatar(w,ctx,0,0,0x67d4ae);let velocity=0,grounded=true,jumpReady=true,resolved=false;
 const bots=crowd(w,ctx,[[-7,0,.8],[7,0,-.6],[-.3,0,-.9]]);
 setNote(stage,"Run and jump • land on the platform carrying the correct word");
 function press(k){if((k==="action"||k==="up")&&grounded){velocity=7.35;grounded=false;ctx.fx("jump")}}
 return {tick(dt,t,active){if(active&&!resolved){
   const dx=(ctx.keys.has("right")?1:0)-(ctx.keys.has("left")?1:0);player.position.x=clamp(player.position.x+dx*dt*4.75,-7.8,7.8);
   if(dx)player.rotation.y=dx*Math.PI/2;const old=player.position.y;velocity-=dt*11;player.position.y+=velocity*dt;grounded=false;
   let floor=0;if(velocity<=0){for(const b of blocks){if(Math.abs(player.position.x-b.x)<1.36&&old>=b.h-.08&&player.position.y<=b.h)floor=Math.max(floor,b.h)}if(player.position.y<=floor){player.position.y=floor;velocity=0;grounded=true}}
   animateChar(player,t,!!dx);
   bots.forEach((b,i)=>{b.position.x=Math.sin(t*.65+i*2)*6.9;b.position.y=Math.max(0,Math.sin(t*2+i)*1.15);b.rotation.y=Math.cos(t*.65+i*2)>0?Math.PI/2:-Math.PI/2;animateChar(b,t,true)});
   for(let i=0;i<blocks.length;i++){const b=blocks[i];b.gem.rotation.y=t*1.8;b.gem.rotation.x=t*.7;if(grounded&&Math.abs(player.position.y-b.h)<.1&&Math.abs(player.position.x-b.x)<.88){resolved=true;w.burst(b.x,b.h+.7,0,colors[i]);ctx.fx("collect");ctx.complete(q.choices[i],"Platform reached!");break}}
 }w.update(dt)},press,destroy:()=>w.destroy()}
}
function orbit(stage,q,ctx){
 const w=new World(stage,"launch",{pos:[0,9.5,15.5],look:[0,1.1,-1]});addScenery(w,"space");
 box(w.scene,14,.1,14,0x435b76,0,.0,0);for(let i=-6;i<=6;i+=2){box(w.scene,.045,.02,14,0x90a1b0,i,.06,0)}
 const launchBase=group(w.scene,0,0,5.5);cyl(launchBase,.66,.83,.4,0x26475a,0,.24,0);const halo=ring(launchBase,.48,.065,0x8be1d6,0,.5,0);halo.rotation.x=Math.PI/2;
 const player=robot(w.scene,0x85d5b6,charKind(ctx.avatar));player.position.set(-1.4,0,5.5);w.label(player,"YOU",2.1,"you");const spots=[-4.5,-1.5,1.5,4.5];
 const targets=q.choices.map((c,i)=>{const g=group(w.scene,spots[i],1.4,-4.9);sphere(g,.55,colors[i],0,0,0);const r=ring(g,.67,.07,0xe6e7f3);r.rotation.x=Math.PI/2;w.label(g,c,.9);return g});
 let aim=0,charge=0,charging=false,shot=null,resolved=false;
 const reticle=ring(w.scene,.44,.05,0xffda7a,0,.12,-4.9);reticle.rotation.x=Math.PI/2;
 const orb=sphere(w.scene,.22,0xabe9ed,0,.68,5.5);const aimLine=new T.Line(new T.BufferGeometry(),new T.LineDashedMaterial({color:0xffdf90,dashSize:.23,gapSize:.14}));w.scene.add(aimLine);
 const note=setNote(stage,"Steer aim • hold Space to charge, release to launch");
 function press(k){if(k==="action"&&!shot&&!resolved){charging=true;charge=0;}}
 function release(k){if(k!=="action"||!charging||shot||resolved)return;charging=false;const power=clamp(charge,0.15,1.28),speed=9.1+power*2.3,tr=10.4/speed;shot={vx:aim/tr,vz:-speed,vy:(1.4-.68+3.5*tr*tr)/tr,age:0};orb.position.set(0,.68,5.5);ctx.fx("launch")}
 function pointer(e){if(shot||resolved)return;const r=w.renderer.domElement.getBoundingClientRect();aim=clamp(((e.clientX-r.left)/r.width-.5)*12.4,-5.4,5.4)}
 w.renderer.domElement.addEventListener("pointermove",pointer);
 return {tick(dt,t,active){if(active&&!resolved){
   if(!shot){aim=clamp(aim+((ctx.keys.has("right")?1:0)-(ctx.keys.has("left")?1:0))*dt*5,-5.5,5.5);if(charging)charge=Math.min(1.28,charge+dt);reticle.position.x=aim;
    const pp=Math.min(Math.max(charge,.5),1.28),sp=9.1+pp*2.3,tf=10.4/sp,vy=(1.4-.68+3.5*tf*tf)/tf;
    const coords=[];for(let j=0;j<=18;j++){const tt=tf*j/18;coords.push(v(aim*tt/tf,.68+vy*tt-3.5*tt*tt,5.5-sp*tt))}aimLine.geometry.dispose();aimLine.geometry=new T.BufferGeometry().setFromPoints(coords);aimLine.computeLineDistances();note.textContent=charging?"Charging… "+Math.round(charge/1.28*100)+"% • release to launch":"Aim at the matching moving beacon, then hold and release Space";
   }else{
    const oldz=orb.position.z;shot.age+=dt;orb.position.x+=shot.vx*dt;orb.position.z+=shot.vz*dt;orb.position.y+=shot.vy*dt;shot.vy-=dt*7;
    if(oldz>-4.9&&orb.position.z<=-4.9){let best=-1,d=100;targets.forEach((a,i)=>{const dist=Math.hypot(a.position.x-orb.position.x,(a.position.y-orb.position.y)*.65);if(dist<d){d=dist;best=i}});if(d<.88){resolved=true;w.burst(orb.position.x,orb.position.y,-4.9,0xffe6a4);ctx.fx("collect");ctx.complete(q.choices[best],"Beacon reached!")}}
    if(!resolved&&(orb.position.z<-7||orb.position.y<-.2)){shot=null;orb.position.set(0,.68,5.5);ctx.toast("Missed! Aim again.")}
   }
   targets.forEach((a,i)=>{a.position.x=spots[i]+Math.sin(t*.9+i*1.1)*.31;a.position.y=1.4+Math.sin(t*1.4+i)*.15;a.rotation.y=t*.8});
   animateChar(player,t,false);
 }w.update(dt)},press,release,destroy:()=>w.destroy()}
}
function echo(stage,q,ctx){
 const w=new World(stage,"listen",{pos:[0,7.5,15],look:[0,2.3,-2.5]});addScenery(w,"space");box(w.scene,14,.14,12,0x365d74,0,.02,0);
 const player=robot(w.scene,0x88d5bc,charKind(ctx.avatar));player.position.set(0,0,5.2);player.rotation.y=Math.PI;w.label(player,"YOU",2.03,"you");
 const spots=[-4.7,-1.65,1.65,4.7];
 const targets=q.choices.map((c,i)=>{const g=group(w.scene,spots[i],2.6,-3.4);sphere(g,.67,colors[i],0,0,0);sphere(g,.26,0x25475f,0,.02,.55);const r=ring(g,.81,.09,0xcadfed);r.rotation.x=Math.PI/2;const a=cone(g,.42,.7,colors[i],0,.72,0,6);w.label(g,c,1.18,"echo");return g});
 const ret=document.createElement("div");ret.className="crosshair";stage.append(ret);let nx=0,ny=0,shot=null,resolved=false;
 const ray=new T.Raycaster();const note=setNote(stage,"Listen to the German word • aim and fire a harmless pulse");
 // Floating aim reticle is driven by mouse or the keyboard.
 function positionRet(){ret.style.left=((nx+1)*50)+"%";ret.style.top=((1-ny)*50)+"%"}
 function pointer(e){const r=w.renderer.domElement.getBoundingClientRect();nx=clamp((e.clientX-r.left)/r.width*2-1,-.96,.96);ny=clamp(1-(e.clientY-r.top)/r.height*2,-.94,.94);positionRet()}
 function fire(){if(shot||resolved)return;ctx.fx("launch");ray.setFromCamera(new T.Vector2(nx,ny),w.camera);const hits=ray.intersectObjects(targets,true);let idx=-1,dest=ray.ray.at(23,v());if(hits.length){let n=hits[0].object;while(n&&!targets.includes(n))n=n.parent;idx=targets.indexOf(n);dest=hits[0].point.clone()}
  const start=v(0,1.35,5.15),m=sphere(w.scene,.12,0xeaffb6,...start.toArray());shot={m,from:start,to:dest,t:0,idx}
 }
 w.renderer.domElement.addEventListener("pointermove",pointer);w.renderer.domElement.addEventListener("pointerdown",e=>{pointer(e);if(ctx.isActive())fire()});positionRet();
 return {tick(dt,t,active){if(active&&!resolved){
   nx=clamp(nx+((ctx.keys.has("right")?1:0)-(ctx.keys.has("left")?1:0))*dt*.7,-.96,.96);ny=clamp(ny+((ctx.keys.has("up")?1:0)-(ctx.keys.has("down")?1:0))*dt*.7,-.94,.94);positionRet();
   targets.forEach((g,i)=>{g.position.x=spots[i]+Math.sin(t*1.05+i)*.42;g.position.y=2.2+Math.sin(t*1.5+i)*.52;g.position.z=-3.5+Math.cos(t*.7+i)*.6;g.rotation.y=t*.8});
   if(shot){shot.t+=dt*3;shot.m.position.lerpVectors(shot.from,shot.to,Math.min(1,shot.t));if(shot.t>=1){const idx=shot.idx;w.burst(shot.to.x,shot.to.y,shot.to.z,0xace9dc);w.scene.remove(shot.m);shot.m.geometry.dispose();shot.m.material.dispose();shot=null;if(idx>=0){resolved=true;ctx.fx("collect");ctx.complete(q.choices[idx],"Target tagged!")}else ctx.toast("Pulse missed — try again.")}}
   animateChar(player,t,false);
 }w.update(dt)},press(k){if(k==="action")fire()},destroy(){ret.remove();w.destroy()}}
}
window.DVWorld={_labyrinthLayout:labyrinthLayout,create(stage,id,q,ctx){
 if(!T)throw Error("Bundled Three.js did not load.");
 const f={delivery:courier,buzzer:arena,orchard,ghost:labyrinth,maze:platform,launch:orbit,listen:echo}[id];if(!f)throw Error("Unknown game");
 return f(stage,q,ctx)
}};
})();
