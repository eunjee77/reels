const S=900,cv=document.getElementById('cv'),ctx=cv.getContext('2d'),LOOP=2,R=170,CX=450,GY=450;
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),lerp=(a,b,k)=>a+(b-a)*k,TAU=Math.PI*2;
const eout=v=>1-Math.pow(1-clamp(v),3),ein=v=>Math.pow(clamp(v),3),eio=v=>{v=clamp(v);return v<.5?4*v*v*v:1-Math.pow(-2*v+2,3)/2};
const back=(v,c=1.9)=>{v=clamp(v);return 1+(c+1)*Math.pow(v-1,3)+c*Math.pow(v-1,2)};
function rng(s){return function(){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const PAL={o:{a:['#FFA34D','#E2600C'],st:'#B84A06',r:['#FFC184','#C9540A'],i:['#E9690F','#FF9A3D'],h:'#7A2E02'},t:{a:['#5ED6C8','#14907F'],st:'#0B6A5D',r:['#9EEBE1','#0F7D6F'],i:['#18A08F','#4FD0C1'],h:'#06443B'}};
function sh(g,h,m){const r=h*(1-.72*m);g.beginPath();g.moveTo(-h+r,-h);g.arcTo(h,-h,h,h,r);g.arcTo(h,h,-h,h,r);g.arcTo(-h,h,-h,-h,r);g.arcTo(-h,-h,h,-h,r);g.closePath()}
function lg(g,c){const q=g.createLinearGradient(-R,-R,R,R);q.addColorStop(0,c[0]);q.addColorStop(1,c[1]);return q}
function button(o={},g=ctx){const{x=CX,y=GY,s=1,rot=0,sx=1,sy=1,a=1,m=0,pal='o'}=o;if(s<=0||a<=0)return;const P=PAL[pal];g.save();g.globalAlpha*=a;g.translate(x,y);g.scale(s*sx,s*sy);g.rotate(rot);
 sh(g,R,m);g.fillStyle=lg(g,P.a);g.fill();g.lineWidth=6;g.strokeStyle=P.st;g.stroke();
 sh(g,R*.8,m);g.lineWidth=R*.1;g.strokeStyle=lg(g,P.r);g.stroke();sh(g,R*.74,m);g.fillStyle=lg(g,P.i);g.fill();
 for(const [hx,hy] of [[-1,-1],[1,-1],[-1,1],[1,1]]){const px=hx*R*.22,py=hy*R*.22,hr=R*.1;g.beginPath();g.arc(px,py,hr,0,7);g.fillStyle=P.h;g.fill();
  g.beginPath();g.arc(px+hr*.25,py+hr*.25,hr*.75,0,7);g.fillStyle='rgba(30,10,0,.5)';g.fill();g.beginPath();g.arc(px,py,hr,.2*Math.PI,.8*Math.PI);g.lineWidth=3;g.strokeStyle='rgba(255,230,200,.7)';g.stroke()}
 g.rotate(-rot);g.beginPath();g.ellipse(-R*.42,-R*.5,R*.3,R*.12,-.7,0,7);g.fillStyle='rgba(255,255,255,.35)';g.fill();g.restore()}
function shadow(x,y,w,a){if(a<=0)return;ctx.save();ctx.translate(x,y);ctx.scale(1,.22);const q=ctx.createRadialGradient(0,0,0,0,0,w);q.addColorStop(0,`rgba(60,25,0,${a})`);q.addColorStop(.6,`rgba(60,25,0,${a*.45})`);q.addColorStop(1,'rgba(60,25,0,0)');ctx.fillStyle=q;ctx.beginPath();ctx.arc(0,0,w,0,7);ctx.fill();ctx.restore()}
const BC=document.createElement('canvas');BC.width=BC.height=2*R+20;{const g=BC.getContext('2d');button({x:R+10,y:R+10},g)}
function wedges(n,seed){const r=rng(seed);return Array.from({length:n},(_,i)=>{const a0=i/n*TAU,a1=(i+1)/n*TAU,am=(a0+a1)/2,sp=380+r()*420;return{a0,a1,am,vx:Math.cos(am)*sp+(r()-.5)*120,vy:Math.sin(am)*sp-150-r()*150,vr:(r()-.5)*9}})}
function wedge(w,x,y,rot,a,s=1){ctx.save();ctx.globalAlpha=a;ctx.translate(x,y);ctx.rotate(rot);ctx.scale(s,s);ctx.beginPath();ctx.moveTo(0,0);ctx.arc(0,0,R+4,w.a0,w.a1);ctx.closePath();ctx.clip();ctx.drawImage(BC,-R-10,-R-10);ctx.restore()}
