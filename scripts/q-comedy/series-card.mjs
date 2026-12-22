import {ease,star} from './stage.mjs'

const credits={
 hotpot:['05','最後一顆貢丸','#ffad3c'],
 retouch:['08','阿寶的 AI 修圖','#72e7d4'],
 sign:['03','爸爸，簽個名','#ffbd4b']
}
export function drawCard(c,t,id){
 const [ep,name,color]=credits[id],enter=ease(t,.06,.44),leave=ease(t,2.67,3.15)
 if(t>=3.15)return
 c.save();c.translate(54-599*(1-enter+leave),64);c.rotate(-.031)
 c.globalAlpha=enter*(1-leave)
 function plate(x,y,w,h,r,paint){
  c.fillStyle=paint;c.beginPath();c.roundRect(x,y,w,h,r);c.fill()
 }
 const w=id==='retouch'?456:405
 plate(-6,0,w+12,140,18,'#331a3755')
 plate(-6,-9,w+12,140,18,'#fff3d2')
 plate(0,-3,w,128,14,'#22253e')
 plate(0,-3,w,49,[14,14,0,0],color)
 c.font='900 31px "Microsoft JhengHei",sans-serif';c.fillStyle='#171c37'
 c.fillText('大 閔 家 的 日 常',16,33)
 plate(w-114,4,102,36,8,'#22253e')
 c.fillStyle='white';c.font='900 26px Arial';c.fillText('EP '+ep,w-100,32)
 c.textAlign='center';c.fillStyle='#fff9df';c.font='900 56px "Microsoft JhengHei",sans-serif'
 c.fillText(name,w*.5,105)
 star(c,w+4,110,21,color,t*1.5);star(c,w+33,95,9,'#fff0b6')
 c.restore()
}
