import sys
H=r"""
window.__ready=()=>modelsP;
window.__names=()=>({B:Object.fromEntries(Object.keys(BODY).map(k=>[k,BODY[k].n])),G:Object.fromEntries(Object.keys(LEGS).map(k=>[k,LEGS[k].n]))});
window.__R=null;
window.__spin=(B,G,legsOnly,N,a0,a1,w,h)=>{
 cfg.B=B;cfg.A=BODY[B].ab;cfg.G=G;cfg.W=(BODY[B].slots||['重','軽']).map(s=>s==='重'?'gat':'mini');
 try{state='menu';}catch(e){}
 buildMech();scene.remove(mech);try{if(bubble&&bubble.parent)bubble.parent.remove(bubble)}catch(e){}
 const m=mech;if(legsOnly){upper.visible=false}
 if(!window.__R){window.__R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});window.__R.outputEncoding=R.outputEncoding;window.__R.toneMapping=R.toneMapping;window.__R.toneMappingExposure=R.toneMappingExposure}
 const RR=window.__R;RR.setSize(w,h);
 const sc=new THREE.Scene();sc.background=new THREE.Color(0xffffff);
 sc.add(new THREE.HemisphereLight(0xfff2e6,0x4a4038,.75));const l=new THREE.DirectionalLight(0xffffff,.85);l.position.set(4,7,5);sc.add(l);const l2=new THREE.DirectionalLight(0xff8a50,.35);l2.position.set(-5,3,-4);sc.add(l2);
 const piv=new THREE.Group();sc.add(piv);piv.add(m);m.position.set(0,0,0);m.rotation.set(0,0,0);m.updateMatrixWorld(true);
 const bb=new THREE.Box3();m.traverse(o=>{if(o.isMesh){let v=true,q=o;while(q){if(!q.visible)v=false;q=q.parent}if(v&&o.geometry){o.geometry.computeBoundingBox();bb.union(o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld))}}});
 const c=bb.getCenter(new THREE.Vector3()),S=bb.getSize(new THREE.Vector3());m.position.x=-c.x;m.position.z=-c.z;
 const gnd=new THREE.Mesh(new THREE.CircleGeometry(Math.max(S.x,S.z)*1.1+1,48),new THREE.MeshStandardMaterial({color:0x3a312b,roughness:1}));gnd.rotation.x=-Math.PI/2;gnd.position.y=bb.min.y-.01;
 const rad=Math.max(S.y*.62,Math.hypot(S.x,S.z)*.5)+.2;const cam=new THREE.PerspectiveCamera(window.__FOV||32,w/h,.1,300);const dist=rad/Math.sin(16*Math.PI/180)*1.05;
 const ty=c.y;cam.position.set(0,ty+dist*.05,dist);cam.lookAt(0,ty,0);
 const out=[];for(let i=0;i<N;i++){const t=i/(N-1);piv.rotation.y=a0+(a1-a0)*t;RR.render(sc,cam);out.push(RR.domElement.toDataURL('image/jpeg',.9))}
 sc.remove(piv);return out};
"""
for v in sys.argv[1:]:
    p=v+'/index.html';s=open(p,encoding='utf-8').read();t="setTimeout(ldClose,Math.max(0,1600-(performance.now()-t0))))}"
    assert t in s;s=s.replace(t,t+H,1);open(p,'w',encoding='utf-8').write(s)
