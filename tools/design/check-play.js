// Play check of the test build on PC (1280x720) and a phone held sideways (iPhone 13 landscape): sortie with a loadout, play for a few seconds,
// report page errors / console errors and the game state, and save a screenshot of each.
// Usage (server running at the repo root: python3 -m http.server 8791 &):
//   node tools/design/check-play.js '<cfg json>' <out folder>     e.g. '{"B":"std","G":"bip","A":"missile"}' /tmp/x
//   Passing = both lines say st "play" and "no errors". env PORT (8791).
const {chromium,devices}=require('playwright');
const cfgJ=process.argv[2]||'{"B":"std"}',out=process.argv[3]||'.';
(async()=>{const b=await chromium.launch();
 for(const [n,o] of [['pc',{viewport:{width:1280,height:720}}],['phone',{...devices['iPhone 13 landscape']}]]){
  const c=await b.newContext(o),p=await c.newPage(),errs=[];
  await p.addInitScript(()=>{for(const k of['rg_name','t_rg_name'])localStorage.setItem(k,'TEST');for(const k of['rg_tut','t_rg_tut'])localStorage.setItem(k,'1')});
  await p.route(/\/index\.html$/,async rt=>{const res=await rt.fetch();let t=await res.text();t=t.replace("if(!/\\/test\\//.test(location.pathname))return;","");
   t=t.replace("const cfg={","window.__T=()=>({UNL,cfg,sortie,modelsP,SET,state:()=>state});const cfg={");rt.fulfill({response:res,body:t})});
  p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
  await p.goto(`http://localhost:${process.env.PORT||8791}/index.html`);await p.waitForTimeout(5000);
  const r=await p.evaluate(async cj=>{{const b=document.getElementById('dlOk');if(b&&b.offsetParent)b.click()}/* the download notice */const T=__T();Object.assign(T.cfg,JSON.parse(cj));for(const k of['B','G'])if(T.cfg[k])T.UNL.push(k+':'+T.cfg[k]);for(const w of T.cfg.W||[])if(w)T.UNL.push("W:"+w);
    await T.modelsP;T.SET.drop=false;T.sortie(1);const W8=ms=>new Promise(r=>setTimeout(r,ms));
    for(let k=0;k<12;k++){[...document.querySelectorAll("button")].filter(x=>/^(決定|受け取る|閉じる|OK)$/.test(x.textContent.trim())&&x.offsetParent).forEach(x=>x.click());await W8(400)}
    for(let k=0;k<30&&T.state()!=="play";k++)await W8(500);await W8(3000);return {st:T.state(),test:!!window.HP_TEST}},cfgJ);
  await p.screenshot({path:`${out}/check_${n}.png`});
  console.log(n,JSON.stringify(r),errs.length?errs.slice(0,5):'no errors');await c.close()}
 await b.close()})();
