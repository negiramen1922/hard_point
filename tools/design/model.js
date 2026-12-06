// node tools/design/model.js <id> [W] [H] -> tools/design/out/model_<id>.png (needs: python3 -m http.server 8791 from the repo root)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const id=process.argv[2],W=+process.argv[3]||700,H=+process.argv[4]||700;const b=await chromium.launch();const p=await b.newPage();
 await p.goto('http://localhost:8791/tools/design/model.html');const d=await p.evaluate(([id,W,H])=>window.mshot(id,W,H),[id,W,H]);
 const out=path.join(__dirname,'out');fs.mkdirSync(out,{recursive:true});fs.writeFileSync(path.join(out,'model_'+id+'.png'),Buffer.from(d.split(',')[1],'base64'));console.log('done',id);await b.close()})();
