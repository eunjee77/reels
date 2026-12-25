const W=720,H=1280,cv=document.getElementById('cv'),ctx=cv.getContext('2d');
const KR='"Noto Sans CJK KR","Noto Sans CJK HK",sans-serif',IV='#FFF6E6',PK='#FF5C93',RD='#FF3B3B',GD='#E9C46A';
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),eout=v=>1-Math.pow(1-clamp(v),3),back=(v,c=1.8)=>{v=clamp(v);return 1+(c+1)*Math.pow(v-1,3)+c*Math.pow(v-1,2)};
function M(s,f){ctx.font=f;const m=ctx.measureText(s);return{w:m.width,a:m.actualBoundingBoxAscent,d:m.actualBoundingBoxDescent}}
function rr(x,y,w,h,r){ctx.beginPath();ctx.moveTo(x+r,y);ctx.arcTo(x+w,y,x+w,y+h,r);ctx.arcTo(x+w,y+h,x,y+h,r);ctx.arcTo(x,y+h,x,y,r);ctx.arcTo(x,y,x+w,y,r);ctx.closePath()}
function segs(S,cx,cy,font){const full=S.map(s=>s[0]).join(''),m=M(full,font);let x=cx-m.w/2;ctx.font=font;ctx.textAlign='left';for(const [s,c] of S){ctx.fillStyle=c;ctx.fillText(s,x,cy+(m.a-m.d)/2);x+=M(s,font).w}ctx.font=font;return m}
function hook(){const x=36,y=150,w=648,h=230;ctx.save();ctx.shadowColor='rgba(0,0,0,.45)';ctx.shadowBlur=24;const g=ctx.createLinearGradient(0,y,0,y+h);g.addColorStop(0,'rgba(12,8,10,.88)');g.addColorStop(1,'rgba(92,16,40,.88)');rr(x,y,w,h,30);ctx.fillStyle=g;ctx.fill();ctx.restore();
 rr(x,y,w,h,30);ctx.strokeStyle='rgba(233,196,106,.8)';ctx.lineWidth=3;ctx.stroke();
 segs([['아직도 ',IV],['커피로',PK]],360,y+72,`900 78px ${KR}`);segs([['아침을 버틴다면',IV]],360,y+162,`900 78px ${KR}`)}
function pill(txt,cx,cy,fs,k,bg='rgba(14,8,10,.85)',fg=IV,ball){if(k<=0)return;const f=`900 ${fs}px ${KR}`,m=M(txt,f),bw=ball?fs*1.25:0,pw=m.w+fs*1.1+bw,ph=fs*1.7;ctx.save();ctx.translate(cx,cy);const s=back(k);ctx.scale(s,s);
 ctx.shadowColor='rgba(0,0,0,.4)';ctx.shadowBlur=18;rr(-pw/2,-ph/2,pw,ph,ph/2);ctx.fillStyle=bg;ctx.fill();ctx.shadowBlur=0;ctx.strokeStyle='rgba(233,196,106,.85)';ctx.lineWidth=3;ctx.stroke();
 if(ball){const bx=-pw/2+ph/2;ctx.beginPath();ctx.arc(bx,0,ph/2-8,0,7);ctx.fillStyle=GD;ctx.fill();ctx.fillStyle='#1A0910';ctx.font=`900 ${fs*1.05}px ${KR}`;ctx.textAlign='center';const mb=M(ball,`900 ${fs*1.05}px ${KR}`);ctx.fillText(ball,bx,(mb.a-mb.d)/2)}
 ctx.fillStyle=fg;ctx.font=f;ctx.textAlign='center';ctx.fillText(txt,bw/2,(m.a-m.d)/2);ctx.restore()}
const fillC=document.createElement('canvas');fillC.width=W;fillC.height=300;
function liquid(t,cy){const f=`900 92px ${KR}`,txt='아침 한 잔 완성',m=M(txt,f),g=fillC.getContext('2d');g.clearRect(0,0,W,300);g.font=f;g.textAlign='center';const by=150+(m.a-m.d)/2;
 g.lineWidth=8;g.lineJoin='round';g.strokeStyle='rgba(255,246,230,.55)';g.lineWidth=3;g.strokeText(txt,W/2,by);g.fillStyle='rgba(255,246,230,.12)';g.fillText(txt,W/2,by);
 const tmp=document.createElement('canvas');tmp.width=W;tmp.height=300;const q=tmp.getContext('2d');q.font=f;q.textAlign='center';q.fillStyle='#fff';q.fillText(txt,W/2,by);q.globalCompositeOperation='source-in';
 const top=150-m.a,bot=150+m.d,lvl=bot-(bot-top+16)*eout(t/0.9);const gr=q.createLinearGradient(0,top,0,bot);gr.addColorStop(0,'#FFD36B');gr.addColorStop(1,'#FF8A1F');q.fillStyle=gr;q.beginPath();q.moveTo(0,300);
 for(let x=0;x<=W;x+=8)q.lineTo(x,lvl+Math.sin(x*.045+t*9)*7*(1-clamp((t-.9)/.3)));q.lineTo(W,300);q.closePath();q.fill();g.drawImage(tmp,0,0);
 const k=back(clamp(t/.3));ctx.save();ctx.translate(360,cy);ctx.scale(k,k);ctx.shadowColor='rgba(0,0,0,.45)';ctx.shadowBlur=24;const g2=ctx.createLinearGradient(0,-90,0,90);g2.addColorStop(0,'rgba(12,8,10,.9)');g2.addColorStop(1,'rgba(92,16,40,.9)');rr(-335,-90,670,180,34);ctx.fillStyle=g2;ctx.fill();ctx.shadowBlur=0;ctx.strokeStyle='rgba(233,196,106,.85)';ctx.lineWidth=3;ctx.stroke();ctx.drawImage(fillC,-360,-150);ctx.restore()}
function draw(T){ctx.clearRect(0,0,W,H);hook();
 const C1=6.27,C2=7.87,C3=8.7,END=11.12;
 if(T>=2.4&&T<C1)pill('파워칵테일',360,520,70,clamp((T-2.4)/.3));
 if(T>=C1&&T<C2)pill('한 포 톡',360,520,68,clamp((T-C1)/.3),undefined,undefined,'1');
 if(T>=C2&&T<C3)pill('물 붓고',360,520,68,clamp((T-C2)/.3),undefined,undefined,'2');
 if(T>=C3&&T<9.6)pill('휘휘 저으면 끝',360,520,68,clamp((T-C3)/.3),undefined,undefined,'3');
 if(T>=9.6)liquid(T-9.6,520);
 if(T>=10.3)pill('저장하고 내일 아침 따라 하기',360,1050,42,clamp((T-10.3)/.3),'#D62430','#FFFFFF')}
window.__draw=draw;
