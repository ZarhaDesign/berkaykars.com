// Hidden-line vector drawing of the viewer's current model. Runs inside the viewer page.
window.HL=function(dir,upHint,opt,root){
  opt=opt||{};const T=THREE,G=root||(typeof APP._G==="function"?APP._G():APP._G);G.updateMatrixWorld(true);
  const d=new T.Vector3(dir[0],dir[1],dir[2]).normalize();           // from the eye toward the model
  const up0=new T.Vector3(upHint[0],upHint[1],upHint[2]);
  const R=new T.Vector3().crossVectors(d,up0).normalize();           // screen right
  const U=new T.Vector3().crossVectors(R,d).normalize();             // screen up
  const tris=[],edges=[];const v=new T.Vector3();
  function vis(o){for(let p=o;p;p=p.parent)if(!p.visible)return false;return true}
  G.traverse(o=>{
    if(!o.isMesh||!vis(o)||!o.geometry||!o.geometry.attributes.position)return;
    const ms=Array.isArray(o.material)?o.material:[o.material];
    if(ms.every(m=>!m||(m.transparent&&m.opacity<0.6)||m.visible===false))return;
    let ctx=0;for(let p=o;p&&p!==G;p=p.parent){if(p.userData&&(p.userData.noPart||p.userData.tag))ctx=1}
    const g=o.geometry,pos=g.attributes.position,idx=g.index;const n=idx?idx.count:pos.count;if(n>opt.maxTri*3)return;
    const P=[];for(let i=0;i<pos.count;i++){v.fromBufferAttribute(pos,i).applyMatrix4(o.matrixWorld);P.push([v.dot(R),v.dot(U),v.dot(d),v.x,v.y,v.z])}
    const key=p=>Math.round(p[3]*20)+','+Math.round(p[4]*20)+','+Math.round(p[5]*20);
    const ids=new Map(),vid=[];for(let i=0;i<P.length;i++){const k=key(P[i]);if(!ids.has(k))ids.set(k,ids.size);vid.push(ids.get(k))}
    const em=new Map();
    for(let t=0;t<n;t+=3){
      const a=idx?idx.getX(t):t,b=idx?idx.getX(t+1):t+1,c=idx?idx.getX(t+2):t+2;const A=P[a],B=P[b],C=P[c];
      // face normal in screen space (x,y,depth)
      const ux=B[0]-A[0],uy=B[1]-A[1],uz=B[2]-A[2],wx=C[0]-A[0],wy=C[1]-A[1],wz=C[2]-A[2];
      let nx=uy*wz-uz*wy,ny=uz*wx-ux*wz,nz=ux*wy-uy*wx;const L=Math.hypot(nx,ny,nz);if(L<1e-9)continue;nx/=L;ny/=L;nz/=L;
      tris.push([A[0],A[1],A[2],B[0],B[1],B[2],C[0],C[1],C[2]]);
      [[a,b],[b,c],[c,a]].forEach(e=>{const i=vid[e[0]],j=vid[e[1]];if(i===j)return;const k=i<j?i+'_'+j:j+'_'+i;let r=em.get(k);if(!r){r={p:P[e[0]],q:P[e[1]],n:[]};em.set(k,r)}r.n.push([nx,ny,nz])});
    }
    const cr=Math.cos((opt.crease||28)*Math.PI/180);
    const hard=[],soft=[];
    em.forEach(r=>{const E=[r.p[0],r.p[1],r.p[2],r.q[0],r.q[1],r.q[2],ctx];
      if(r.n.length===1)hard.push(E);
      else{const a=r.n[0],b=r.n[1];const dot=a[0]*b[0]+a[1]*b[1]+a[2]*b[2];if(a[2]*b[2]<0)hard.push(E);else if(dot<0.34)hard.push(E);else if(dot<cr)soft.push(E)}});
    hard.forEach(E=>edges.push(E));if(soft.length<(opt.softCap||1400))soft.forEach(E=>edges.push(E));
  });
  if(!tris.length)return null;
  let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;tris.forEach(t=>{for(let i=0;i<9;i+=3){x0=Math.min(x0,t[i]);x1=Math.max(x1,t[i]);y0=Math.min(y0,t[i+1]);y1=Math.max(y1,t[i+1])}});
  const cs=Math.max(8,Math.max(x1-x0,y1-y0)/160),nx=Math.ceil((x1-x0)/cs)+1,ny=Math.ceil((y1-y0)/cs)+1,grid=new Array(nx*ny);
  tris.forEach((t,ti)=>{const a0=Math.floor((Math.min(t[0],t[3],t[6])-x0)/cs),a1=Math.floor((Math.max(t[0],t[3],t[6])-x0)/cs),b0=Math.floor((Math.min(t[1],t[4],t[7])-y0)/cs),b1=Math.floor((Math.max(t[1],t[4],t[7])-y0)/cs);
    for(let i=a0;i<=a1;i++)for(let j=b0;j<=b1;j++){const k=i+j*nx;(grid[k]||(grid[k]=[])).push(ti)}});
  const EPS=opt.eps||1.2;
  function hidden(x,y,z){const c=grid[Math.floor((x-x0)/cs)+Math.floor((y-y0)/cs)*nx];if(!c)return false;
    for(let q=0;q<c.length;q++){const t=tris[c[q]];const ax=t[0],ay=t[1],bx=t[3],by=t[4],cx=t[6],cy=t[7];const den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy);if(Math.abs(den)<1e-9)continue;
      const l1=((by-cy)*(x-cx)+(cx-bx)*(y-cy))/den,l2=((cy-ay)*(x-cx)+(ax-cx)*(y-cy))/den,l3=1-l1-l2;if(l1<-1e-4||l2<-1e-4||l3<-1e-4)continue;
      if(l1*t[2]+l2*t[5]+l3*t[8]<z-EPS)return true}return false}
  const segs=[],csegs=[],seen=new Set(),step=opt.step||6;
  edges.forEach(e=>{const dx=e[3]-e[0],dy=e[4]-e[1],dz=e[5]-e[2],L=Math.hypot(dx,dy);if(L<0.4)return;
    const k=[e[0],e[1],e[3],e[4]].map(n=>Math.round(n*2));const kk=(k[0]<k[2]||(k[0]===k[2]&&k[1]<=k[3]))?k.join(','):[k[2],k[3],k[0],k[1]].join(',');
    const n=Math.max(2,Math.ceil(L/step));let st=-1;const key0=kk;
    const runs=[];for(let i=0;i<n;i++){const t=(i+.5)/n;const h=hidden(e[0]+dx*t,e[1]+dy*t,e[2]+dz*t);if(!h&&st<0)st=i;if(h&&st>=0){runs.push([st/n,i/n]);st=-1}}if(st>=0)runs.push([st/n,1]);
    runs.forEach(r=>{const s=[e[0]+dx*r[0],e[1]+dy*r[0],e[0]+dx*r[1],e[1]+dy*r[1]].map(n=>Math.round(n*10)/10);const sk=key0+'|'+r[0].toFixed(3)+'|'+r[1].toFixed(3);if(seen.has(sk))return;seen.add(sk);(e[6]?csegs:segs).push(s)})});
  let bx0=1e9,bx1=-1e9,by0=1e9,by1=-1e9;segs.concat(csegs).forEach(s=>{bx0=Math.min(bx0,s[0],s[2]);bx1=Math.max(bx1,s[0],s[2]);by0=Math.min(by0,s[1],s[3]);by1=Math.max(by1,s[1],s[3])});
  return {segs:segs,ctx:csegs,box:[bx0,by0,bx1,by1],tris:tris.length,edges:edges.length};
};
