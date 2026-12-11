// FROST HARBOR PV: records real gameplay frame by frame (the game clock is stepped 1/FPS per frame, so the video is smooth
// whatever the machine's speed), then joins the frames with ffmpeg.
// Usage (server running at the repo root: python3 -m http.server 8791 &):
//   node tools/pv-harbor.js <out dir> [scene list, e.g. "aerial,mobs,crab,whale,ship"]   -> <out dir>/pv.mp4
// env: FPS (30), W/H (1280x720), ONLY_FRAMES=1 (keep the jpgs, no mp4)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{execSync}=require('child_process');
const OUT=process.argv[2]||'/tmp/pv',LIST=(process.argv[3]||'aerial,mobs,crab,whale,ship').split(','),E=process.env,FPS=+(E.FPS||30),W=+(E.W||1280),H=+(E.H||720);
fs.mkdirSync(OUT,{recursive:true});
(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:W,height:H}}),p=await c.newPage();const errs=[];
 await p.addInitScript(()=>{for(const k of['rg_name','t_rg_name'])localStorage.setItem(k,'PILOT');for(const k of['rg_tut','t_rg_tut'])localStorage.setItem(k,'1')});
 await p.route(/\/index\.html$/,async rt=>{const res=await rt.fetch();let t=await res.text();
  t=t.replace("if(!/\\/test\\//.test(location.pathname))return;","");
  t=t.replace("function loop(t){\n  requestAnimationFrame(loop);","function loop(t){\n  if(!window.__MAN)requestAnimationFrame(loop);");
  t=t.replace("const cfg={",`window.__T=()=>({launch,nextWave,enemies,P,V,cam,scene,R,spawn,ARENA,modelsP,nearest,useBody,useLeg,AB,joy,inp,upper,
    get state(){return state},get phase(){return phase},setSP(ph,s){phase=ph;sub=s},setDif(v){DIF=v},clearTo(){toSpawn=[]},get lockT(){return lockT},setLock(e){lockT=e},
    setYaw(y,pt){camYaw=y;if(pt!=null)camPitch=pt},get camYaw(){return camYaw},step(dt){window.__tt=(window.__tt||performance.now())+dt*1000;loop(window.__tt)}});const cfg={`);
  rt.fulfill({response:res,body:t})});
 p.on('pageerror',e=>errs.push(e.message));
 await p.goto('http://localhost:8791/index.html');await p.waitForTimeout(3500);
 await p.evaluate(async()=>{const b=document.getElementById('dlOk');if(b&&b.offsetParent)b.click();await __T().modelsP});await p.waitForTimeout(1500);
 for(let k=0;k<6;k++){await p.evaluate(()=>[...document.querySelectorAll("button")].filter(x=>/^(決定|受け取る|閉じる|OK)$/.test(x.textContent.trim())&&x.offsetParent).forEach(x=>x.click()));await p.waitForTimeout(200)}
 /* overlay: captions + fade; hide the test-build marks and the mouse hint */
 await p.addStyleTag({content:`#plh,.lvdbg,#ver,#testMark,[class*=testb],#hurt{display:none!important}
  #pvF{position:fixed;inset:0;background:#000;opacity:0;z-index:99998;pointer-events:none}
  #pvT{position:fixed;inset:0;z-index:99999;pointer-events:none;display:flex;flex-direction:column;justify-content:center;align-items:center;color:#fff;font-family:'Segoe UI',sans-serif;text-shadow:0 2px 14px #000c;opacity:0}
  #pvT .k{font:700 ${Math.round(H*.03)}px sans-serif;letter-spacing:.5em;color:#ff7a2a}#pvT .t{font:900 ${Math.round(H*.1)}px sans-serif;letter-spacing:.08em}#pvT .s{font:700 ${Math.round(H*.04)}px sans-serif;margin-top:.3em}
  #pvC{position:fixed;left:4%;bottom:12%;z-index:99999;pointer-events:none;color:#fff;font:800 ${Math.round(H*.045)}px sans-serif;text-shadow:0 2px 10px #000;opacity:0;border-left:6px solid #ff5a1e;padding-left:.5em}
  #pvC small{display:block;font:700 ${Math.round(H*.026)}px sans-serif;color:#cfe6ff;letter-spacing:.1em}`});
 await p.evaluate(()=>{for(const id of['pvF','pvT','pvC']){const d=document.createElement('div');d.id=id;document.body.appendChild(d)}window.__MAN=true;/* the test build's TEST mark (wherever it is drawn) */for(const e of document.querySelectorAll('body *')){const own=[...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join('').trim();const af=getComputedStyle(e,'::after').content+getComputedStyle(e,'::before').content;if(own==='TEST'||/TEST/.test(af))e.style.setProperty('display','none','important')}});
 await p.waitForTimeout(300);
 let fn=0;const dt=1/FPS;
 const shot=async()=>{await p.screenshot({path:path.join(OUT,'f'+String(fn++).padStart(5,'0')+'.jpg'),type:'jpeg',quality:88})};
 /* run n frames: js(i,n) runs in the page before each step (autopilot / camera), cam(i,n) after it (custom camera re-render) */
 const run=async(n,pre,post,rec=true)=>{for(let i=0;i<n;i++){await p.evaluate(([i,n,pre,post,dt])=>{const T=__T();/* a supply drop: take the first crate so the fight goes on */if(T.state==='pick'){const pc=document.querySelector('#pkC .pc');if(pc)pc.click()}if(pre)(new Function('T','i','n','dt',pre))(T,i,n,dt);T.step(dt);if(post)(new Function('T','i','n','dt',post))(T,i,n,dt)},[i,n,pre,post,dt]);if(rec)await shot()}};
 const ff=async(sec,pre)=>{await run(Math.round(sec/.05),pre,null,false)};/* fast-forward without recording (big steps) */
 const ui=(sel,html,op)=>p.evaluate(([s,h,o])=>{const d=document.getElementById(s);if(h!=null)d.innerHTML=h;if(o!=null)d.style.opacity=o},[sel,html,op]);
 const fadeIO=(len)=>`const f=document.getElementById('pvF');f.style.opacity=Math.max(0,1-i/${len},(i-(n-${len}))/${len});`;
 /* autopilot: like the home demo — keep at range, circle, face and shoot the target */
 const AUTO=`const t=T.enemies.find(o=>o.type==='boss')||((T.lockT&&T.enemies.includes(T.lockT))?T.lockT:T.nearest(T.P.pos,140));T.P.hp=T.P.max;let mx=0,mz=0;if(t){const dx=t.m.position.x-T.P.pos.x,dz=t.m.position.z-T.P.pos.z,dd=Math.hypot(dx,dz)||1,ux=dx/dd,uz=dz/dd,want=window.__RNG||22,rad=Math.max(-1,Math.min(1,(dd-want)/10)),sg=Math.sin(i*.012)>0?1:-1;mx=ux*rad-uz*sg*.8;mz=uz*rad+ux*sg*.8;const ty=Math.atan2(dx,dz);T.setYaw(T.camYaw+Math.atan2(Math.sin(ty-T.camYaw),Math.cos(ty-T.camYaw))*.12,window.__PIT)}
    const r=Math.hypot(T.P.pos.x,T.P.pos.z);if(r>T.ARENA*.6){mx-=T.P.pos.x/r;mz-=T.P.pos.z/r}const y=T.camYaw,fx=Math.sin(y),fz=Math.cos(y),rx=-Math.cos(y),rz=Math.sin(y);T.joy.x=Math.max(-1,Math.min(1,mx*rx+mz*rz));T.joy.y=Math.max(-1,Math.min(1,-(mx*fx+mz*fz)));T.inp.all=!!t&&!window.__HOLD;`;
 const startMap=async(stage,dif)=>{await p.evaluate(([s,d])=>{const T=__T();T.setDif(d);T.launch(s,'harbor')},[stage,dif]);for(let k=0;k<400;k++){const s=await p.evaluate(()=>__T().state);if(s==='play')break;await p.evaluate(()=>__T().step(.05))}
   await p.evaluate(()=>{const T=__T();T.P.hp=T.P.max})};
 const toBoss=async()=>{await p.evaluate(()=>{const T=__T();T.enemies.length=0;T.clearTo();T.setSP('ruins',3);T.nextWave()});for(let k=0;k<600;k++){const s=await p.evaluate(()=>{const T=__T();T.P.hp=T.P.max;return T.phase+'/'+T.state});if(s==='boss/play')break;await p.evaluate(()=>__T().step(.05));await p.waitForTimeout(5)}};
 const CHASE=(D,Hh)=>`{const t=T.enemies.find(o=>o.type==='boss')||((T.lockT&&T.enemies.includes(T.lockT))?T.lockT:T.nearest(T.P.pos,160));if(t){const P=T.P.pos,q=t.m.position,dx=q.x-P.x,dz=q.z-P.z,L=Math.hypot(dx,dz)||1,c=T.cam;const want=new T.V(P.x-dx/L*${D}+dz/L*4,T.P.y+${Hh},P.z-dz/L*${D}-dx/L*4);window.__cp=window.__cp||want.clone();window.__cp.lerp(want,.08);c.position.copy(window.__cp);const qy=Math.max(q.y||0,t.y||0),ly=(qy+T.P.y)*.5+2;window.__cl=window.__cl||new T.V(q.x,ly,q.z);window.__cl.lerp(new T.V(P.x+dx*.55,ly,P.z+dz*.55),.1);c.lookAt(window.__cl);T.R.render(T.scene,c)}}`;
 const bossE=`const e=T.enemies.find(o=>o.type==='boss');`;
 const ORBIT=(R,Hh,a0,a1,lk)=>`const u=i/n,a=${a0}+(${a1}-${a0})*(u*u*(3-2*u)),c=T.cam;c.position.set(Math.sin(a)*${R},${Hh},Math.cos(a)*${R});c.lookAt(${lk||'0,0,0'});T.R.render(T.scene,c);`;
 const hud=on=>p.evaluate(o=>{document.getElementById('hud').style.visibility=o?'':'hidden';document.getElementById('ctl').style.setProperty('display','none','important');/* the on-screen pad and the ability buttons (PC shows them too) */const hid=el=>{if(!el)return;let e=el;while(e.parentElement&&e.parentElement!==document.body&&e.parentElement.id!=='hud')e=e.parentElement;if(e!==document.body&&e.id!=='hud')e.style.setProperty('display','none','important')};hid(document.getElementById('fireC'));hid([...document.querySelectorAll('body *')].find(x=>x.childElementCount===0&&x.textContent.trim()==='左Shift'))},on);

 for(const sc of LIST){console.log('scene',sc,new Date().toISOString());await p.evaluate(()=>{window.__cp=null;window.__cl=null});
  if(sc==='aerial'){/* the field from high above, circling; then the boss ice floor */
   await startMap(1,0);await p.evaluate(()=>{const T=__T();T.enemies.length=0;T.clearTo()});await ff(7);await hud(false);
   await ui('pvT','<div class="k">NEW MAP</div><div class="t">FROST HARBOR</div><div class="s">凍結港湾</div>',null);
   await run(Math.round(FPS*6),`const o=document.getElementById('pvT');o.style.opacity=Math.min(1,Math.max(0,(i-${FPS*.6})/${FPS*.6}))*Math.min(1,Math.max(0,(n-i-${FPS*.5})/${FPS*.6}));`+fadeIO(Math.round(FPS*.5)),ORBIT(120,58,0,1.6));
   await ui('pvT',null,0);
   await toBoss();await p.evaluate(()=>{const T=__T();T.enemies.length=0;T.clearTo()});
   await run(Math.round(FPS*4.5),fadeIO(Math.round(FPS*.4)),ORBIT(95,40,2.2,3.4));
   await hud(true)}
  if(sc==='mobs'){/* the harbor's own creatures, in a real fight */
   await startMap(2,0);await p.evaluate(()=>{const T=__T();T.enemies.length=0;T.clearTo();const P=T.P.pos,V=T.V;
     const put=(k,x,z)=>T.spawn(k,new V(P.x+x,0,P.z+z));put('kolga',-10,46);put('kolga',26,58);put('mjoll',-8,26);put('mjoll',6,30);put('mjoll',14,24);put('drifa',-14,34);put('drifa',10,40);put('drifa',0,44);put('manta',18,50);T.setYaw(0,.22)});
   await p.evaluate(()=>{window.__RNG=20;window.__PIT=.2});await ff(1.2,AUTO);
   await hud(true);await ui('pvC','凍てつく港の新たな敵<small>Kólga ・ Drífa ・ Mjöll ・ Rán</small>',null);
   await run(Math.round(FPS*7),AUTO+fadeIO(Math.round(FPS*.4))+`document.getElementById('pvC').style.opacity=Math.min(1,i/${FPS*.4})*Math.min(1,(n-i)/${FPS*.4});`+`if(T.enemies.length<6){const P=T.P.pos,V=T.V;T.spawn(['mjoll','drifa','kolga'][i%3],new V(P.x+(Math.random()-.5)*40,0,P.z+40))}`,CHASE(13,5));
   await ui('pvC',null,0)}
  if(sc==='crab'){/* AEGIR: its crescent slashes */
   await startMap(1,1);await toBoss();await p.evaluate(()=>{window.__RNG=16;window.__PIT=.18});
   for(let k=0;k<400;k++){const s=await p.evaluate(()=>{const T=__T();const e=T.enemies.find(o=>o.type==='boss');return !!e&&!(e.mat>0)&&!e.intro&&!e.call});if(s)break;await p.evaluate(()=>__T().step(.05))}
   await ff(1.5,AUTO);
   await hud(true);await ui('pvC','AEGIR<small>氷殻蟹 ― STAGE 1 BOSS</small>',null);
   await run(Math.round(FPS*8),AUTO+fadeIO(Math.round(FPS*.4))+`document.getElementById('pvC').style.opacity=Math.min(1,i/${FPS*.4})*Math.min(1,(n-i)/${FPS*.4});`,CHASE(15,6));
   await ui('pvC',null,0)}
  if(sc==='whale'){/* BALDR: the giant maw beam */
   await startMap(2,1);await toBoss();await p.evaluate(()=>{window.__RNG=30;window.__PIT=-.05});
   for(let k=0;k<400;k++){const s=await p.evaluate(()=>{const T=__T();const e=T.enemies.find(o=>o.type==='boss');return !!e&&!(e.mat>0)&&!e.call});if(s)break;await p.evaluate(()=>__T().step(.05))}
   await p.evaluate(()=>{const T=__T();const e=T.enemies.find(o=>o.type==='boss');if(e)e.phs=1});
   /* wait until the maw beam starts charging, then record through it */
   for(let k=0;k<600;k++){const s=await p.evaluate(()=>{const T=__T();const e=T.enemies.find(o=>o.type==='boss');return e&&e.ws==='maw'});if(s)break;await p.evaluate(a=>{const T=__T();(new Function('T','i','n','dt',a))(T,0,1,.05);T.step(.05)},AUTO)}
   await hud(true);await ui('pvC','BALDR<small>白鯨 ― STAGE 2 BOSS</small>',null);
   await run(Math.round(FPS*7.5),AUTO+fadeIO(Math.round(FPS*.4))+`document.getElementById('pvC').style.opacity=Math.min(1,i/${FPS*.4})*Math.min(1,(n-i)/${FPS*.4});`,CHASE(26,15));
   await ui('pvC',null,0)}
  if(sc==='ship'){/* NAGLFAR: only its black silhouette against the fog, then the title */
   await startMap(3,0);await hud(false);await p.evaluate(()=>{const T=__T();T.enemies.length=0;T.clearTo();T.setSP('ruins',3);T.nextWave()});
   for(let k=0;k<900;k++){const s=await p.evaluate(()=>{const T=__T();T.P.hp=T.P.max;return !!T.enemies.find(o=>o.type==='boss')});if(s)break;await p.evaluate(()=>__T().step(.05))}
   await ff(12,'T.P.hp=T.P.max;');
   await p.evaluate(()=>{const T=__T();const e=T.enemies.find(o=>o.type==='boss');const M=new THREE.MeshBasicMaterial({color:0x06080c});e.m.traverse(o=>{if(o.isMesh||o.isSprite){if(o.material&&(o.material.blending===2||o.isSprite))o.visible=false;else o.material=M}});for(const o of T.enemies)if(o!==e)o.m.visible=false;const b=document.getElementById('banner');if(b)b.style.visibility='hidden';for(const id of['mimi','bossbar','bossBar'])if(document.getElementById(id))document.getElementById(id).style.visibility='hidden'});
   await run(Math.round(FPS*4.5),fadeIO(Math.round(FPS*.6))+'T.P.hp=T.P.max;for(const o of T.enemies)if(o.type!=="boss")o.m.visible=false;',`const e=T.enemies.find(o=>o.type==='boss');for(const o of T.enemies)if(o!==e)o.m.visible=false;const c=T.cam;const tg=e?e.m.position:new T.V(0,0,80);c.position.set(tg.x-14+i*.03,4,tg.z-52+i*.05);c.lookAt(tg.x,10,tg.z);T.R.render(T.scene,c);`);
   await p.evaluate(()=>{document.querySelector('canvas').style.filter=''});
   await ui('pvT','<div class="t" style="font-size:'+Math.round(H*.075)+'px">新マップ FROST HARBOR に挑戦</div><div class="s" style="color:#ff7a2a">12.11 17:00 公開</div><div class="k" style="margin-top:1.2em;color:#fff">HARD POINT</div>',0);
   await p.evaluate(()=>{document.getElementById('pvF').style.opacity=1});
   for(let i=0;i<FPS*4;i++){await p.evaluate(o=>{document.getElementById('pvT').style.opacity=o},Math.min(1,i/(FPS*.6)));await shot()}}

  /* ---- clips for the about pages (no HUD, no captions) ---- */
  if(sc==='amap'){/* the field in a real fight, the game's own camera */
   await startMap(1,0);await p.evaluate(()=>{window.__RNG=22;window.__PIT=.2});await ff(6,AUTO);await hud(false);
   await run(Math.round(FPS*6),AUTO,null)}
  if(sc.startsWith('e:')){/* one creature kind, close up: e:<type>[:dist:height] */
   const [,ty,D,Hh]=sc.split(':');await startMap(2,0);await hud(false);
   await p.evaluate(ty=>{const T=__T();T.enemies.length=0;T.clearTo();const P=T.P.pos,V=T.V;for(const [x,z] of [[0,34],[-9,44],[10,48]])T.spawn(ty,new V(P.x+x,0,P.z+z));T.setYaw(0,.2)},ty);
   const keep=`T.P.hp=T.P.max;T.clearTo();for(const o of T.enemies)if(o.type!=='${ty}')o.m.visible=false;else{o.hp=Math.max(o.hp,o.max*.9)}`;
   await ff(+(process.env.EWAIT||2.5),keep);
   const ECAM=`{let t=null,bd=1e9;for(const o of T.enemies)if(o.type==='${ty}'){const d=o.m.position.distanceTo(T.P.pos);if(d<bd){bd=d;t=o}}if(t){const q=t.m.position,P=T.P.pos,dx=P.x-q.x,dz=P.z-q.z,L=Math.hypot(dx,dz)||1,c=T.cam,qy=Math.max(q.y||0,t.y||0);const want=new T.V(q.x+dx/L*${D||9}+dz/L*${(+D||9)*.6},qy+${Hh||3},q.z+dz/L*${D||9}-dx/L*${(+D||9)*.6});window.__cp=window.__cp||want.clone();window.__cp.lerp(want,.06);c.position.copy(window.__cp);const lk=new T.V(q.x,qy+1,q.z);window.__cl=window.__cl||lk.clone();window.__cl.lerp(lk,.12);c.lookAt(window.__cl);T.R.render(T.scene,c)}}`;
   await run(Math.round(FPS*3.4),keep,ECAM)}
  if(sc.startsWith('b:')){/* a boss in its fight: b:<stage>:<dif>:<wait s>:<dist>:<height> */
   const [,st,df,wt,D,Hh]=sc.split(':');await startMap(+st,+df);await toBoss();await hud(false);await p.evaluate(()=>{window.__RNG=20;window.__PIT=.15});
   for(let k=0;k<900;k++){const s=await p.evaluate(()=>{const T=__T();T.P.hp=T.P.max;const e=T.enemies.find(o=>o.type==='boss');return !!e&&!(e.mat>0)&&!e.intro&&!e.call});if(s)break;await p.evaluate(()=>__T().step(.05))}
   await ff(+wt,AUTO);await run(Math.round(FPS*3.4),AUTO,CHASE(+D,+Hh))}

  if(sc==='nbar'){/* NAGLFAR's creeping barrage: wait for it to start, then a wide low shot from the pier toward the ship */
   await startMap(3,1);await toBoss();await hud(false);
   for(let k=0;k<900;k++){const s=await p.evaluate(()=>{const T=__T();T.P.hp=T.P.max;const e=T.enemies.find(o=>o.type==='boss');return !!e&&!(e.mat>0)&&!e.intro&&!e.call});if(s)break;await p.evaluate(()=>__T().step(.05))}
   for(let k=0;k<1200;k++){const s=await p.evaluate(()=>{const T=__T();T.P.hp=T.P.max;const e=T.enemies.find(o=>o.type==='boss');if(e&&e.ccd>.6&&!e.wv)e.ccd=.6;return e&&e.wv>0});if(s)break;await p.evaluate(()=>__T().step(.05))}
   const BCAM=`{const e=T.enemies.find(o=>o.type==='boss');if(e){const q=e.m.position,P=T.P.pos,dx=q.x-P.x,dz=q.z-P.z,L=Math.hypot(dx,dz)||1,ux=dx/L,uz=dz/L,c=T.cam;if(${+(process.env.BNEAR||0)}){c.position.set(q.x-ux*${+(process.env.BNEAR||0)}+uz*22,${process.env.BH||12},q.z-uz*${+(process.env.BNEAR||0)}-ux*22);c.lookAt(q.x-ux*L*.5,4,q.z-uz*L*.5)}else{c.position.set(P.x-ux*${process.env.BD||14}+uz*10,${process.env.BH||7},P.z-uz*${process.env.BD||14}-ux*10);c.lookAt(P.x+ux*L*.45,6,P.z+uz*L*.45)}T.R.render(T.scene,c)}}`;
   await run(Math.round(FPS*(+(process.env.BLEN||4.2))),'T.P.hp=T.P.max;',BCAM)}
 }
 console.log('frames',fn,'errs',errs.slice(0,5));await b.close();
 if(!E.ONLY_FRAMES){execSync(`ffmpeg -y -loglevel error -framerate ${FPS} -i ${OUT}/f%05d.jpg -c:v libx264 -pix_fmt yuv420p -crf 20 -movflags +faststart ${OUT}/pv.mp4`);console.log('wrote',OUT+'/pv.mp4')}
})();
