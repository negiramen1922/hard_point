// Render an in-game song offline to raw PCM (s16le 44.1k stereo): node tools/pv-bgm.js <song> <seconds> <out.raw>  (needs a server on :8791)
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
p.on('pageerror',e=>console.log('ERR',e.message));
await p.route(/\/index\.html$/,async rt=>{const res=await rt.fetch();let t=await res.text();t=t.replace('const MUS={on:false','window.__MTL=MTL;window.__MS=MSONGS;const MUS={on:false');rt.fulfill({response:res,body:t})});
await p.goto('http://localhost:8791/index.html');await p.waitForTimeout(1500);
const b64=await p.evaluate(async([song,len])=>{const sr=44100,c=new OfflineAudioContext(2,Math.ceil(sr*len),sr);
 const comp=c.createDynamicsCompressor();comp.threshold.value=-16;comp.knee.value=8;comp.ratio.value=5;comp.attack.value=.002;comp.release.value=.2;
 const master=c.createGain();master.gain.value=.9;master.connect(comp);comp.connect(c.destination);
 const musG=c.createGain();musG.gain.value=.3*2.2;musG.connect(master);
 const conv=c.createConvolver();const n=Math.floor(sr*1.5),ir=c.createBuffer(2,n,sr);for(let k=0;k<2;k++){const d=ir.getChannelData(k);for(let i=0;i<n;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/n,2.4)}conv.buffer=ir;
 const rev=c.createGain();rev.connect(conv);const rw=c.createGain();rw.gain.value=.3;conv.connect(rw);rw.connect(master);
 const MTL=window.__MTL,MSONGS=window.__MS;const E=MTL.make(c,musG,rev);const S=MSONGS[song];E.vol.gain.value=S.vol||1;
 // fade out over the last 3.5s
 E.vol.gain.setValueAtTime(S.vol||1,len-3.5);E.vol.gain.linearRampToValueAtTime(0,len-.2);
 const sp=60/S.bpm/4;let t=.05,st=0;while(t<len){MTL.step(E,S,st,t,sp);t+=sp;st++}
 const buf=await c.startRendering();const L=buf.getChannelData(0),R=buf.getChannelData(1);let pk=0;for(let i=0;i<L.length;i++)pk=Math.max(pk,Math.abs(L[i]),Math.abs(R[i]));
 const g=pk>0?.89/pk:1;const out=new Int16Array(L.length*2);for(let i=0;i<L.length;i++){out[2*i]=Math.max(-1,Math.min(1,L[i]*g))*32767;out[2*i+1]=Math.max(-1,Math.min(1,R[i]*g))*32767}
 const u=new Uint8Array(out.buffer);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)},[process.argv[2],+process.argv[3]]);
fs.writeFileSync(process.argv[4],Buffer.from(b64,'base64'));await b.close()})();
