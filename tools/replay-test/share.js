const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});
const mob=process.argv[2]==='mob';const opt=mob?{viewport:{width:844,height:390},isMobile:true,hasTouch:true,deviceScaleFactor:1}:{viewport:{width:1280,height:720}};
const ctx=await b.newContext({...opt,permissions:['clipboard-read','clipboard-write']});const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push('console: '+m.text().slice(0,200))});
await p.addInitScript(()=>{localStorage.setItem('t_rg_tut','1');localStorage.setItem('t_rg_admin','1');localStorage.setItem('t_rg_clr',JSON.stringify(['deadcity']));localStorage.setItem('rg_name','test');for(const k of['rg_impT','t_rg_impT'])localStorage.setItem(k,'1')});
await p.goto('http://localhost:8769/?forceTest');try{await p.click('#dlOk',{timeout:8000})}catch(e){}await p.waitForFunction(()=>window.T&&T.mok,null,{timeout:180000});await p.waitForTimeout(1500);
await p.evaluate(()=>TX("LBS.d=dqDay();document.querySelectorAll('.ovl:not(.hide)').forEach(e=>e.classList.add('hide'))"));
await p.evaluate(()=>TX(`goHome();MAP='deadcity';sortie(1)`));await p.waitForFunction(()=>T.st==='play',null,{timeout:60000});
await p.evaluate(()=>TX("P.max=P.hp=1e7"));await p.waitForTimeout(6000);await p.evaluate(()=>TX("P.hp=0;P.max=100000;"));await p.waitForFunction(()=>T.st==='over',null,{timeout:30000});
await p.waitForFunction(()=>TX("RPS.last&&RPS.last._size>0"),null,{timeout:30000});await p.waitForTimeout(1200);
await p.click('#rpOv');await p.waitForTimeout(2500);await p.click('#rpSh');await p.waitForFunction(()=>!document.getElementById('rpShP').classList.contains('hide'),null,{timeout:20000});
const url=await p.inputValue('#rpShI');console.log('url',url,'|',await p.textContent('#rpShT'));const tag=mob?'m':'pc';await p.screenshot({path:`rps_${tag}_panel.png`});
await p.click('#rpShCp');await p.waitForTimeout(300);console.log('clip',await p.evaluate(()=>navigator.clipboard.readText()).catch(e=>'n/a'));
await p.click('#rpShX');await p.click('#rpSh');await p.waitForTimeout(800);console.log('same url again',(await p.inputValue('#rpShI'))===url);await p.click('#rpShX');
await p.click('#rpBack');await p.waitForTimeout(1000);
// a first-time visitor opens the URL (fresh storage, no tutorial flags)
const c2=await b.newContext(opt);const q=await c2.newPage();const e2=[];q.on('pageerror',e=>e2.push(e.message));q.on('console',m=>{if(m.type()==='error')e2.push('console: '+m.text().slice(0,200))});
const id=new URL(url).searchParams.get('replay');await q.goto('http://localhost:8769/?forceTest&replay='+id);try{await q.click('#dlOk',{timeout:15000})}catch(e){console.log('no dlOk')}
await q.waitForFunction(()=>window.T&&T.st==='replay',null,{timeout:180000}).then(()=>console.log('visitor: replay opened')).catch(()=>console.log('visitor: no replay, state',));
await q.waitForTimeout(3000);await q.screenshot({path:`rps_${tag}_visitor.png`});console.log('visitor url now',q.url(),'shared',await q.evaluate(()=>TX('JSON.stringify(RPS.v&&RPS.v.shared)')));
await q.click('#rpBack');await q.waitForTimeout(2500);await q.screenshot({path:`rps_${tag}_visitor_after.png`});console.log('visitor after close',await q.evaluate(()=>T.st));
const q2=await c2.newPage();await q2.goto('http://localhost:8769/?forceTest&replay=zzzzzzzz9',{timeout:120000});try{await q2.click('#dlOk',{timeout:15000})}catch(e){}await q2.waitForFunction(()=>/見つかりません/.test(document.getElementById('toast').textContent),null,{timeout:120000}).then(()=>console.log('missing: toast shown')).catch(()=>console.log('missing: no toast'));await q2.screenshot({path:`rps_${tag}_missing.png`});
console.log('errs',JSON.stringify(errs),'visitor errs',JSON.stringify(e2));await b.close()})();
