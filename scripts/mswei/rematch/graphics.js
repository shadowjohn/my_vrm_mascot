import {gate,arc,clamp,ease,R} from './caststage.js'
const {PI,abs,sin,cos,max,min,floor}=Math
const ink='#131031',pink='#f42b63',aqua='#6cf4ff',gold='#ffe067',cream='#fff7db'
const random=i=>{let n=sin(i*1947.54+12.14)*9435.805;return n-floor(n)}
export function graphic(p){
 const vignette=p.createRadialGradient(960,500,300,960,500,1140)
 vignette.addColorStop(0,'#04022200');vignette.addColorStop(.73,'#12043024');vignette.addColorStop(1,'#11001f83')
 const panel=(x,y,w,h,c,s=.22)=>{
  p.beginPath();p.moveTo(x+h*s,y);p.lineTo(x+w+h*s,y);p.lineTo(x+w,y+h);p.lineTo(x,y+h);p.closePath()
  p.fillStyle=c;p.fill()
 }
 const font=(s,strong=true)=>p.font=(strong?'1000 ':'bold ')+s+'px "Arial Black","Microsoft JhengHei","Microsoft YaHei",sans-serif'
 const lettering=(str,x,y,size,c=cream,outline=0,border=ink,align='left')=>{
   font(size)
   p.textAlign=align;p.textBaseline='middle';p.lineJoin='round'
   if(outline){p.strokeStyle=border;p.lineWidth=outline;p.strokeText(str,x,y)}
   p.fillStyle=c;p.fillText(str,x,y)
 }
 const tri=(x,y,b,h,c)=>{
  p.fillStyle=c;p.beginPath();p.moveTo(x,y);p.lineTo(x+h,y-b);p.lineTo(x+h*.81,y+b);p.fill()
 }
 function flash(k,c='#fff'){
  if(k<=0)return
  p.save();p.globalAlpha=clamp(k)
  p.fillStyle=c;p.fillRect(0,0,1920,1080)
  p.restore()
 }
 function title(t){
  const k=ease(.24,.56,t),f=ease(1.80,1.99,t)
  if(!k)return
  p.save();p.globalAlpha=k*(1-f)
  p.translate(94-1180*(1-k)-420*f,765+19*sin(t*2));p.rotate(-6*R)
  p.transform(1,0,-.17,1,0,0)
  for(let i=0;i<10;i++)panel(-90-random(i)*90,25+random(i+24)*208,720+random(i+31)*350,4+random(36+i)*11,i%2?pink:ink,1.2)
  panel(-120,36,1048,189,ink,.5)
  panel(-34,213,818,14,pink,1)
  panel(804,212,40,14,cream,1);panel(857,212,20,14,aqua,1)
  panel(-17,-21,446,61,gold,.4)
  lettering('3WA  /  天 台 再 戰',16,12,36,ink)
  lettering('魏小姐',4,142,155,pink,16,ink)
  lettering('魏小姐',-3,132,155,cream,5,cream)
  lettering('1',494,131,194,gold,13,ink)
  lettering('V',630,155,119,pink,8,ink)
  lettering('9',725,112,228,gold,17,ink)
  p.restore()
 }
 function badge(t,r){
  if(!r)return
  const boss=r.index===8,q=t-r.start,d=boss?2.96:2.14
  if(q>=d)return
  p.save()
  const k=gate(0,.145,d-.18,d,q)
  p.translate(78-(1-k)*666,79)
  p.rotate(-3.8*R)
  const base=boss?gold:aqua
  const length=r.title.length*68
  panel(-15,6,162+length,103,pink)
  panel(0,-4,158+length,103,ink)
  panel(-6,-4,104,103,base)
  lettering('0'+(r.index+1),56,52,56,ink,0,ink,'center')
  lettering(r.title,127,49,65,cream,2,cream)
  panel(174+length,-4,14,103,base)
  panel(198+length,-4,6,103,cream)
  panel(80,103,r.nick.length*35+53,50,pink)
  lettering(r.nick,108,130,34,'#fff',1,'#fff')
  p.restore()
 }
 function line(t,a,b,who,what,accent=gold){
   if(t<a||t>=b)return
   const k=gate(a,a+.11,b-.084,b,t)
   p.save()
   font(57)
   const m=p.measureText(what).width
   font(41)
   const n=p.measureText(who).width
   p.translate(960-(n+m+121)/2,887+68*(1-k))
   p.globalAlpha=k
   panel(7,25,m+n+136,105,ink,.24)
   panel(3,127,m+n+134,5,accent,.9)
   panel(-14,16,n+59,95,accent)
   lettering(who,26,68,41,ink,1.5,ink)
   lettering(what,n+78,81,57,'#fff',1.45,'#fff')
   p.restore()
 }
 function spark({e,age,x,y}){
  let boss=e.t===55,ice=e.what==='stop'||e.what==='clash',big=e.what!=='block',hot=e.w&&!ice
  let d=age/(big?.451:.28),k=clamp(d)
  if(k>=1)return
  let primary=hot?'#ff7632':'#38cdff',c=hot?gold:aqua
  let radius=(boss?317:big?221:133)*(ice?1.12:1)
  p.save()
  p.translate(x,y)
  p.globalCompositeOperation='lighter'
  let g=p.createRadialGradient(0,0,1,0,0,radius)
  g.addColorStop(0,'#fff');g.addColorStop(.23,c+'99');g.addColorStop(.56,primary+'42');g.addColorStop(1,primary+'00')
  p.globalAlpha=(1-k)**3
  p.fillStyle=g;p.fillRect(-radius,-radius,radius*2,radius*2)
  p.globalAlpha=1-k
  p.fillStyle=cream
  let z=radius*(1-k)**3
  p.beginPath()
  for(let i=0;i<24;i++){
   let a=i*PI/12+e.t,b=z*(i%2?.08:i%6?.32:.72)
   p.lineTo(cos(a)*b,sin(a)*b)
  }
  p.fill()
  p.save();p.rotate(.56+e.t)
  p.scale(.57,1)
  for(let i=0;i<2;i++){
   p.strokeStyle=i?c:'#fff';p.lineWidth=(1-k)*(i?8:4)
   p.beginPath();p.arc(0,0,radius*(.28+1.1*(1-(1-k)**2)+i*.17),.39+i*PI,3.65+i*PI);p.stroke()
  }
  p.restore();p.globalCompositeOperation='source-over'
  for(let i=0;i<(big?28:14);i++){
   let rnd=random(234*i+e.t),sn=random(i+e.t)
   let a=rnd*6.283
   let dist=(.22+(.66+sn)*1.52*(1-(1-k)**2))*radius
   let size=(.15+.78*random(66-i))*(1-k)*radius*.83
   p.save()
   p.translate(cos(a)*dist,sin(a)*dist+k*k*112)
   p.rotate(a+.125*k)
   p.globalAlpha=(1-k)*.91
   tri(0,0,(big?7:4)*(1-k),size,primary)
   tri(0,0,(big?4:2)*(1-k),size*.87,i%3?cream:c)
   p.restore()
  }
  p.restore()
 }
 function speed(t,k,x=960,y=540){
  if(k<=.015)return
  p.save();p.translate(x,y)
  for(let i=0;i<94;i++){
   let a=random(i)*2*PI,b=1/(max(abs(cos(a))/1140,abs(sin(a))/690))
   p.save();p.rotate(a)
   let q=random(125+i+floor(t*24))
   p.globalAlpha=(.08+.57*q)*k
   tri(b*(.39+.48*q),0,1+random(i*.93)*6,b*.87,i%4?cream:aqua)
   p.restore()
  }
  p.restore()
 }
 function manga(t,a,b,x,y,word,c=gold){
  if(t<a||t>=b)return
  let k=gate(a,a+.052,b-.085,b,t)
  p.save()
  p.translate(x,y);p.rotate(-.153);p.transform(1,0,-.16,1,0,0)
  let size=.87+.13*k+.17*arc((t-a)/.18)
  p.scale(size,size);p.globalAlpha=k
  lettering(word,8,9,113,pink,21,ink,'center')
  lettering(word,0,0,113,c,8,ink,'center')
  p.restore()
 }
 function confetti(t){
  p.save()
  for(let i=0;i<118;i++){
   let a=random(i+99),x=random(202+i)*2060-50,y=(random(i+232)*1330+(t-58.3)*(156+a*388))%1330-120
   let s=8+10*random(i*44)
   p.save()
   p.globalAlpha=.89;p.translate(x+62*sin(4*t+i),y)
   p.rotate(i+t*(a*6+1));p.scale(1,.2+.8*abs(cos(5*t+i)))
   p.fillStyle=[aqua,pink,'#fff',gold,'#ff9750'][i%5]
   p.fillRect(0,0,s*.57,s);p.restore()
  }
  p.restore()
 }
 return (t,r,st)=>{
  p.fillStyle=vignette;p.fillRect(0,0,1920,1080)
  if(t<2)title(t)
  let burst=st.fx?.[0]
  speed(t,max((st.power||0)*.92,(st.blur||0)*.51),burst?.x,burst?.y)
  if(st.power>.92)flash(.10)
  for(let f of st.fx||[])spark(f)
  badge(t,r)
  line(t,2.075,3.94,'魏小姐','輸的請全場喝珍奶！')
  line(t,13.16,14.47,'二世','我們一起上！',aqua)
  line(t,16.11,17.43,'魏小姐','另一個呢？')
  line(t,17.58,18.68,'二世之一','在這邊！',aqua)
  manga(t,20.61,21.31,1480,333,'咦？！',aqua)
  line(t,26.58,27.68,'阿寶','換我來！',aqua)
  line(t,35.59,36.81,'羽山','瞧我的！',aqua)
  line(t,41.23,42.93,'大閔','妳這招，我看三次了。',aqua)
  line(t,42.98,43.97,'魏小姐','是嗎？')
  manga(t,45.57,45.96,774,187,'接住！',aqua)
  line(t,45.98,46.91,'大閔','第四次。',aqua)
  manga(t,47.92,48.48,1362,286,'反擊！',aqua)
  line(t,53.92,54.94,'魏小姐','這招呢？')
  manga(t,55.22,56.29,412,306,'收工！')
  line(t,56.85,58.28,'大閔','好啦，我請！',aqua)
  if(t>=58.66){
   confetti(min(t,59.4))
   p.save()
   p.translate(960,105);p.rotate(-.042)
   panel(-316,-57,618,102,ink)
   panel(-330,44,612,9,pink)
   lettering('十杯，謝謝！',0,0,76,gold,3,gold,'center')
   p.restore()
   if(t>=59.4){
    p.lineWidth=35;p.strokeStyle=cream;p.strokeRect(0,0,1920,1080)
   }
  }
  for(let n of [2,4.38,21.4,40.1,55,58.3,59.39])
   if(t>=n&&t<n+.21)flash((n===59.39?.95:n===55?.32:.48)*(1-ease(n,n+.153,t)))
 }
}
