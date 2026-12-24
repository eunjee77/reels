const W=1080,H=1920,cv=document.getElementById('cv'),ctx=cv.getContext('2d');
const FF='"Noto Sans CJK KR","Noto Sans CJK HK",Pretendard,sans-serif';
const IV='#FFF6E6',PK='#FF5C93',GR='#5BE38C',RD='#FF4040',YE='#F7D748',GD='#E9C46A';
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),lerp=(a,b,k)=>a+(b-a)*k,TAU=Math.PI*2;
const eout=v=>1-Math.pow(1-clamp(v),3),eio=v=>{v=clamp(v);return v<.5?4*v*v*v:1-Math.pow(-2*v+2,3)/2},back=(v,c=1.7)=>{v=clamp(v);return 1+(c+1)*Math.pow(v-1,3)+c*Math.pow(v-1,2)};
function rng(s){return function(){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const bottle=new Image();bottle.src=BOTTLE;const poster=new Image();poster.src=POSTER;
function M(s,w,fs){ctx.font=`${w} ${fs}px ${FF}`;const m=ctx.measureText(s);return{w:m.width,a:m.actualBoundingBoxAscent,d:m.actualBoundingBoxDescent}}
// segments: [[text,color],...] centered at (cx,cy) visually
function line(segs,cx,cy,fs,w=900,al=1,sc=1){ctx.save();ctx.globalAlpha*=al;ctx.translate(cx,cy);ctx.scale(sc,sc);ctx.font=`${w} ${fs}px ${FF}`;ctx.textAlign='left';
 const full=segs.map(s=>s[0]).join(''),m=M(full,w,fs);let x=-m.w/2;const by=(m.a-m.d)/2;
 for(const [s,c] of segs){ctx.fillStyle=c;ctx.fillText(s,x,by);x+=M(s,w,fs).w}ctx.restore();return m}
function rr(x,y,w,h,r){ctx.beginPath();ctx.moveTo(x+r,y);ctx.arcTo(x+w,y,x+w,y+h,r);ctx.arcTo(x+w,y+h,x,y+h,r);ctx.arcTo(x,y+h,x,y,r);ctx.arcTo(x,y,x+w,y,r);ctx.closePath()}
function strip(txt,cx,cy,fs,k=1,col='#141414',bg=YE){const m=M(txt,900,fs),pw=m.w+fs*.7,ph=(m.a+m.d)+fs*.5;ctx.save();ctx.fillStyle=bg;ctx.fillRect(cx-pw/2,cy-ph/2,pw*eout(k),ph);
 ctx.beginPath();ctx.rect(cx-pw/2,cy-ph/2,pw*eout(k),ph);ctx.clip();line([[txt,col]],cx,cy,fs);ctx.restore()}
const R0=rng(3),STARS=Array.from({length:90},()=>({x:R0()*W,y:R0()*H,r:.6+R0()*2,p:R0()*7}));
function bg(t){const g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,'#0A0A0C');g.addColorStop(.55,'#2A0A16');g.addColorStop(1,'#4A0F24');ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
 for(const s of STARS){ctx.globalAlpha=.25+.35*(.5+.5*Math.sin(t*2+s.p));ctx.fillStyle='#fff';ctx.beginPath();ctx.arc(s.x,s.y,s.r,0,7);ctx.fill()}ctx.globalAlpha=1}
function disc(){ctx.fillStyle='rgba(255,246,230,.82)';ctx.font=`500 27px ${FF}`;ctx.textAlign='center';ctx.fillText('※ PM 사업자로서 직접 먹고 경험을 나눠요. 소비가 연결되면 시스템소득을 받아요.',W/2,205)}
function moon(x,y,r,al=1){ctx.save();ctx.globalAlpha=al;const g=ctx.createRadialGradient(x,y,r*.2,x,y,r*2.4);g.addColorStop(0,'rgba(255,240,210,.35)');g.addColorStop(1,'rgba(255,240,210,0)');ctx.fillStyle=g;ctx.fillRect(x-r*2.5,y-r*2.5,r*5,r*5);
 ctx.beginPath();ctx.arc(x,y,r,0,7);ctx.fillStyle='#FFF1D0';ctx.fill();ctx.globalCompositeOperation='destination-out';ctx.restore();
 ctx.save();ctx.globalAlpha=al;ctx.beginPath();ctx.arc(x+r*.42,y-r*.25,r*.88,0,7);ctx.fillStyle='#1A0910';ctx.globalCompositeOperation='source-over';ctx.restore()}
const CRC={};function crescent(x,y,r,al=1){let c=CRC[r];if(!c){c=document.createElement('canvas');c.width=c.height=Math.ceil(r*6);const g=c.getContext('2d'),o=r*3;
 const gl=g.createRadialGradient(o,o,r*.3,o,o,r*2.8);gl.addColorStop(0,'rgba(255,236,190,.30)');gl.addColorStop(1,'rgba(255,236,190,0)');g.fillStyle=gl;g.fillRect(0,0,c.width,c.height);
 const m=document.createElement('canvas');m.width=m.height=c.width;const h=m.getContext('2d');h.beginPath();h.arc(o,o,r,0,TAU);h.fillStyle='#FFEFC6';h.fill();h.globalCompositeOperation='destination-out';h.beginPath();h.arc(o+r*.45,o-r*.32,r*.86,0,TAU);h.fill();
 g.drawImage(m,0,0);CRC[r]=c}ctx.save();ctx.globalAlpha=al;ctx.drawImage(c,x-r*3,y-r*3);ctx.restore()}
function drawBottle(cx,cy,h,rot=0,al=1,glow=0){if(!bottle.complete)return;const w=h*bottle.width/bottle.height;ctx.save();ctx.globalAlpha=al;ctx.translate(cx,cy);ctx.rotate(rot);
 if(glow>0){const g=ctx.createRadialGradient(0,0,h*.1,0,0,h*.75);g.addColorStop(0,`rgba(120,170,255,${.35*glow})`);g.addColorStop(1,'rgba(120,170,255,0)');ctx.fillStyle=g;ctx.fillRect(-h,-h,2*h,2*h)}
 ctx.shadowColor='rgba(0,0,0,.5)';ctx.shadowBlur=40;ctx.shadowOffsetY=20;ctx.drawImage(bottle,-w/2,-h/2,w,h);ctx.restore()}
// herbs
function hop(x,y,s,rot){ctx.save();ctx.translate(x,y);ctx.rotate(rot);ctx.scale(s,s);for(let r=0;r<6;r++){const yy=-60+r*22,n=r<1?1:r<5?3:2,ww=r<1?26:r<5?48:34;for(let i=0;i<n;i++){const xx=(i-(n-1)/2)*ww*.6;ctx.beginPath();ctx.moveTo(xx,yy-18);ctx.quadraticCurveTo(xx+ww*.45,yy,xx,yy+20);ctx.quadraticCurveTo(xx-ww*.45,yy,xx,yy-18);
 const g=ctx.createLinearGradient(0,yy-18,0,yy+20);g.addColorStop(0,'#C8F07A');g.addColorStop(1,'#6FB52E');ctx.fillStyle=g;ctx.fill();ctx.strokeStyle='#4E8A1F';ctx.lineWidth=2;ctx.stroke()}}
 ctx.strokeStyle='#4E8A1F';ctx.lineWidth=5;ctx.beginPath();ctx.moveTo(0,-78);ctx.quadraticCurveTo(10,-100,25,-108);ctx.stroke();ctx.restore()}
function daisy(x,y,s,rot,pc='#FFFFFF',cc='#F5B41E',n=16){ctx.save();ctx.translate(x,y);ctx.rotate(rot);ctx.scale(s,s);for(let i=0;i<n;i++){ctx.save();ctx.rotate(i/n*TAU);ctx.beginPath();ctx.ellipse(0,-42,11,30,0,0,7);ctx.fillStyle=pc;ctx.fill();ctx.strokeStyle='rgba(0,0,0,.08)';ctx.stroke();ctx.restore()}
 ctx.beginPath();ctx.arc(0,0,20,0,7);ctx.fillStyle=cc;ctx.fill();ctx.restore()}
function passion(x,y,s,rot){ctx.save();ctx.translate(x,y);ctx.rotate(rot);ctx.scale(s,s);for(let i=0;i<10;i++){ctx.save();ctx.rotate(i/10*TAU);ctx.beginPath();ctx.ellipse(0,-50,16,40,0,0,7);ctx.fillStyle='#F4F1FF';ctx.fill();ctx.restore()}
 for(let i=0;i<48;i++){ctx.save();ctx.rotate(i/48*TAU);const g=ctx.createLinearGradient(0,0,0,-46);g.addColorStop(0,'#3B1C6E');g.addColorStop(.5,'#FFFFFF');g.addColorStop(1,'#7A4FD0');ctx.strokeStyle=g;ctx.lineWidth=3;ctx.beginPath();ctx.moveTo(0,-12);ctx.lineTo(0,-46);ctx.stroke();ctx.restore()}
 ctx.beginPath();ctx.arc(0,0,14,0,7);ctx.fillStyle='#9DBF3A';ctx.fill();for(let i=0;i<5;i++){ctx.save();ctx.rotate(i/5*TAU);ctx.fillStyle='#E9C46A';ctx.fillRect(-4,-30,8,18);ctx.restore()}ctx.restore()}
function orange(x,y,s,rot){ctx.save();ctx.translate(x,y);ctx.rotate(rot);ctx.scale(s,s);ctx.beginPath();ctx.arc(0,0,62,0,7);ctx.fillStyle='#F28C1A';ctx.fill();ctx.beginPath();ctx.arc(0,0,54,0,7);ctx.fillStyle='#FFF0D0';ctx.fill();
 for(let i=0;i<10;i++){ctx.beginPath();ctx.moveTo(0,0);ctx.arc(0,0,49,i/10*TAU+.05,(i+1)/10*TAU-.05);ctx.closePath();const g=ctx.createRadialGradient(0,0,5,0,0,49);g.addColorStop(0,'#FFC56B');g.addColorStop(1,'#FF9A1F');ctx.fillStyle=g;ctx.fill()}ctx.restore()}
// split flap tile
function flap(cx,cy,tw,th,cur,nxt,p,acc){const hh=th/2;ctx.save();ctx.translate(cx,cy);
 const tile=(ch,top,sy)=>{ctx.save();ctx.beginPath();ctx.rect(-tw/2,top?-hh:0,tw,hh);ctx.clip();ctx.translate(0,0);ctx.scale(1,sy);rr(-tw/2,-hh,tw,th,18);ctx.fillStyle=top?'#1E1E22':'#17171A';ctx.fill();line([[ch,acc||IV]],0,0,th*.62);ctx.restore()};
 tile(nxt,true,1);tile(cur,false,1);const c=Math.cos(Math.PI*p);if(c>0)tile(cur,true,c);else tile(nxt,false,-c);
 ctx.fillStyle='#000';ctx.fillRect(-tw/2,-2,tw,4);ctx.restore()}
// scenes
const SC=[[0,2],[2,4.6],[4.6,7.1],[7.1,10],[10,12.8],[12.8,15.4],[15.4,18],[18,21],[21,24.5]];
const DUR=24.5;
const NUT=[['생강','추출물'],['유산균','성분'],['B1','비타민'],['B6','비타민']];
const PR=rng(9),PT=Array.from({length:220},()=>({a:PR()*TAU,r:250+PR()*600,s:2+PR()*4,d:PR()*.4,c:PR()<.5?'#9CC8FF':'#FFFFFF'}));
function draw(T){bg(T);const sc=SC.findIndex(s=>T>=s[0]&&T<s[1]),t=T-(SC[sc]||SC[8])[0];
 if(sc===0){crescent(860,1100,110);drawBottle(540,1390,640,-.08,1,.6);
  const by=720;ctx.fillStyle='rgba(120,20,52,.62)';rr(50,by-210,980,420,44);ctx.fill();line([['누우면 오히려',IV]],540,by-90,128);line([['눈이 ',IV],['말똥말똥',PK],['한 밤',IV]],540,by+92,112)}
 else if(sc===1){line([['양 세다 보면',IV]],540,560,104,900,eout(t/.2),.9+.1*back(t/.3));
  const A=['2','3',':','0','0'],B=['0','2',':','0','0'],tw=168,th=250,gap=18;const xs=[-2,-1,0,1,2].map(i=>540+i*(tw+gap)-(i==0?0:0));
  for(let i=0;i<5;i++){if(i===2){line([[':',GD]],xs[i],1000,150);continue}const p=clamp((t-.55-i*.12)/.35),sw=A[i]!==B[i];flap(xs[i],1000,tw,th,A[i],sw?B[i]:A[i],sw?p:1,i<2?GD:IV)}
  if(t>1.55)line([['벌써 ',IV],['새벽 2시',RD]],540,1400,120,900,1,back((t-1.55)/.3));}
 else if(sc===2){crescent(560,1230,300,.9*eout(t/.4));drawBottle(540,1260+30*(1-eout(t/.5))+Math.sin(T*2)*8,860,0,eout(t/.3),1);
  strip('곧 출시',540,470,70,clamp(t/.3),'#141414',YE);if(t>.35)line([['핏라인 ',IV],['수면 부스터',PK]],540,620,112,900,1,back((t-.35)/.35))}
 else if(sc===3){drawBottle(540,1190,760,.06*Math.sin(T*1.5),1,.5);
  line([['멜라토닌 ',IV],['무첨가',PK]],540,520,120,900,1,back(t/.35));if(t>.9){strip('식물성 천연 원료',540,690,92,clamp((t-.9)/.35),'#141414',GR)}
  if(t>1.8)line([['몸과 마음의 밸런스',IV]],540,1650,62,800,eout((t-1.8)/.3))}
 else if(sc===4){const cx=540,cy=1120;line([['자연 유래 ',IV],['허브',GR]],540,480,118,900,1,back(t/.35));
  const it=[hop,passion,daisy,orange];const items=it.map((f,i)=>{const a=T*1.4+i*TAU/4,z=Math.sin(a);return{f,x:cx+Math.cos(a)*380,y:cy+z*170,z,s:1.7+.45*z}});
  items.filter(o=>o.z<0).forEach(o=>o.f(o.x,o.y,o.s*eout(t/.4),T));drawBottle(cx,cy,760,0,1,.6);items.filter(o=>o.z>=0).forEach(o=>o.f(o.x,o.y,o.s*eout(t/.4),T));
  if(t>.6)line([['홉 · 패션플라워 · 카모마일',IV]],540,640,62,700,eout((t-.6)/.3));if(t>1.3)strip('+ 바닐라·오렌지 향',540,1600,62,clamp((t-1.3)/.3),'#141414',YE)}
 else if(sc===5){line([['함께 담은 ',IV],['성분',PK]],540,480,118,900,1,back(t/.35));drawBottle(540,1040,560,0,.3,.3);
  NUT.forEach((n,i)=>{const col=i%2?0:1,row=i<2?0:1,x=300+(i%2)*480,y=820+row*420,k=back(clamp((t-.3-i*.28)/.4),2.2);if(k<=0)return;
   ctx.save();ctx.translate(x,y);ctx.scale(k,k);ctx.beginPath();ctx.arc(0,0,170,0,7);const g=ctx.createRadialGradient(-50,-60,20,0,0,170);g.addColorStop(0,['#FFB3CB','#B9F5CF','#FFE89A','#FFE89A'][i]);g.addColorStop(1,['#E0457A','#2FAE63','#D9A21C','#D9A21C'][i]);ctx.fillStyle=g;ctx.fill();
   ctx.lineWidth=8;ctx.strokeStyle='rgba(255,255,255,.7)';ctx.stroke();line([[n[0],'#1A0910']],0,-22,n[0].length>2?74:96);line([[n[1],'#3A1A22']],0,62,44,800);ctx.restore()})}
 else if(sc===6){const cx=540,cy=1130,k=eio(t/1.4);for(const p of PT){const kk=eio((t-p.d)/1.3),r=p.r*(1-kk)+40*kk,x=cx+Math.cos(p.a+t*.8)*r,y=cy+Math.sin(p.a+t*.8)*r*1.2;ctx.globalAlpha=.4+.6*kk;ctx.fillStyle=p.c;ctx.beginPath();ctx.arc(x,y,p.s,0,7);ctx.fill()}ctx.globalAlpha=1;
  drawBottle(cx,cy+130,760,0,1,k*1.2);line([['NTC® · microSolve+',GD]],540,500,92,900,1,back(t/.35));if(t>.5)line([['세포 수준까지',IV]],540,650,100,900,eout((t-.5)/.3));if(t>.8)line([['영양소 전달',PK]],540,775,100,900,1,back((t-.8)/.3))}
 else if(sc===7){line([['사용법은 ',IV],['딱 3단계',PK]],540,470,112,900,1,back(t/.35));
  const st=[['1','흔들고'],['2','입안에 칙칙칙, 3번'],['3','자기 30~60분 전']];st.forEach((s,i)=>{const k=eout(clamp((t-.35-i*.55)/.35));if(k<=0)return;const y=720+i*300,x=540+(1-k)*700;
   ctx.save();ctx.globalAlpha=k;ctx.fillStyle='rgba(255,246,230,.1)';rr(x-460,y-115,920,230,36);ctx.fill();ctx.strokeStyle='rgba(233,196,106,.6)';ctx.lineWidth=3;ctx.stroke();
   ctx.beginPath();ctx.arc(x-345,y,72,0,7);ctx.fillStyle=GD;ctx.fill();line([[s[0],'#1A0910']],x-345,y,88);ctx.textAlign='left';ctx.restore();
   ctx.save();ctx.globalAlpha=k;const m=M(s[1],900,64);ctx.fillStyle=IV;ctx.font=`900 64px ${FF}`;ctx.textAlign='left';ctx.fillText(s[1],x-240,y+(m.a-m.d)/2);ctx.restore()});
}
 else{const k=eout(t/.5);if(poster.complete){const pw=1080,ph=pw*poster.height/poster.width,py=800;ctx.save();ctx.globalAlpha=k;ctx.drawImage(poster,0,py,pw,ph);
   const g=ctx.createLinearGradient(0,py,0,py+180);g.addColorStop(0,'#1F0911');g.addColorStop(1,'rgba(31,9,17,0)');ctx.fillStyle=g;ctx.fillRect(0,py-2,W,182);const g2=ctx.createLinearGradient(0,py+ph-220,0,py+ph);g2.addColorStop(0,'rgba(60,14,34,0)');g2.addColorStop(1,'#3E0E20');ctx.fillStyle=g2;ctx.fillRect(0,py+ph-220,W,222);ctx.restore()}
  line([['가방에 쏙,',IV]],540,450,96,900,1,back(t/.3));line([['오늘 밤은',IV]],540,570,96,900,eout((t-.3)/.3));if(t>.75)strip('칙칙칙, 세 번만',540,700,100,clamp((t-.75)/.4),'#141414',YE);
  if(t>1.5){const kk=back((t-1.5)/.4,2);ctx.save();ctx.translate(540,1640);ctx.scale(kk,kk);rr(-410,-62,820,124,62);ctx.fillStyle=PK;ctx.fill();line([["출시 알림은 댓글에 '수면'",'#FFFFFF']],0,0,52);ctx.restore()}}
 disc()}
window.__draw=draw;window.__ready=()=>bottle.complete&&poster.complete;
