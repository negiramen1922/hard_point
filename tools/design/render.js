// 図形デザインを白背景で撮影する。リポジトリ直下で python3 -m http.server 8791 を起動してから:
//   node tools/design/render.js V 1024 1024   → tools/design/out/V_front|side|back|q.png と V_sheet.png
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const ids=(process.argv[2]||'V').split('');const W=+process.argv[3]||800,H=+process.argv[4]||800;const out=path.join(__dirname,'out');fs.mkdirSync(out,{recursive:true});
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:400,height:300}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:'+(process.env.PORT||8791)+'/tools/design/shapes.html');await p.waitForTimeout(500);if(process.env.ZM)await p.evaluate(z=>{window.ZM=z},+process.env.ZM);/* ZM=1.12: leave more room round the model */
for(const id of ids){const d=await p.evaluate(([id,W,H])=>window.shots(id,W,H),[id,W,H]);const nm=['front','side','back','q'];
 d.forEach((x,i)=>fs.writeFileSync(path.join(out,`${id}_${nm[i]}.png`),Buffer.from(x.split(',')[1],'base64')));
 const sheet=await p.evaluate(async(d)=>{const im=await Promise.all(d.map(s=>new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.src=s})));const w=im[0].width,h=im[0].height,c=document.createElement('canvas');c.width=w*2;c.height=h*2;const g=c.getContext('2d');im.forEach((x,k)=>g.drawImage(x,(k%2)*w,(k>>1)*h));return c.toDataURL('image/png')},d);
 fs.writeFileSync(path.join(out,`${id}_sheet.png`),Buffer.from(sheet.split(',')[1],'base64'));console.log('done',id)}
await b.close()})();
