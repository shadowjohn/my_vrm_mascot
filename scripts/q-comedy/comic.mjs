import {PI,sin,cos,abs,min,max,ease,B,span,glow,star,label,rays,wash} from './stage.mjs'
export function meter(c,t,x,y,k){
 const f=ease(t,7.22+.32*k,8.52+.32*k)
 const hue=f>.72?'#ff664e':'#63f8ce'
 const n=Math.ceil([8800,7500,6400,9999][k]*(1-f)**2)
 c.save();c.translate(x+4*sin(68*t)*f,y+5*cos(11*t+k))
 c.scale(.86+.14*ease(t,6.57,6.88),1)
 c.beginPath();c.roundRect(-116,-50,232,100,15);c.fillStyle='#15192df7';c.fill()
 c.strokeStyle=hue;c.lineWidth=4;c.stroke()
 label(c,n===0?'0':String(n),0,-12,54,hue,'#1f112f')
 c.fillStyle='#56293a';c.fillRect(-97,23,194,12);c.fillStyle=hue;c.fillRect(-97,23,max(4,194*(1-f)),12)
 c.fillStyle=hue;c.beginPath();c.moveTo(-12,52);c.lineTo(0,65);c.lineTo(12,52);c.fill()
 c.restore()
}
function glint(c,x,y,r){
 glow(c,x,y,r*2,'#ff2738',.83)
 c.save();c.translate(x,y);c.scale(5,.6)
 star(c,0,0,r,'#ff4851');star(c,0,0,r*.52,'#fffde7')
 c.restore()
}
export function menace(c,t,eyes){
 const stare=t>22,when=stare?22.48:9.75
 const u=ease(t,when,stare?23.4:11.8)
 const hit=B(t,stare?23.85:11.81,.19)
 wash(c,'#471028',.13*u)
 rays(c,800,414,.36+.52*u+.1*sin(40*t),'#ffddd3')
 for(let i=0;i<59;i++){
  const x=800+(i%2?1:-1)*(320+((i*71)%536)+21*sin(i+t*10))
  const y=930-((1000+i*113+(t-when)*(160+(i%7)*64))%1000)
  star(c,x,y,(9+i%13)*u,i%2?'#ff6849':'#ffcd4c',.31*sin(i))
 }
 const [x,y]=eyes
 const r=stare?ease(t,22.62,23.04):ease(t,10.57,11.66)
 glint(c,x,y,51*r+18*hit)
 if(!stare){
  c.save();c.translate(800+hit*12*sin(91*t),723);c.rotate(-.032)
  const count=Math.min(99999999,Math.ceil(8700+99991299*u**5))
  const col=u>.95?'#ffe848':'#fff7e4'
  glow(c,0,0,482,'#ff361d',u)
  label(c,'戰 鬥 力',0,-116,50,'#ffeba3','#3e0b22')
  label(c,count.toLocaleString('en-US'),0,4,96+52*u+35*hit,col,'#411125')
  if(t>11.8)label(c,'爆表！',483,-140,104,'#ff302d','#fff3a1',.24)
  c.restore()
 }else{
  c.save();c.translate(1154,143);c.rotate(.09*sin(t*16));c.scale(1+.12*cos(t*24),1)
  for(let i=0;i<4;i++){
   c.rotate(PI/2);c.lineCap='round'
   c.beginPath();c.moveTo(14,70);c.quadraticCurveTo(10,9,68,15)
   c.lineWidth=30;c.strokeStyle='#ffede3';c.stroke()
   c.lineWidth=18;c.strokeStyle='#ff3124';c.stroke()
  }
  c.restore()
 }
 wash(c,'#ffecb8',hit*.54)
}
export function wind(c,t,x,y){
 const v=ease(t,24.25,25.92)
 rays(c,x,y,.43*v,'#f1ffff')
 c.save();c.translate(x,y)
 c.scale(1,.27);c.lineCap='round'
 for(let i=0;i<8;i++){
  const a=t*11.4+i*2.47
  c.beginPath();c.arc(0,i*194-722,305+i%4*45,a,a+v*1.61)
  c.lineWidth=10+13*(i%3);c.strokeStyle=i%2?'#fffbe4b6':'#84fffdac';c.stroke()
 }
 c.restore()
 for(let i=0;i<5;i++){
  const a=t*4.4+2*PI*i/5
  star(c,x+cos(a)*204,y-252+41*sin(a),v*(28+7*sin(a)),'#ffed77',a)
 }
}
export function tag(c,t,k,where){
 const hue=['#ffcd57','#8bf1ff','#f7e4bf'][k],start=[13,15.4,17.9][k]
 const u=ease(t,start,start+.2)
 c.save();c.translate(224-547*(1-u),743);c.rotate(-.083)
 c.fillStyle='#222341';c.beginPath();c.roundRect(-154,-66,314,138,20);c.fill()
 label(c,['羽山','小黑','正偉'][k],0,-36,34,hue)
 label(c,['掃地！','洗碗！','擦窗！'][k],8,21,69,'#ffffff')
 c.restore()
 for(let j=0;j<5;j++){
  const a=j*1.257,r=117+27*sin(t*6+j)
  star(c,where[0]+r*cos(a),where[1]+r*sin(a),max(0,sin(t*14+j*2))*35,'#fff9cf',a)
 }
}
