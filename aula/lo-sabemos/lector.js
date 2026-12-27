// ---------- lector de tarjetas: busca los cuadros en una imagen y dice qué tarjeta es y qué letra queda arriba ----------
// Todo se calcula en el propio aparato: la imagen no se guarda ni se envía a ningún sitio.
// Cada tarjeta es un cuadro de 7 × 7 casillas: el borde, negro, y dentro 25 casillas con su dibujo. A arriba, B a la derecha, C abajo y D a la izquierda.
const COD=[25925182,18215846,21057646,10626141,5154890,23618405,18278171,27898179,21387985,29904610,12712157,4126873,18320874,9187762,21566365,7409524,6417699,27419186,27875832,28633349,29547791,18596589,13485442,24910567,7547657,15563298,22179198,26338383,30961822,30025515,6584637,13715937,15137219,13312199,18627352,28746415,3456917,16495706,19473134,9843557];
const Lector=(()=>{
let W=0,H=0,G,G0,I,B,V,PX=new Int16Array(1<<15),PY=new Int16Array(1<<15);
const DX=[1,1,0,-1,-1,-1,0,1],DY=[0,1,1,1,0,-1,-1,-1];
// los 160 dibujos posibles: cada tarjeta, en sus cuatro giros
const GI=m=>{let o=0;for(let r=0;r<5;r++)for(let c=0;c<5;c++)o=o*2+(m>>>(24-((4-c)*5+r))&1);return o},DIC=[];COD.forEach((m,i)=>{for(let k=0;k<4;k++){DIC.push([m,i+1,k]);m=GI(m)}});
const pc=x=>{x-=x>>>1&0x55555555;x=(x&0x33333333)+(x>>>2&0x33333333);return((x+(x>>>4)&0x0f0f0f0f)*0x01010101)>>>24};
function casa(m){let b=null,d=99;for(const x of DIC){const k=pc(x[0]^m);if(k<d){d=k;b=x}}return[b[1],b[2],d]}
function prepara(w,h){if(w==W&&h==H)return;W=w;H=h;G=new Uint8Array(w*h);G0=new Uint8Array(w*h);I=new Uint32Array((w+1)*(h+1));B=new Uint8Array(w*h);V=new Uint8Array(w*h)}
function gris(p){for(let i=0,j=0,n=W*H;i<n;i++,j+=4)G[i]=p[j]*77+p[j+1]*151+p[j+2]*28>>8}
function suma(){const w=W+1;for(let y=0,i=0;y<H;y++){let s=0,k=(y+1)*w+1,a=y*w+1;for(let x=0;x<W;x++,i++,k++,a++){s+=G[i];I[k]=I[a]+s}}}
// con poca luz la imagen sale con grano: se suaviza un poco (media de 3 × 3)
function suave(){const w=W+1,g=G0;for(let y=0;y<H;y++){const y0=Math.max(0,y-1)*w,y1=Math.min(H,y+2)*w,al=(y1-y0)/w;let i=y*W;for(let x=0;x<W;x++,i++){const x0=x?x-1:0,x1=x+2<W?x+2:W;g[i]=(I[y1+x1]-I[y0+x1]-I[y1+x0]+I[y0+x0])/(al*(x1-x0))}}G0=G;G=g}
// blanco o negro según lo que haya alrededor: así aguanta las sombras y la luz de las ventanas. Con q < 1 solo cuenta lo muy oscuro: los dedos no se juntan con el dibujo
function umbral(r,c,q){const w=W+1;
 B.fill(0);for(let y=1;y<H-1;y++){const y0=Math.max(0,y-r)*w,y1=Math.min(H,y+r+1)*w,al=(y1-y0)/w;let i=y*W+1;for(let x=1;x<W-1;x++,i++){const x0=x>r?x-r:0,x1=x+r+1<W?x+r+1:W,s=I[y1+x1]-I[y0+x1]-I[y1+x0]+I[y0+x0];if((G[i]+c)*al*(x1-x0)<s*q)B[i]=1}}}
// da la vuelta al borde de una mancha negra
function borde(x0,y0,max){let x=x0,y=y0,b=4,d1=-1,n=0;for(;;){let d=-1,k=1;for(;k<=8;k++){d=b+k&7;if(B[(y+DY[d])*W+x+DX[d]])break}if(k>8)return 0;if(x==x0&&y==y0){if(d1<0)d1=d;else if(d==d1)return n}
  if(n>=max)return-1;PX[n]=x;PY[n++]=y;V[y*W+x]=1;x+=DX[d];y+=DY[d];b=(d&1?d+5:d+6)&7}}
// ¿es un cuadro? Busca las cuatro esquinas y las afina con la recta de cada lado
function esquinas(n){let sx=0,sy=0;for(let i=0;i<n;i++){sx+=PX[i];sy+=PY[i]}sx/=n;sy/=n;const lejos=(x,y)=>{let m=-1,k=0;for(let i=0;i<n;i++){const a=PX[i]-x,b=PY[i]-y,d=a*a+b*b;if(d>m){m=d;k=i}}return k};
 const a=lejos(sx,sy),c=lejos(PX[a],PY[a]),ux=PX[c]-PX[a],uy=PY[c]-PY[a];let mp=0,mn=0,b=-1,d=-1;for(let i=0;i<n;i++){const z=ux*(PY[i]-PY[a])-uy*(PX[i]-PX[a]);if(z>mp){mp=z;b=i}else if(z<mn){mn=z;d=i}}if(b<0||d<0)return null;
 const L=[a,b,c,d].sort((p,q)=>p-q),R=[];
 for(let i=0;i<4;i++){const p=L[i],q=L[(i+1)&3],k=(q-p+n)%n,g=Math.hypot(PX[q]-PX[p],PY[q]-PY[p]);if(g<11)return null;let ox=PX[p],oy=PY[p],cx=(PX[q]-ox)/g,cy=(PY[q]-oy)/g,x=0,y=0,lim=Math.max(1.6,g*.045);
  for(let v=0;v<3;v++){let N=0,sx1=0,sy1=0,xx=0,xy=0,yy=0,lo=1e9,hi=-1e9;for(let j=0;j<=k;j++){const t=(p+j)%n,u=PX[t]-ox,w=PY[t]-oy,al=u*cx+w*cy;if(al<g*.1||al>g*.9||Math.abs(u*cy-w*cx)>lim)continue;N++;sx1+=u;sy1+=w;xx+=u*u;xy+=u*w;yy+=w*w;if(al<lo)lo=al;if(al>hi)hi=al}if(N<g*.36||N<4||hi-lo<g*.38)return null;const mx=sx1/N,my=sy1/N;xx-=N*mx*mx;xy-=N*mx*my;yy-=N*my*my;const an=.5*Math.atan2(2*xy,xx-yy);let ax=Math.cos(an),ay=Math.sin(an);if(ax*cx+ay*cy<0){ax=-ax;ay=-ay}x=ox+mx;y=oy+my;const e=(xx*ay*ay-2*xy*ax*ay+yy*ax*ax)/N;cx=ax;cy=ay;const pr=(x-ox)*cx+(y-oy)*cy;ox=x-pr*cx;oy=y-pr*cy;if(v==2&&Math.sqrt(Math.max(0,e))>Math.max(.75,g*.022))return null;lim=Math.max(1.3,g*.022)}
  let nx=-cy,ny=cx;if(nx*(x-sx)+ny*(y-sy)<0){nx=-nx;ny=-ny}R.push([nx,ny,nx*(x+nx*.5)+ny*(y+ny*.5)])}                       // la recta, medio píxel hacia fuera
 const Q=[];for(let i=0;i<4;i++){const[a1,b1,c1]=R[(i+3)&3],[a2,b2,c2]=R[i],D=a1*b2-a2*b1;if(Math.abs(D)<.25)return null;const x=(c1*b2-c2*b1)/D,y=(a1*c2-a2*c1)/D;if(!(x>-3&&y>-3&&x<W+3&&y<H+3))return null;Q.push([x,y])}
 let S=0,lo=1e9,hi=0;for(let i=0;i<4;i++){const p=Q[i],q=Q[(i+1)&3],o=Q[(i+2)&3];S+=p[0]*q[1]-q[0]*p[1];const g=Math.hypot(q[0]-p[0],q[1]-p[1]);lo=Math.min(lo,g);hi=Math.max(hi,g);if((q[0]-p[0])*(o[1]-q[1])-(q[1]-p[1])*(o[0]-q[0])<=0)return null}
 if(lo<11||hi>lo*3.2)return null;return{q:Q,s:Math.sqrt(S/2)}}
const mira=(x,y)=>{if(x<0||y<0||x>=W-1||y>=H-1)return-1;const i=x|0,j=y|0,a=x-i,b=y-j,k=j*W+i;return(G[k]*(1-a)+G[k+1]*a)*(1-b)+(G[k+W]*(1-a)+G[k+W+1]*a)*b};
const VAL=new Float64Array(49);
function descifra(Q){const[p0,p1,p2,p3]=Q,dx1=p1[0]-p2[0],dx2=p3[0]-p2[0],dy1=p1[1]-p2[1],dy2=p3[1]-p2[1],sx=p0[0]-p1[0]+p2[0]-p3[0],sy=p0[1]-p1[1]+p2[1]-p3[1],D=dx1*dy2-dx2*dy1;if(!D)return null;
 const g=(sx*dy2-dx2*sy)/D,h=(dx1*sy-sx*dy1)/D,a=p1[0]-p0[0]+g*p1[0],b=p3[0]-p0[0]+h*p3[0],d=p1[1]-p0[1]+g*p1[1],e=p3[1]-p0[1]+h*p3[1],en=(u,v)=>{u/=7;v/=7;const z=g*u+h*v+1;return[(a*u+b*v+p0[0])/z,(d*u+e*v+p0[1])/z]},luz=(u,v)=>{const p=en(u,v);return mira(p[0]-.0,p[1]-.0)};
 let fu=[];for(let i=0;i<7;i++)for(const[u,v]of[[i+.5,-.55],[i+.5,7.55],[-.55,i+.5],[7.55,i+.5]]){const z=luz(u,v);if(z>=0)fu.push(z)}if(fu.length<14)return null;fu.sort((p,q)=>q-p);let bl=0,n=Math.ceil(fu.length*.6);for(let i=0;i<n;i++)bl+=fu[i];bl/=n;
 for(let r=0;r<7;r++)for(let c=0;c<7;c++){let s=0;for(const[u,v]of[[.5,.5],[.28,.28],[.72,.28],[.28,.72],[.72,.72]]){const z=luz(c+u,r+v);if(z<0)return null;s+=z}VAL[r*7+c]=s/5}
 let ne=0;for(let i=0;i<7;i++)for(const k of[i,42+i,i*7,i*7+6])ne+=VAL[k];ne/=28;if(bl-ne<20)return null;const T=(bl+ne)/2;let mal=0;for(let i=0;i<7;i++){if(VAL[i]>T)mal++;if(VAL[42+i]>T)mal++;if(i&&i<6){if(VAL[i*7]>T)mal++;if(VAL[i*7+6]>T)mal++}}if(mal>6)return null;
 // en las imágenes pequeñas cada casilla se mancha con las de al lado: se corrige un poco antes de decidir
 let m=0;for(let r=1;r<6;r++)for(let c=1;c<6;c++){const k=r*7+c,v=VAL[k]+.32*(VAL[k]-(VAL[k-1]+VAL[k+1]+VAL[k-7]+VAL[k+7])/4);m=m*2+(v<T?1:0)}
 // o el borde está entero y se perdonan dos casillas, o lo tapa un dedo y entonces lo de dentro tiene que coincidir
 const c=casa(m);return c[2]<=(mal==0?2:mal<3?1:mal<6?0:-1)?[...c,mal]:null}
const LET="ABCD";
// qué lado queda arriba en la imagen; si está muy torcida, no se decide
function arriba(Q,k){let x=0,y=0;for(const q of Q){x+=q[0]/4;y+=q[1]/4}let m=-2,b=0;for(let i=0;i<4;i++){const p=Q[i],q=Q[(i+1)&3],u=(p[0]+q[0])/2-x,v=(p[1]+q[1])/2-y,z=-v/Math.hypot(u,v);if(z>m){m=z;b=i}}return m>.83?((4-k)+b)%4:-1}
let vez=0;
// cuatro formas de mirar, que se van turnando; si el aparato es rápido, dos en cada imagen
const MODO=[[92,8,1,0],[46,0,.64,0],[60,6,1,1],[60,0,.7,1]];let ult=0;
function lee(p,w,h){const t0=performance.now(),T=new Map();prepara(w,h);gris(p);suma();const n=ult&&ult<34?2:1;let su=0;for(let i=0;i<n;i++){const m=MODO[vez++&3];if(m[3]&&!su){suave();suma();su=1}mirar(m,T)}ult=(performance.now()-t0)/n;return[...T.values()]}
function mirar([r0,c0,q0],T){const w=W,h=H;umbral(Math.max(7,Math.round(w/r0)),c0,q0);V.fill(0);const max=Math.min(PX.length-1,(w+h)*2);
 for(let y=1;y<H-1;y++){let i=y*W+1;for(let x=1;x<W-1;x++,i++){if(!B[i]||B[i-1]||V[i])continue;const n=borde(x,y,max);if(n<40)continue;const e=esquinas(n);if(!e)continue;const c=descifra(e.q);if(!c)continue;const t={n:c[0],l:arriba(e.q,c[1]),e:c[2]+c[3]*.5,q:e.q,s:e.s},v=T.get(c[0]);if(!v||t.e<v.e||t.e==v.e&&t.s>v.s)T.set(c[0],t)}}}
return{lee,LET,COD}})();
if(typeof importScripts=="function"&&typeof document=="undefined")onmessage=e=>{const{b,w,h}=e.data,t=performance.now(),r=Lector.lee(new Uint8ClampedArray(b),w,h);postMessage({r,b,ms:performance.now()-t},[b])};
if(typeof module!="undefined")module.exports=Lector;
