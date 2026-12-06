// node tools/design/model.js <id> [W] [H] -> tools/design/out/model_<id>.png (needs: python3 -m http.server 8791 from the repo root)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const ids=process.argv[2].split(','),W=+process.argv[3]||700,H=+process.argv[4]||700,useO=process.argv[5]!=='noo',rc=+(process.argv[6]||0);const b=await chromium.launch();const p=await b.newPage();
 const out=path.join(__dirname,'out');fs.mkdirSync(out,{recursive:true});
 for(const id of ids){await p.goto('http://localhost:8791/tools/design/model.html');try{const d=await p.evaluate(([id,W,H,o,rc])=>window.mshot(id,W,H,o,rc),[id,W,H,useO,rc]);fs.writeFileSync(path.join(out,'model_'+id+(rc?'_c'+rc:'')+'.png'),Buffer.from(d.split(',')[1],'base64'));console.log('done',id)}catch(e){console.log('FAIL',id,e.message.split('\n')[0])}}await b.close()})();
