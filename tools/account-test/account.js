// Login and account saves (Firebase email login + the notify server's /save). Run in the folder made by tools/replay-test/mk-site.sh,
// with the game pointed at a local notify server (see README.md). Usage: node account.js pc|mob <email> <password>
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});
const mob=process.argv[2]==='mob',EM=process.argv[3],PW=process.argv[4];const opt=mob?{viewport:{width:844,height:390},isMobile:true,hasTouch:true,deviceScaleFactor:1}:{viewport:{width:1280,height:720}};const tag=mob?'m':'pc';
const errs=[];const page=async(ctx,init)=>{const p=await ctx.newPage();p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error'&&!/Failed to load resource/.test(m.text()))errs.push('console: '+m.text().slice(0,200))});if(init)await p.addInitScript(init);return p};
const vis=(p,id)=>p.evaluate(i=>{const e=document.getElementById(i);return !!e&&e.offsetParent!==null},id);
// 1) a first-time visitor: the welcome comes first; guest goes on to the usual start
let c=await b.newContext(opt),p=await page(c);await p.goto('http://localhost:8769/?forceTest');await p.waitForSelector('#acWel:not(.hide)',{timeout:60000});await p.waitForTimeout(800);
await p.screenshot({path:`ac_${tag}_welcome.png`});console.log('download dialog hidden while welcome:',!(await vis(p,'dlOk')));
await p.click('#acGuest');await p.waitForTimeout(800);console.log('guest -> download dialog:',await vis(p,'dlOk'),'| welcome closed:',!(await vis(p,'acWel')));
await p.reload();await p.waitForTimeout(3000);console.log('reload: welcome again?',await vis(p,'acWel'));await c.close();
// 2) a new player registers with email on the welcome: nothing on the account yet, so this device's save goes up
c=await b.newContext(opt);p=await page(c);await p.goto('http://localhost:8769/?forceTest');await p.waitForSelector('#acWel:not(.hide)',{timeout:60000});
await p.click('#acM');await p.fill('#acEm',EM);await p.fill('#acPw',PW);await p.screenshot({path:`ac_${tag}_mail.png`});await p.click('#acReg');
await p.waitForFunction(()=>document.getElementById('acW').classList.contains('hide'),null,{timeout:30000});console.log('registered; download dialog:',await vis(p,'dlOk'));
await p.click('#dlOk').catch(()=>{});await p.waitForFunction(()=>window.T&&T.mok,null,{timeout:180000});
await p.evaluate(()=>{localStorage.setItem('rg_name','DEV-A');localStorage.setItem('rg_scrap','1234')});await p.evaluate(()=>TX('acSync(false)'));await p.waitForTimeout(3000);
console.log('A synced at',await p.evaluate(()=>localStorage.getItem('rg_acT')));await p.close();
// 3) another device that already has its own progress logs in from the settings: both moved on, so it asks
const c2=await b.newContext(opt),q=await page(c2,()=>{if(localStorage.getItem('seeded'))return;localStorage.setItem('seeded','1');for(const [k,v] of [['rg_tut','1'],['rg_name','DEV-B'],['rg_scrap','77'],['rg_clr','["deadcity"]'],['rg_impT','1'],['rg_acW','1']])localStorage.setItem('t_'+k,v)});
await q.goto('http://localhost:8769/?forceTest');try{await q.click('#dlOk',{timeout:30000})}catch(e){}await q.waitForFunction(()=>window.T&&T.mok,null,{timeout:180000});await q.waitForTimeout(1500);
await q.evaluate(()=>TX("document.querySelectorAll('.ovl:not(.hide),#stW').forEach(e=>e.classList.add('hide'));openSet()"));await q.waitForTimeout(800);
await q.evaluate(()=>document.getElementById('acSI').scrollIntoView());await q.screenshot({path:`ac_${tag}_settings_out.png`});await q.click('#acSI');await q.waitForTimeout(500);await q.screenshot({path:`ac_${tag}_login.png`});
await q.click('#acM2');await q.fill('#acEm',EM);await q.fill('#acPw','wrong-pass');await q.click('#acLog');await q.waitForFunction(()=>document.getElementById('acErr').textContent,null,{timeout:20000});console.log('wrong password:',await q.textContent('#acErr'));
await q.fill('#acPw',PW);await q.click('#acLog');await q.waitForSelector('#acAsk:not(.hide)',{timeout:30000});await q.waitForTimeout(300);await q.screenshot({path:`ac_${tag}_ask.png`});
console.log('ask:',(await q.textContent('#acAskB')).replace(/\s+/g,' '));
await Promise.all([q.waitForNavigation({timeout:30000}),q.click('#acUseA')]);try{await q.click('#dlOk',{timeout:30000})}catch(e){}await q.waitForFunction(()=>window.T&&T.mok,null,{timeout:180000});await q.waitForTimeout(4000);
console.log('B after taking the account:',await q.evaluate(()=>[localStorage.getItem('rg_name'),localStorage.getItem('rg_scrap'),localStorage.getItem('rg_clr')]));
await q.evaluate(()=>TX("document.querySelectorAll('.ovl:not(.hide),#stW').forEach(e=>e.classList.add('hide'));openSet()"));await q.waitForTimeout(800);await q.evaluate(()=>document.getElementById('acSet').scrollIntoView());await q.screenshot({path:`ac_${tag}_settings_in.png`});
// 4) B plays on and saves; A (unchanged since its sync) picks it up on the next launch without asking
await q.evaluate(()=>localStorage.setItem('rg_scrap','5000'));await q.click('#acNow');await q.waitForTimeout(3000);
await q.close();p=await page(c);await p.goto('http://localhost:8769/?forceTest');try{await p.click('#dlOk',{timeout:30000})}catch(e){}await p.waitForTimeout(12000);console.log('A after reload:',await p.evaluate(()=>[localStorage.getItem('rg_name'),localStorage.getItem('rg_scrap')]));
// 5) logout keeps the device's data
const q2=await page(c2);await q2.goto('http://localhost:8769/?forceTest');try{await q2.click('#dlOk',{timeout:30000})}catch(e){}await q2.waitForFunction(()=>window.T&&T.mok,null,{timeout:180000});await q2.waitForTimeout(5000);
await q2.evaluate(()=>TX("document.querySelectorAll('.ovl:not(.hide),#stW').forEach(e=>e.classList.add('hide'));openSet()"));await q2.waitForTimeout(500);await q2.click('#acOut');await q2.click('#acOutY');await q2.waitForTimeout(800);console.log('B logged out, data kept:',await q2.evaluate(()=>[localStorage.getItem('rg_scrap'),localStorage.getItem('rg_acU')]));
console.log('errs',JSON.stringify(errs));await b.close()})();
