const S=1080,cv=document.getElementById('cv'),ctx=cv.getContext('2d');
const FF='Pretendard,"Apple SD Gothic Neo","Noto Sans KR","Noto Sans CJK KR","Malgun Gothic",sans-serif';
function rng(s){return function(){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),ss=(a,b,v)=>{v=clamp((v-a)/(b-a));return v*v*(3-2*v)};
const eio=v=>{v=clamp(v);return v<.5?4*v*v*v:1-Math.pow(-2*v+2,3)/2},eout=v=>1-Math.pow(1-clamp(v),3),expo=v=>v>=1?1:1-Math.pow(2,-10*clamp(v));
function mk(w=S,h=S){const c=document.createElement('canvas');c.width=w;c.height=h;return c}
const mctx=mk(10,10).getContext('2d');
function meas(txt,w,fs){mctx.font=`${w} ${fs}px ${FF}`;const m=mctx.measureText(txt);return{w:m.width,a:m.actualBoundingBoxAscent||fs*.8,d:m.actualBoundingBoxDescent||fs*.1}}
function textC(g,txt,x,yc,w,fs){g.font=`${w} ${fs}px ${FF}`;const m=meas(txt,w,fs);g.fillText(txt,x,yc+(m.a-m.d)/2)}
function split(T){if(T.includes('|'))return T.split('|').map(s=>s.trim());const ws=T.split(' ');if([...T].length<=5||ws.length<2)return[T];
 let best=null;for(let i=1;i<ws.length;i++){const a=ws.slice(0,i).join(' '),b=ws.slice(i).join(' ');const d=Math.abs([...a].length-[...b].length);if(!best||d<best.d)best={d,l:[a,b]}}return best.l}
function fitLines(L,w,maxW,maxH,lh){let fs=Math.min(...L.map(l=>200*maxW/meas(l,w,200).w));return Math.min(fs,maxH/(L.length*lh))}
function maskOf(L,w,fs,lh,cy=S/2){const c=mk(),g=c.getContext('2d');g.fillStyle='#fff';g.textAlign='center';const y0=cy-lh*fs*L.length/2;L.forEach((l,i)=>textC(g,l,S/2,y0+lh*fs*(i+.5),w,fs));return c}
const FX={};

FX.mask={title:'마스크 리빌',def:'새해 첫 출근',init(T){this.L=split(T);this.fs=fitLines(this.L,900,860,640,1.2);this.lh=this.fs*1.2},
draw(t){ctx.fillStyle='#121212';ctx.fillRect(0,0,S,S);const{L,fs,lh}=this;const y0=S/2-lh*L.length/2;ctx.textAlign='left';
 L.forEach((l,i)=>{const m=meas(l,900,fs),x0=S/2-m.w/2,yc=y0+lh*(i+.5),p=t-.25-i*.4,pad=18;
  const grow=eio(p/.4),shr=eio((p-.45)/.4),bx=x0-pad+(m.w+2*pad)*shr,bw=(m.w+2*pad)*grow-(m.w+2*pad)*shr;
  const ex=eio((t-4.7-i*.12)/.55);
  if(p>.45){ctx.save();ctx.beginPath();ctx.rect(x0-pad,yc-lh/2,bx-(x0-pad),lh);ctx.clip();ctx.fillStyle=i===L.length-1?'#F2CB45':'#FAFAF7';textC(ctx,l,x0,yc-lh*ex,900,fs);ctx.restore()}
  if(bw>0){ctx.fillStyle='#F2CB45';ctx.fillRect(bx,yc-fs*.55,bw,fs*1.1)}})}};

FX.shimmer={title:'시머',def:'오픈 예정',init(T){this.L=split(T);this.fs=fitLines(this.L,800,860,600,1.2);const M=maskOf(this.L,800,this.fs,1.2);
 this.base=mk();const g=this.base.getContext('2d');g.drawImage(M,0,0);g.globalCompositeOperation='source-in';const lg=g.createLinearGradient(0,S*.3,0,S*.7);lg.addColorStop(0,'#C9A85E');lg.addColorStop(1,'#7D6331');g.fillStyle=lg;g.fillRect(0,0,S,S);
 this.M=M;this.tmp=mk();const R=rng(2);this.stars=Array.from({length:10},()=>({x:S*.1+R()*S*.8,y:S/2+(R()-.5)*this.fs*1.2*this.L.length,s:10+R()*14}))},
draw(t){const bg=ctx.createRadialGradient(S/2,S/2,60,S/2,S/2,S*.75);bg.addColorStop(0,'#24201A');bg.addColorStop(1,'#050505');ctx.fillStyle=bg;ctx.fillRect(0,0,S,S);
 const p=(t%3)/3,off=-500+(S+1000)*eio(p),g=this.tmp.getContext('2d');g.globalCompositeOperation='source-over';g.clearRect(0,0,S,S);g.drawImage(this.base,0,0);
 g.globalCompositeOperation='source-atop';const lg=g.createLinearGradient(off-260,0,off+260,S*.35);lg.addColorStop(0,'rgba(255,248,225,0)');lg.addColorStop(.36,'rgba(255,240,200,.2)');lg.addColorStop(.5,'rgba(255,255,255,1)');lg.addColorStop(.64,'rgba(255,240,200,.2)');lg.addColorStop(1,'rgba(255,248,225,0)');g.fillStyle=lg;g.fillRect(0,0,S,S);
 ctx.save();ctx.shadowColor='rgba(242,203,69,.45)';ctx.shadowBlur=30;ctx.drawImage(this.tmp,0,0);ctx.restore();
 for(const s of this.stars){const d=Math.abs(s.x+ (s.y-S/2)*.7-off);const a=clamp(1-d/160);if(a>0){ctx.save();ctx.globalAlpha=a;ctx.fillStyle='#fff';ctx.translate(s.x,s.y);ctx.beginPath();for(let k=0;k<4;k++){ctx.rotate(Math.PI/2);ctx.moveTo(0,-s.s);ctx.quadraticCurveTo(0,0,s.s*.25,0)}ctx.fill();ctx.restore()}}}};

FX.count={title:'카운트업',def:'누적 판매 10,000개',init(T){const m=T.match(/^(.*?)(\d[\d,]*)(.*)$/);if(m){this.pre=m[1].trim();this.n=parseInt(m[2].replace(/,/g,''));this.suf=m[3].trim()}else{this.pre=T;this.n=0;this.suf=''}
 this.F=this.n.toLocaleString('en-US');let fs=200;const dw=meas('0',900,fs).w,cw=meas(',',900,fs).w;const tw=[...this.F].reduce((a,c)=>a+(c===','?cw:dw),0)+(this.suf?meas(this.suf,900,fs*.62).w+fs*.06:0);
 this.fs=Math.min(fs*900/tw,380);this.fp=Math.min(this.fs*.36,this.pre?200*860/meas(this.pre,800,200).w:999)},
draw(t){ctx.fillStyle='#0D0D0D';ctx.fillRect(0,0,S,S);const fs=this.fs,dw=meas('0',900,fs).w,cw=meas(',',900,fs).w,sw=this.suf?meas(this.suf,900,fs*.62).w+fs*.06:0;
 const slots=[...this.F],tw=slots.reduce((a,c)=>a+(c===','?cw:dw),0)+sw;ctx.globalAlpha=1-ss(5.4,5.95,t);
 const v=Math.round(this.n*expo(t/2.6)),C=[...v.toLocaleString('en-US')];const pop=t>2.6&&t<3?1+.08*Math.sin(Math.PI*(t-2.6)/.4):1;
 const yc=S*.55,top=yc-fs*.5;ctx.textAlign='center';
 if(this.pre){ctx.fillStyle='#FAFAF7';textC(ctx,this.pre,S/2,top-this.fp*.9,800,this.fp)}
 ctx.save();ctx.translate(S/2,yc);ctx.scale(pop,pop);ctx.translate(-S/2,-yc);
 let x=S/2-tw/2;const lg=ctx.createLinearGradient(0,yc-fs/2,0,yc+fs/2);lg.addColorStop(0,'#FFE38A');lg.addColorStop(1,'#E0A93A');ctx.fillStyle=lg;
 const shift=slots.length-C.length;slots.forEach((c,i)=>{const w=c===','?cw:dw,ch=C[i-shift];if(ch)textC(ctx,ch,x+w/2,yc,900,fs);x+=w});
 if(this.suf){ctx.fillStyle='#FAFAF7';ctx.textAlign='left';const m=meas(this.suf,900,fs*.62),mb=meas('0',900,fs);ctx.font=`900 ${fs*.62}px ${FF}`;ctx.fillText(this.suf,x+fs*.06,yc+(mb.a-mb.d)/2)}
 ctx.restore();const u=eout((t-2.7)/.5);if(u>0){ctx.fillStyle='#D62430';ctx.fillRect(S/2-tw/2,yc+fs*.55,tw*u,fs*.08)}ctx.globalAlpha=1}};

FX.particle={title:'파티클',def:'2027',init(T){this.L=split(T);this.fs=fitLines(this.L,900,880,560,1.15);const M=maskOf(this.L,900,this.fs,1.15),d=M.getContext('2d').getImageData(0,0,S,S).data,R=rng(6);this.P=[];
 const cols=['#FFE08A','#FFFFFF','#F2CB45','#FFC8A0'];for(let y=0;y<S;y+=7)for(let x=0;x<S;x+=7)if(d[(y*S+x)*4+3]>128){const a=R()*7,r=300+R()*700;this.P.push({tx:x,ty:y,sx:S/2+Math.cos(a)*r,sy:S/2+Math.sin(a)*r,c:cols[(R()*4)|0],z:2.5+R()*2.5,d:R()*.5,ph:R()*7})}
 this.M=M},
draw(t){const bg=ctx.createRadialGradient(S/2,S/2,50,S/2,S/2,S*.8);bg.addColorStop(0,'#1A2550');bg.addColorStop(1,'#060A1C');ctx.fillStyle=bg;ctx.fillRect(0,0,S,S);
 const hold=ss(2,2.4,t)*(1-ss(4,4.3,t));if(hold>0){ctx.save();ctx.globalAlpha=.22*hold;ctx.shadowColor='#F2CB45';ctx.shadowBlur=40;ctx.drawImage(this.M,0,0);ctx.restore()}
 ctx.globalCompositeOperation='lighter';for(const p of this.P){let k;if(t<4.2)k=eio((t-p.d)/1.6);else k=1-eio((t-4.2-p.d)/1.3);
  const sw=(1-k)*40,x=p.sx+(p.tx-p.sx)*k+Math.sin(t*3+p.ph)*sw,y=p.sy+(p.ty-p.sy)*k+Math.cos(t*2.5+p.ph)*sw,tw=k>.99?.65+.35*Math.sin(t*6+p.ph):1;
  ctx.globalAlpha=(.35+.65*k)*tw;ctx.fillStyle=p.c;ctx.fillRect(x-p.z/2,y-p.z/2,p.z,p.z)}ctx.globalCompositeOperation='source-over';ctx.globalAlpha=1}};

FX.squash={title:'스쿼시 앤 스트레치',def:'말랑말랑',init(T){this.C=[...T];const gap=.1;const w=this.C.map(c=>meas(c,900,200).w);const tot=w.reduce((a,b)=>a+b,0)+200*gap*(this.C.length-1);
 this.fs=Math.min(200*900/tot,320);const k=this.fs/200;let x=S/2-tot*k/2;this.X=w.map(v=>{const c=x+v*k/2;x+=v*k+200*gap*k;return c});this.W=w.map(v=>v*k)},
draw(t){ctx.fillStyle='#FFF2F7';ctx.fillRect(0,0,S,S);const fs=this.fs,gy=S*.66,H=fs*.85,cols=['#FF6FA8','#FF8FB9','#FF6FA8','#FF8FB9'];
 ctx.fillStyle='#F7D9E5';ctx.fillRect(0,gy+4,S,S-gy);
 this.C.forEach((c,i)=>{if(c===' ')return;const u=((t/1.5)+i*.11)%1,y=gy-H*4*u*(1-u),sp=Math.abs(1-2*u),con=Math.exp(-Math.pow(Math.min(u,1-u)/.07,2));
  const sy=1+.22*sp*(1-con)-.3*con,sx=1/Math.pow(sy,.8),hr=(gy-y)/H;
  ctx.fillStyle=`rgba(190,80,120,${.22*(1-hr*.7)})`;ctx.beginPath();ctx.ellipse(this.X[i],gy+10,this.W[i]*(.55-.25*hr)*sx,14*(1-hr*.5),0,0,7);ctx.fill();
  ctx.save();ctx.translate(this.X[i],y);ctx.scale(sx,sy);const m=meas(c,900,fs);ctx.font=`900 ${fs}px ${FF}`;ctx.textAlign='center';const by=-m.d;
  ctx.lineJoin='round';ctx.lineWidth=fs*.08;ctx.strokeStyle='#C2457A';ctx.strokeText(c,0,by);const lg=ctx.createLinearGradient(0,-m.a,0,0);lg.addColorStop(0,'#FFC2DA');lg.addColorStop(1,cols[i%4]);ctx.fillStyle=lg;ctx.fillText(c,0,by);
  ctx.restore()})}};

FX.marquee={title:'마키',def:'오늘만 무료 배송',init(T){const u=T+'   ★   ';this.B=[{y:.3,r:-.07,h:150,bg:'#F2CB45',fg:'#141414',fs:84,dir:1,k:2},{y:.5,r:.045,h:250,bg:'#141414',fg:'#F2CB45',fs:160,dir:-1,k:1},{y:.71,r:-.05,h:150,bg:'#D62430',fg:'#FFFFFF',fs:84,dir:1,k:2}];
 this.B.forEach(b=>{b.u=u;b.uw=meas(u,900,b.fs).w})},
draw(t){ctx.fillStyle='#FAFAF7';ctx.fillRect(0,0,S,S);for(const b of this.B){ctx.save();ctx.translate(S/2,S*b.y);ctx.rotate(b.r);ctx.fillStyle=b.bg;ctx.fillRect(-S,-b.h/2,2*S,b.h);
 ctx.fillStyle=b.fg;ctx.textAlign='left';const off=((t/6)*b.uw*b.k)%b.uw;let x=-S-(b.dir>0?off:b.uw-off);while(x<S){textC(ctx,b.u,x,0,900,b.fs);x+=b.uw}ctx.restore()}}};

FX.stop={title:'움직일 때만 보이는 글자',def:'멈춰봐',init(T){this.cell=13;this.n=Math.ceil(S/13);const R=rng(12),N=this.n;this.A=new Uint8Array(N*N);this.Bn=new Uint8Array(N*N);for(let i=0;i<N*N;i++){this.A[i]=R()<.5;this.Bn[i]=R()<.5}
 const L=split(T),fs=fitLines(L,900,900,700,1.1),M=maskOf(L,900,fs,1.1).getContext('2d').getImageData(0,0,S,S).data;this.I=new Uint8Array(N*N);
 for(let r=0;r<N;r++)for(let c=0;c<N;c++){const x=Math.min(S-1,c*13+6),y=Math.min(S-1,r*13+6);this.I[r*N+c]=M[(y*S+x)*4+3]>128}},
draw(t,T){ctx.fillStyle='#F4F1EA';ctx.fillRect(0,0,S,S);const N=this.n,c=this.cell,k=Math.floor(16*(Math.floor(T/6)*4+Math.min(t,4)));ctx.fillStyle='#141414';ctx.beginPath();
 for(let r=0;r<N;r++)for(let q=0;q<N;q++){const on=this.I[r*N+q]?this.A[((r+k)%N)*N+q]:this.Bn[(((r-k)%N+N)%N)*N+q];if(on)ctx.rect(q*c+1.5,r*c+1.5,c-3,c-3)}ctx.fill()}};
