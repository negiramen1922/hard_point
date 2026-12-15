// Shots of the player's machine in the test build (from 4 angles by default), to line a new model up with its drive / weapons.
// Usage (server running at the repo root: python3 -m http.server 8791 &):
//   node tools/design/ingame-shot.js '<cfg json>' <out prefix>      e.g. '{"B":"std","G":"bip","A":"missile","L":"twin","R":"twin"}' /tmp/x/vang
//   -> <prefix>_0.jpg .. (front, right side, back, 3/4 by default)
//   cfg keys as in index.html cfg: B body, G drive, A ability, L/R light weapons, W heavy weapons. Locked parts are unlocked here.
// env: DIST camera distance (24), ANG json list of angles in radians round the machine ([0,1.57,3.14,0.79]), EL camera height (0.35),
//      TY look-at height offset from the body (-0.6), WT extra wait ms, PRE js run before the shots (__T() gives legsRoot, upper, mech, MD, cfg...;
//      e.g. bend the legs: PRE='__T().legsRoot.children.filter(c=>c.userData.knee).forEach((l,i)=>{l.rotation.x=i?.5:-.7;l.userData.knee.rotation.x=i?.2:1})')
//      PORT (8791). Pass "prod" as the 3rd argument to see the release build instead.
const {chromium}=require('playwright'),fs=require('fs');
const cfgJ=process.argv[2]||'{"B":"std"}',out=process.argv[3]||'shot',prod=process.argv[4]==='prod',E=process.env;
(async()=>{const b=await chromium.launch(),c=await b.newContext({viewport:{width:1280,height:720}}),p=await c.newPage(),errs=[];
 await p.addInitScript(()=>{for(const k of['rg_name','t_rg_name'])localStorage.setItem(k,'TEST');for(const k of['rg_tut','t_rg_tut'])localStorage.setItem(k,'1')});
 await p.route(/\/index\.html$/,async rt=>{const res=await rt.fetch();let t=await res.text();if(!prod)t=t.replace("if(!/\\/test\\//.test(location.pathname))return;","");
  t=t.replace("const cfg={","window.__T=()=>({SET,poseDeploy,skatePose,legsRoot,P,UNL,cfg,arms,sortie,modelsP,upper,mech,MD,R,scene});const cfg={");rt.fulfill({response:res,body:t})});
 p.on('pageerror',e=>errs.push(e.message));
 await p.goto(`http://localhost:${E.PORT||8791}/index.html`);await p.waitForTimeout(4000);
 const shots=await p.evaluate(async([cj,DIST,TY,EL,WT,PRE,ANG])=>{{const b=document.getElementById('dlOk');if(b&&b.offsetParent)b.click()}/* the download notice */const T=__T();Object.assign(T.cfg,JSON.parse(cj));for(const k of['B','G'])if(T.cfg[k])T.UNL.push(k+':'+T.cfg[k]);for(const w of T.cfg.W||[])if(w)T.UNL.push('W:'+w);
   await T.modelsP;T.SET.drop=false;/* the drop pod would box the machine in */T.sortie(1);const W8=ms=>new Promise(r=>setTimeout(r,ms));
   for(let k=0;k<20;k++){[...document.querySelectorAll("button")].filter(x=>/^(決定|受け取る|閉じる|OK)$/.test(x.textContent.trim())&&x.offsetParent).forEach(x=>x.click());await W8(400)}
   await W8(WT);const {R,scene,mech,upper}=__T();if(PRE)eval(PRE);mech.updateMatrixWorld(true);const yaw=mech.rotation.y,res=[];
   for(const a of (ANG?JSON.parse(ANG):[0,Math.PI/2,Math.PI,Math.PI/4])){const cam=new THREE.PerspectiveCamera(30,1280/720,.1,200);
     const d=new THREE.Vector3(Math.sin(yaw+a),EL,Math.cos(yaw+a)).normalize(),tg=upper.getWorldPosition(new THREE.Vector3());tg.y+=TY;
     cam.position.copy(tg).addScaledVector(d,DIST);cam.lookAt(tg);R.render(scene,cam);res.push(R.domElement.toDataURL('image/jpeg',.9))}
   return res},[cfgJ,+(E.DIST||24),+(E.TY??-0.6),+(E.EL??.35),+(E.WT||0),E.PRE||'',E.ANG||'']);
 shots.forEach((s,i)=>fs.writeFileSync(`${out}_${i}.jpg`,Buffer.from(s.split(',')[1],'base64')));
 console.log(shots.length,'shots',errs.length?errs.slice(0,5):'no errors');await b.close()})();
