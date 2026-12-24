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
const hold4=t=>Math.min(t,4);
function rrect(g,x,y,w,h,r){g.beginPath();g.moveTo(x+r,y);g.arcTo(x+w,y,x+w,y+h,r);g.arcTo(x+w,y+h,x,y+h,r);g.arcTo(x,y+h,x,y,r);g.arcTo(x,y,x+w,y,r);g.closePath()}
const elastic=v=>v<=0?0:v>=1?1:Math.pow(2,-10*v)*Math.sin((v*10-.75)*2.094)+1;

FX.sales={title:'매출 카드',def:'이번 달 매출',cycle:5,init(T){this.T=T;this.V=[7820,8450,9100,8800,10560,12480];this.M=['7월','8월','9월','10월','11월','12월']},
draw(t){t=hold4(t);ctx.fillStyle='#EEF0F4';ctx.fillRect(0,0,S,S);
 ctx.save();ctx.shadowColor='rgba(30,40,70,.12)';ctx.shadowBlur=50;ctx.shadowOffsetY=20;rrect(ctx,60,60,960,960,56);ctx.fillStyle='#fff';ctx.fill();ctx.restore();
 ctx.textAlign='left';ctx.fillStyle='#6B7280';textC(ctx,this.T,130,175,700,54);
 const v=Math.round(124800000*expo(t/1.7)),eok=Math.floor(v/1e8),man=Math.floor(v%1e8/1e4);
 const s=v<1e4?v.toLocaleString('en-US')+'원':(eok?eok+'억 ':'')+(man?man.toLocaleString('en-US')+'만':'')+' 원';
 ctx.fillStyle='#111827';textC(ctx,s,126,300,900,124);
 const b=elastic(clamp((t-3.05)/.55));if(b>0){ctx.save();ctx.translate(838,175);ctx.scale(b,b);rrect(ctx,-102,-44,204,88,44);ctx.fillStyle='#16A34A';ctx.fill();ctx.fillStyle='#fff';ctx.textAlign='center';textC(ctx,'+18%',0,0,900,52);ctx.restore()}
 const x0=150,x1=930,y0=470,y1=840,mn=7000,mx=13000,P=this.V.map((v,i)=>[x0+(x1-x0)*i/5,y1-(y1-y0)*(v-mn)/(mx-mn)]);
 ctx.strokeStyle='#EEF0F4';ctx.lineWidth=3;for(let k=0;k<4;k++){const y=y0+(y1-y0)*k/3;ctx.beginPath();ctx.moveTo(x0-20,y);ctx.lineTo(x1+20,y);ctx.stroke()}
 ctx.fillStyle='#9CA3AF';ctx.textAlign='center';this.M.forEach((m,i)=>textC(ctx,m,P[i][0],y1+60,700,38));
 const p=eio((t-1.2)/1.7),cx=x0-10+(x1-x0+40)*p;
 ctx.save();ctx.beginPath();ctx.rect(0,0,cx,S);ctx.clip();
 const gr=ctx.createLinearGradient(0,y0,0,y1);gr.addColorStop(0,'rgba(37,99,235,.28)');gr.addColorStop(1,'rgba(37,99,235,0)');
 ctx.beginPath();ctx.moveTo(P[0][0],y1);P.forEach(q=>ctx.lineTo(q[0],q[1]));ctx.lineTo(P[5][0],y1);ctx.fillStyle=gr;ctx.fill();
 ctx.beginPath();P.forEach((q,i)=>i?ctx.lineTo(q[0],q[1]):ctx.moveTo(q[0],q[1]));ctx.strokeStyle='#2563EB';ctx.lineWidth=9;ctx.lineJoin='round';ctx.lineCap='round';ctx.stroke();ctx.restore();
 P.forEach((q,i)=>{if(q[0]>cx)return;const last=i===5,r=last?18:11;ctx.beginPath();ctx.arc(q[0],q[1],r,0,7);ctx.fillStyle='#fff';ctx.fill();ctx.lineWidth=last?8:6;ctx.strokeStyle='#2563EB';ctx.stroke()})}};

FX.bars={title:'판매 순위 막대그래프',def:'카페 메뉴 판매 순위',cycle:5,init(T){this.T=T;this.N=['아메리카노','카페라떼','바닐라라떼','콜드브루','말차라떼'];this.C=['#3B2A20','#C08B5C','#F2CB45','#2F4B7C','#6FA35C'];
 this.D=[[120,85,60,45,30],[110,90,70,65,40],[105,80,95,70,55],[100,75,90,110,60],[125,70,85,95,115]];this.W=['월','화','수','목','금'];
 this.R=this.D.map(d=>{const o=d.map((v,i)=>i).sort((a,b)=>d[b]-d[a]);const r=[];o.forEach((i,k)=>r[i]=k);return r})},
draw(t){t=hold4(t);ctx.fillStyle='#FAFAF7';ctx.fillRect(0,0,S,S);
 let d,e;if(t<.6){d=0;e=0}else{const u=(t-.6)/.85;d=Math.min(3,Math.floor(u));e=Math.min(1,(u-d)/.65);if(u>=4){d=3;e=1}}
 const g0=t<.6?eout(t/.6):1,ee=eio(e),a=this.D[d],b=this.D[Math.min(4,d+(t<.6?0:1))],ra=this.R[d],rb=this.R[Math.min(4,d+(t<.6?0:1))];
 const day=t<.6?0:(ee>.5?d+1:d);
 ctx.textAlign='left';ctx.fillStyle='#242424';textC(ctx,this.T,70,110,900,58);ctx.fillStyle='#8A8A85';textC(ctx,'하루 판매 잔 수',72,178,600,36);
 ctx.textAlign='right';ctx.fillStyle='#242424';const pop=t<.6?1:1+.12*Math.sin(Math.PI*clamp((e-.4)/.3));ctx.save();ctx.translate(1010,140);ctx.scale(pop,pop);textC(ctx,this.W[day]+'요일',0,0,900,104);ctx.restore();
 const top=280,gap=148,bh=104,xl=300,wmax=600,mx=135;
 this.N.forEach((n,i)=>{const v=(a[i]+(b[i]-a[i])*ee)*g0,r=ra[i]+(rb[i]-ra[i])*ee,y=top+gap*r,w=wmax*v/mx;
  ctx.textAlign='right';ctx.fillStyle='#242424';textC(ctx,n,xl-22,y+bh/2,800,40);
  rrect(ctx,xl,y,Math.max(w,bh*.3),bh,22);ctx.fillStyle=this.C[i];ctx.fill();
  ctx.textAlign='left';ctx.fillStyle='#242424';textC(ctx,Math.round(v)+'잔',xl+Math.max(w,bh*.3)+18,y+bh/2,900,44)})}};

FX.namsan={title:'남산타워 라인 아트',def:'',cycle:5,init(){const P=[[30,820],[70,820],[70,720],[120,720],[120,650],[175,650],[175,740],[215,740],[215,600],[255,600],[255,570],[275,570],[275,600],[300,600],[300,760],[345,760],[345,690],[395,690],[395,790],[430,790]];
 for(let k=1;k<=12;k++){const u=k/12,x=(1-u)*(1-u)*430+2*u*(1-u)*520+u*u*628,y=(1-u)*(1-u)*790+2*u*(1-u)*640+u*u*640;P.push([x,y])}
 P.push([628,470],[598,466],[594,442],[612,422],[636,422],[639,330],[642,280],[645,330],[648,422],[672,422],[690,442],[686,466],[656,470],[656,640]);
 for(let k=1;k<=12;k++){const u=k/12,x=(1-u)*(1-u)*656+2*u*(1-u)*770+u*u*860,y=(1-u)*(1-u)*640+2*u*(1-u)*640+u*u*790;P.push([x,y])}
 P.push([860,790],[860,700],[905,700],[905,610],[950,610],[950,730],[985,730],[985,660],[1020,660],[1020,820],[1050,820]);this.P=P;
 let L=0;for(let i=1;i<P.length;i++)L+=Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]);this.L=L},
path(g){g.beginPath();this.P.forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]))},
draw(t){t=hold4(t);ctx.fillStyle='#F6EFDF';ctx.fillRect(0,0,S,S);const p=eio(t/2.5),f=ss(2.4,3.9,t),sy=880-430*eout((t-2.4)/1.5);
 if(f>0){const gl=ctx.createRadialGradient(640,sy,20,640,sy,620);gl.addColorStop(0,`rgba(255,190,120,${.55*f})`);gl.addColorStop(1,'rgba(255,190,120,0)');ctx.fillStyle=gl;ctx.fillRect(0,0,S,S);
  ctx.beginPath();ctx.arc(640,sy,120,0,7);ctx.fillStyle=`rgba(244,128,80,${.9*f})`;ctx.fill()}
 ctx.save();this.path(ctx);ctx.lineTo(1050,1080);ctx.lineTo(30,1080);ctx.closePath();ctx.fillStyle='#F6EFDF';ctx.fill();
 if(f>0){const gr=ctx.createLinearGradient(0,280,0,820);gr.addColorStop(0,`rgba(140,170,215,${.45*f})`);gr.addColorStop(1,`rgba(250,200,170,${.45*f})`);ctx.fillStyle=gr;ctx.fill()}ctx.restore();
 ctx.fillStyle='#F6EFDF';ctx.fillRect(0,821,S,S);
 ctx.strokeStyle='#1E2A5A';ctx.lineWidth=7;ctx.lineJoin='round';ctx.lineCap='round';ctx.setLineDash([this.L,this.L+10]);ctx.lineDashOffset=this.L*(1-p);this.path(ctx);ctx.stroke();ctx.setLineDash([]);
 let acc=0,tip=this.P[0],goal=this.L*p;for(let i=1;i<this.P.length;i++){const a=this.P[i-1],b=this.P[i],l=Math.hypot(b[0]-a[0],b[1]-a[1]);if(acc+l>=goal){const k=(goal-acc)/l;tip=[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k];break}acc+=l;tip=b}
 if(p<1){ctx.beginPath();ctx.arc(tip[0],tip[1],9,0,7);ctx.fillStyle='#1E2A5A';ctx.fill()}
 ctx.fillStyle=`rgba(30,42,90,${ss(3,3.8,t)})`;ctx.textAlign='center';textC(ctx,'SEOUL',S/2,925,800,54)}};

FX.roadmap={title:'출시 로드맵',def:'신제품 출시 로드맵',cycle:5,init(T){this.T=T;this.St=[['기획','2027.01','고객 인터뷰로 컨셉 확정'],['디자인','2027.02','패키지·상세페이지 시안 완성'],['개발','2027.03','시제품 생산·품질 테스트'],['출시','2027.04','온라인 단독 출시']];
 const R=rng(21);this.cf=Array.from({length:60},(_,i)=>{const a=-Math.PI/2+(R()-.5)*2.6,s=350+R()*650;return{vx:Math.cos(a)*s,vy:Math.sin(a)*s,c:['#F2CB45','#FF6FA8','#3FA9FF','#22C48A'][i%4],r:R()*6,w:10+R()*10,h:6+R()*6}})},
draw(t){t=hold4(t);ctx.fillStyle='#FAFAF7';ctx.fillRect(0,0,S,S);ctx.textAlign='left';ctx.fillStyle='#242424';textC(ctx,this.T,70,110,900,64);
 const X=190,Y0=230,Y=i=>320+i*205,LT=i=>.25+.75*i,ly=Y0+(Y(3)-Y0)*clamp(t/LT(3)*1);
 const lineEnd=t>=LT(3)?Y(3):(()=>{for(let i=0;i<4;i++)if(t<LT(i)){const a=i?Y(i-1):Y0,ta=i?LT(i-1):0;return a+(Y(i)-a)*(t-ta)/(LT(i)-ta)}})();
 ctx.strokeStyle='#E8E8E5';ctx.lineWidth=10;ctx.beginPath();ctx.moveTo(X,Y0);ctx.lineTo(X,Y(3));ctx.stroke();
 ctx.strokeStyle='#242424';ctx.lineCap='round';ctx.beginPath();ctx.moveTo(X,Y0);ctx.lineTo(X,lineEnd);ctx.stroke();
 this.St.forEach((s,i)=>{const on=t>=LT(i),k=on?elastic(clamp((t-LT(i))/.5)):0,last=i===3,col=last?'#E0262F':'#F2CB45';
  ctx.beginPath();ctx.arc(X,Y(i),26,0,7);ctx.fillStyle=on?col:'#fff';ctx.fill();ctx.lineWidth=7;ctx.strokeStyle=on?'#242424':'#D6D6D2';ctx.stroke();
  if(on){ctx.beginPath();ctx.arc(X,Y(i),26+30*clamp((t-LT(i))/.5),0,7);ctx.strokeStyle=`rgba(242,203,69,${.6*(1-clamp((t-LT(i))/.5))})`;ctx.lineWidth=6;ctx.stroke()}
  const c=eout((t-LT(i)-.05)/.45);if(c>0){const cx=270+(1-c)*820;ctx.save();ctx.globalAlpha=c;ctx.shadowColor='rgba(0,0,0,.10)';ctx.shadowBlur=30;ctx.shadowOffsetY=10;rrect(ctx,cx,Y(i)-78,740,156,30);ctx.fillStyle='#fff';ctx.fill();ctx.restore();
   ctx.save();ctx.globalAlpha=c;ctx.textAlign='left';ctx.fillStyle=last?'#E0262F':'#242424';textC(ctx,s[0],cx+40,Y(i)-30,900,50);ctx.fillStyle='#8A8A85';ctx.textAlign='right';textC(ctx,s[1],cx+700,Y(i)-30,700,36);
   ctx.textAlign='left';ctx.fillStyle='#4A4A48';textC(ctx,s[2],cx+40,Y(i)+36,600,38);ctx.restore()}});
 const dt=t-LT(3);if(dt>0&&dt<1.3){for(const p of this.cf){ctx.save();ctx.globalAlpha=1-ss(.9,1.3,dt);ctx.translate(X+p.vx*dt*.8,Y(3)+p.vy*dt*.8+1100*dt*dt);ctx.rotate(p.r+dt*9);ctx.fillStyle=p.c;ctx.fillRect(-p.w/2,-p.h/2,p.w,p.h);ctx.restore()}}}};

FX.neon={title:'네온 간판',def:'카페 OPEN',cycle:5,edit:true,init(T){const p=T.includes('|')?T.split('|'):(()=>{const w=T.split(' ');return w.length>1?[w[0],w.slice(1).join(' ')]:[T,'']})();this.A=p[0].trim();this.B=(p[1]||'').trim();
 this.fa=Math.min(240,200*700/meas(this.A,800,200).w);this.fb=this.B?Math.min(230,200*760/meas(this.B,900,200).w):0;
 const w=mk(),g=w.getContext('2d');g.fillStyle='#120A09';g.fillRect(0,0,S,S);const R=rng(3);
 for(let r=0;r<S/60+1;r++)for(let c=-1;c<S/130+1;c++){const x=c*130+(r%2?65:0),y=r*60,l=18+R()*10;g.fillStyle=`hsl(${8+R()*8},38%,${l}%)`;g.fillRect(x+4,y+4,122,52)}
 for(let i=0;i<9000;i++){g.fillStyle=`rgba(0,0,0,${R()*.35})`;g.fillRect(R()*S,R()*S,2,2)}
 const v=g.createRadialGradient(S/2,S/2,200,S/2,S/2,S*.75);v.addColorStop(0,'rgba(0,0,0,.25)');v.addColorStop(1,'rgba(0,0,0,.8)');g.fillStyle=v;g.fillRect(0,0,S,S);this.wall=w;
 this.fl=[[[.25,.32],[.45,.5],[.8,1.15],[1.3,1.36],[1.55,9]],[[.6,.66],[1.0,1.06],[1.4,1.7],[1.85,1.9],[2.05,9]]]},
lvl(k,t){for(const [a,b] of this.fl[k])if(t>=a&&t<b){const j=t<2.1?.75+.25*Math.sin(t*90+k*3):1;return j}return 0},
tube(txt,x,y,w,fs,col,on){ctx.font=`${w} ${fs}px ${FF}`;ctx.textAlign='center';const m=meas(txt,w,fs),by=y+(m.a-m.d)/2;ctx.lineJoin='round';ctx.lineCap='round';
 if(on<=0){ctx.strokeStyle='rgba(120,90,95,.5)';ctx.lineWidth=fs*.06;ctx.strokeText(txt,x,by);return}
 ctx.save();ctx.globalAlpha=on;ctx.shadowColor=col;ctx.shadowBlur=60;ctx.strokeStyle=col;ctx.lineWidth=fs*.075;ctx.strokeText(txt,x,by);ctx.shadowBlur=25;ctx.strokeText(txt,x,by);
 ctx.shadowBlur=0;ctx.strokeStyle='rgba(255,255,255,.9)';ctx.lineWidth=fs*.022;ctx.strokeText(txt,x,by);ctx.restore()},
draw(t){t=hold4(t);ctx.drawImage(this.wall,0,0);const a=this.lvl(0,t),b=this.B?this.lvl(1,t):0,g=ss(1.5,3,t);
 const glow=(x,y,c,al)=>{if(al<=0)return;const r=ctx.createRadialGradient(x,y,40,x,y,560);r.addColorStop(0,c.replace('A',.42*al));r.addColorStop(1,c.replace('A',0));ctx.fillStyle=r;ctx.fillRect(0,0,S,S)};
 const ya=this.B?S*.38:S/2,yb=S*.64;glow(S/2,ya,'rgba(255,79,163,A)',a*(.35+.65*g));if(this.B)glow(S/2,yb,'rgba(92,214,255,A)',b*(.35+.65*g));
 ctx.strokeStyle='rgba(200,200,200,.35)';ctx.lineWidth=3;ctx.beginPath();ctx.moveTo(300,0);ctx.lineTo(330,ya-this.fa*.7);ctx.moveTo(780,0);ctx.lineTo(750,ya-this.fa*.7);ctx.stroke();
 this.tube(this.A,S/2,ya,800,this.fa,'#FF4FA3',a);if(this.B){this.tube(this.B,S/2,yb,900,this.fb,'#5CD6FF',b);
  if(b>0){ctx.save();ctx.globalAlpha=b;ctx.shadowColor='#5CD6FF';ctx.shadowBlur=40;ctx.strokeStyle='#5CD6FF';ctx.lineWidth=8;const bw=meas(this.B,900,this.fb).w+110;rrect(ctx,S/2-bw/2,yb-this.fb*.62,bw,this.fb*1.24,40);ctx.stroke();ctx.restore()}}}};

FX.dots={title:'점이 모이는 파티클',def:'2027',cycle:5,edit:true,init(T){this.L=split(T);this.fs=fitLines(this.L,900,860,520,1.15);const M=maskOf(this.L,900,this.fs,1.15),d=M.getContext('2d').getImageData(0,0,S,S).data,R=rng(15),P=[];
 const cols=['#FF8A1F','#FFB000','#FFD34D','#FF6A00'];for(let y=0;y<S;y+=13)for(let x=0;x<S;x+=13){const px=x+(R()-.5)*5,py=y+(R()-.5)*5;if(d[((py|0)*S+(px|0))*4+3]>128){P.push({tx:px,ty:py,sx:R()*S,sy:R()*S,c:cols[(R()*4)|0],z:4+R()*3,d:R()*.35,ph:R()*7})}}this.P=P},
draw(t){t=hold4(t);ctx.fillStyle='#050505';ctx.fillRect(0,0,S,S);
 for(const p of this.P){let k;if(t<2.7)k=eio((t-p.d)/1.25);else k=1-eio((t-2.7-p.d*.6)/1.1);
  const x=p.sx+(p.tx-p.sx)*k+Math.sin(p.ph+t*2)*12*(1-k),y=p.sy+(p.ty-p.sy)*k+Math.cos(p.ph+t*2)*12*(1-k);
  const sp=t>1.6&&t<2.7?Math.max(0,Math.sin((t-1.6)*9+p.ph)):0;ctx.beginPath();ctx.arc(x,y,p.z*(1+.5*sp),0,7);ctx.fillStyle=sp>.85?'#FFF6D8':p.c;ctx.globalAlpha=.55+.45*k;
  if(sp>.6){ctx.shadowColor='#FFB000';ctx.shadowBlur=14}ctx.fill();ctx.shadowBlur=0}ctx.globalAlpha=1}};
