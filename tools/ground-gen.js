// HARD POINT ground texture generators (not loaded by the game).
// The game loads the baked images in tex/ (ground_*.jpg = detail tile, macro_*.jpg = colour map over the whole 600 m field, grey 128 = no change).
// To change a ground: paste these functions into index.html temporarily (they use dcCanvas, mkRng, THREE and DC.gt from the game),
// call e.g. GROUND.sand().image.toDataURL('image/png') / dcGround().image.toDataURL('image/png') in the browser, and save the result as
// tex/ground_sand.jpg (JPEG quality 84). Repeats used in the game: city 15, sand 16, basalt 12, snow 12, macro 1.

const DC={gt:{}};
function dcGround(){if(DC.gtex)return DC.gtex;const N=1024,[cv,x]=dcCanvas(N,N),rn=mkRng(11),RW=180,SW=34;
  x.fillStyle='#4a3e34';x.fillRect(0,0,N,N);
  for(let k=0;k<9000;k++){const v=rn();x.fillStyle=v<.5?'rgba(20,14,10,.18)':'rgba(120,100,80,.12)';x.fillRect(rn()*N,rn()*N,1+rn()*3,1+rn()*3)}
  // the block: a cracked concrete lot with oil stains and rubble
  for(let k=0;k<26;k++){const cx=RW+rn()*(N-RW),cz=RW+rn()*(N-RW),R=20+rn()*80,g=x.createRadialGradient(cx,cz,2,cx,cz,R);g.addColorStop(0,rn()<.5?'rgba(15,10,8,.45)':'rgba(90,60,40,.3)');g.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=g;x.fillRect(cx-R,cz-R,R*2,R*2)}
  // roads along two edges (they tile into a street grid), sidewalks, lane marks, manholes
  x.fillStyle='#2c2622';x.fillRect(0,0,N,RW);x.fillRect(0,0,RW,N);
  for(let k=0;k<4000;k++){x.fillStyle='rgba(60,52,46,.25)';x.fillRect(rn()*N,rn()*RW,2,2);x.fillRect(rn()*RW,rn()*N,2,2)}
  x.fillStyle='#6a5e52';x.fillRect(RW,RW,N-RW,SW);x.fillRect(RW,RW,SW,N-RW);x.fillStyle='rgba(30,24,20,.6)';for(let k=RW;k<N;k+=40){x.fillRect(k,RW,2,SW);x.fillRect(RW,k,SW,2)}
  x.fillStyle='rgba(210,170,60,.55)';for(let k=0;k<N;k+=80){if(rn()<.8){x.fillRect(k,RW/2-4,48,6);x.fillRect(RW/2-4,k,6,48)}}
  x.fillStyle='rgba(220,215,200,.35)';for(let k=0;k<7;k++){x.fillRect(RW+6+k*24,4,12,RW-8);}
  for(const [mx,mz] of[[RW*.3,N*.6],[N*.55,RW*.7]]){x.fillStyle='#1c1814';x.beginPath();x.arc(mx,mz,16,0,7);x.fill();x.strokeStyle='rgba(120,110,100,.5)';x.lineWidth=2;x.stroke()}
  // cracks
  x.strokeStyle='rgba(10,6,4,.7)';for(let k=0;k<40;k++){let px=rn()*N,pz=rn()*N,a=rn()*7;x.lineWidth=1+rn()*1.6;x.beginPath();x.moveTo(px,pz);for(let j=0;j<10+rn()*14;j++){a+=(rn()-.5)*1.1;px+=Math.cos(a)*9;pz+=Math.sin(a)*9;x.lineTo(px,pz)}x.stroke()}
  for(let k=0;k<160;k++){x.fillStyle=rn()<.5?'#2a221c':'#6e6052';const sz=2+rn()*7;x.save();x.translate(RW+rn()*(N-RW),RW+rn()*(N-RW));x.rotate(rn()*3);x.fillRect(-sz/2,-sz/2,sz,sz*.7);x.restore()}
  const t=new THREE.CanvasTexture(cv);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(15,15);t.anisotropy=4;return DC.gtex=t}

// ---- ground textures: a seamless detail tile (repeats every 600/rep m) + one large colour map over the whole 600 m field (no repeat),
// so the tile's pattern does not read as a grid. Both are drawn per pixel from tileable value noise.
// P must be a power of two (the lattice wraps with a bit mask)
function tNoise(P,rn){const g=new Float32Array(P*P),M=P-1;for(let i=0;i<P*P;i++)g[i]=rn();
  return(u,v)=>{const x=u*P,y=v*P,xi=x|0,yi=y|0,fx=x-xi,fy=y-yi,sx=fx*fx*(3-2*fx),sy=fy*fy*(3-2*fy),x0=xi&M,y0=yi&M,x1=(x0+1)&M,y1=(y0+1)&M;
    const a=g[y0*P+x0],b=g[y0*P+x1],c=g[y1*P+x0],d=g[y1*P+x1];return a+(b-a)*sx+(c-a)*sy+(a-b-c+d)*sx*sy}}
function tFbm(P,oct,rn){const L=[];for(let k=0;k<oct;k++)L.push(tNoise(P<<k,rn));return(u,v)=>{let s=0,w=.5,t=0;for(const f of L){s+=f(u,v)*w;t+=w;w*=.5}return s/t}}
// paint(u,v)->[r,g,b] per pixel, then deco(ctx,N,rn,wrap) for small marks; wrap(fn) draws fn at the 9 tile offsets so marks cross the edges seamlessly
function texPix(key,N,rep,paint,deco){if(DC.gt[key])return DC.gt[key];const [cv,x]=dcCanvas(N,N),rn=mkRng(N+key.length*13),id=x.createImageData(N,N),d=id.data,pf=paint(rn);
  let h=12345;for(let j=0;j<N;j++)for(let i=0;i<N;i++){h=Math.imul(h^h>>>13,0x5bd1e995)+i|0;HN=(h>>>8)/16777216;const c=pf(i/N,j/N),o=(j*N+i)*4;d[o]=c[0];d[o+1]=c[1];d[o+2]=c[2];d[o+3]=255}
  x.putImageData(id,0,0);if(deco)deco(x,N,rn,fn=>{for(const ox of[-N,0,N])for(const oy of[-N,0,N]){x.save();x.translate(ox,oy);fn();x.restore()}});
  const t=new THREE.CanvasTexture(cv);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rep,rep);t.anisotropy=4;return DC.gt[key]=t}
const cl8=v=>v<0?0:v>255?255:v;let HN=0;// HN: per-pixel hash noise 0..1 for grain
// pebbles: a dark stone with a light top edge and a soft shadow
function pebbles(x,N,rn,wrap,n,c0,c1,s0,s1){for(let k=0;k<n;k++){const px=rn()*N,py=rn()*N,r=s0+rn()*rn()*s1,a=rn()*3,e=.6+rn()*.5,dk=rn();
  wrap(()=>{x.fillStyle='rgba(0,0,0,.18)';x.beginPath();x.ellipse(px+r*.35,py+r*.4,r*1.1,r*e*1.1,a,0,7);x.fill();x.fillStyle=dk<.5?c0:c1;x.beginPath();x.ellipse(px,py,r,r*e,a,0,7);x.fill();
    x.fillStyle='rgba(255,240,215,.28)';x.beginPath();x.ellipse(px-r*.25,py-r*.3,r*.5,r*e*.4,a,0,7);x.fill()})}}
const GROUND={
  // wind ripples (about 0.6 m apart) that wander and fade, fine grain, scattered pebbles
  sand:()=>texPix('sand2',1024,16,rn=>{const w=tFbm(8,3,rn),m=tFbm(4,2,rn),gr=tNoise(64,rn),P=60;return(u,v)=>{
      const k=m(u,v),ph=(v+(w(u,v)-.5)*.09)*P*6.2832,rp=Math.sin(ph)+.38*Math.sin(2*ph+.6),amp=Math.max(0,k-.32)*1.9,g=(gr(u,v)-.5)*26+(HN-.5)*16,
        s=rp*13*amp+g+(k-.5)*18;return[cl8(203+s),cl8(160+s*.9),cl8(106+s*.75)]}},
    (x,N,rn,wrap)=>pebbles(x,N,rn,wrap,420,'#8a5c3a','#6e4a32',1.2,3.4)),
  basalt:()=>texPix('basalt2',1024,12,rn=>{const m=tFbm(8,3,rn),c=tNoise(32,rn);return(u,v)=>{const k=m(u,v),s=(k-.5)*44+(c(u,v)-.5)*20+(HN-.5)*24;
      return[cl8(48+s),cl8(40+s*.9),cl8(36+s*.85)]}},
    (x,N,rn,wrap)=>{pebbles(x,N,rn,wrap,260,'#1c1614','#3a302a',1.5,4);
      for(let k=0;k<26;k++){const pts=[];let px=rn()*N,pz=rn()*N,a=rn()*7;pts.push([px,pz]);for(let j=0;j<8+rn()*10;j++){a+=(rn()-.5)*1.2;px+=Math.cos(a)*14;pz+=Math.sin(a)*14;pts.push([px,pz])}
        const lw=2+rn()*3,col='rgba(255,'+(70+rn()*60|0)+',20,.85)';wrap(()=>{x.beginPath();pts.forEach(([a,b],i)=>i?x.lineTo(a,b):x.moveTo(a,b));x.lineCap=x.lineJoin='round';x.lineWidth=lw*4;x.strokeStyle='rgba(255,80,16,.16)';x.stroke();x.lineWidth=lw*2;x.strokeStyle='rgba(255,90,16,.3)';x.stroke();x.lineWidth=lw;x.strokeStyle=col;x.stroke()})}}),
  // packed snow over the quay slabs: faint slab joints, wind-packed streaks, glints, a few icy patches
  snow:()=>texPix('snow2',1024,12,rn=>{const m=tFbm(8,3,rn),st=tFbm(8,2,rn);return(u,v)=>{const k=m(u,v),j=Math.min(Math.abs(((u*8)%1)-.5),Math.abs(((v*8)%1)-.5)),jn=j>.485?(k-.35)*-60:0,
      s=(k-.5)*26+(st(u*.5,v*4)-.5)*14+(HN-.5)*10+Math.min(0,jn);return[cl8(222+s),cl8(229+s),cl8(236+s*.9)]}},
    (x,N,rn,wrap)=>{for(let k=0;k<6;k++){const cx=rn()*N,cz=rn()*N,R=30+rn()*60,a=rn()*3;wrap(()=>{const g=x.createRadialGradient(cx,cz,2,cx,cz,R);g.addColorStop(0,'rgba(160,205,228,.45)');g.addColorStop(1,'rgba(160,205,228,0)');x.fillStyle=g;x.beginPath();x.ellipse(cx,cz,R,R*.6,a,0,7);x.fill()})}
      for(let k=0;k<1400;k++){const px=rn()*N,py=rn()*N;x.fillStyle='rgba(255,255,255,.8)';x.fillRect(px,py,1+rn()*1.5,1+rn()*1.5)}
      pebbles(x,N,rn,wrap,60,'#6e747a','#8a9096',1,2.4)}),
  // large colour maps over the whole field (grey 128 = no change): sand flats vs reddish crust vs pale drift; ash vs scorched basalt; drifts vs grey slush; city grime
  macro:key=>texPix('mac_'+key,256,1,rn=>{const a=tFbm(4,5,rn),b=tFbm(8,4,rn),c=tFbm(4,2,rn);return(u,v)=>{const p=a(u,v),q=b(u,v),r=c(u,v);
      if(key==='sand'){const red=Math.max(0,q-.52)*3.2,pale=Math.max(0,.46-p)*2.6,dk=Math.max(0,p-.6)*1.6;return[cl8(128+pale*40-red*14-dk*26+(r-.5)*20),cl8(128+pale*36-red*30-dk*28+(r-.5)*16),cl8(128+pale*30-red*40-dk*28+(r-.5)*12)]}
      if(key==='basalt'){const ash=Math.max(0,.45-p)*2.4,s=(q-.5)*40;return[cl8(128+ash*60+s),cl8(128+ash*56+s),cl8(128+ash*52+s)]}
      if(key==='snow'){const sl=Math.max(0,q-.55)*2.6,s=(p-.5)*24;return[cl8(128+s-sl*30),cl8(128+s-sl*26),cl8(128+s-sl*18)]}
      const s=(p-.5)*50+(q-.5)*20;return[cl8(128+s+(r-.5)*14),cl8(128+s),cl8(128+s-(r-.5)*10)]}}),
};
