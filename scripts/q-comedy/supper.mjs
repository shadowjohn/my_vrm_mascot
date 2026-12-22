import {T,V,PI,sin,cos,abs,at,group,box,flat,ball,rod,oval} from './stage.mjs'

function ring(p,c,r,y,w){
 const m=at(p,new T.Mesh(new T.TorusGeometry(r,w,10,56),new T.MeshStandardMaterial({color:c})),0,y)
 m.rotation.x=PI/2;return m
}
function cylinder(p,c,r,h,y,r2=r){
 return at(p,new T.Mesh(new T.CylinderGeometry(r,r2,h,64),new T.MeshStandardMaterial({color:c})),0,y)
}
export function supper(scene){
 const table=group(scene)
 oval(table,0,0,2.73,2.55,.63)
 cylinder(table,0x693329,.189,.65,.33)
 cylinder(table,0x903e28,.471,.098,.077,.48)
 cylinder(table,0x862a1b,1.043,.119,.589,1.013)
 cylinder(table,0xd18342,1.059,.064,.64)
 ring(table,0xffbc5f,1.044,.637,.022)
 ring(table,0x9f3f2e,1,.673,.005)
 ring(table,0xf6b150,.955,.673,.006)
 cylinder(table,0x873332,.59,.008,.676)
 ring(table,0xffd283,.56,.68,.008)
 for(let i=0;i<52;i++){
  const a=PI*i/26
  box(table,0xeaa457,.517*cos(a),.682,.517*sin(a),.017,.004,.027).rotation.y=.77-a
 }
 const g=group(table,0,.682)
 cylinder(g,0x263243,.301,.073,.041,.31)
 cylinder(g,0xf13216,.248,.038,.092)
 cylinder(g,0xc12f19,.372,.14,.152,.289)
 ring(g,0x70201f,.302,.1,.012)
 ring(g,0xeead67,.372,.227,.016)
 cylinder(g,0x5b2322,.357,.018,.22)
 for(const s of [-1,1]){
  box(g,0x461d1f,s*.409,.193,.002,.11,.035,.152,.017)
  box(g,0xe48d34,s*.441,.196,.002,.044,.047,.171,.019)
 }
 cylinder(g,0xec641f,.348,.013,.230)
 const melon=group(scene)
 ball(melon,0xffd89b,0,0,0,.097,.092,.097)
 for(let i=0;i<39;i++){
  const a=i*2.401,r=.095*Math.sqrt(1-(i/20-1)**2)
  ball(melon,i%3?0xc88144:0xffecb1,r*cos(a),(i/20-1)*.091,r*sin(a),.003+.003*(i%3))
 }
 const foodShadow=oval(g,0,0,.303,.25,.7,.239)
 const bubbles=[]
 for(let i=0;i<29;i++){
  const a=2.4*i,r=.30-.049*(i%3)
  const m=group(g,r*cos(a),.235,r*sin(a));m.rotation.y=a*1.4
  if(i%5===0){
   ball(m,0x87361f,0,.018,0,.065,.043,.056)
   for(let j=0;j<2;j++)box(m,0xffd69e,0,.06,0,.063,.003,.008).rotation.y=PI*j/2+.67
  }else if(i%5===1){
   box(m,0xffcc6c,0,.012,0,.072,.074,.102,.009).rotation.z=.21
   box(m,0xfff4b1,0,.045,0,.067,.011,.09,.006).rotation.z=.21
  }else if(i%5===2){
   for(let j=0;j<3;j++)ball(m,j%2?0x52a03d:0x9cd140,.026*j,.018,.013*j,.029,.052,.060).rotation.z=j*.4-1
  }else{
   ball(m,i%2?0xa41517:0xfa4220,0,.008,0,.018,.018,.073).rotation.y=a
  }
  bubbles.push(ball(g,0xffbc4d,.176*cos(a),.241,.166*sin(a),.012))
 }
 const steam=Array.from({length:13},()=>ball(g,flat(0xfff0d5,{transparent:true,opacity:.13,depthWrite:false}),0,0,0,.055))
 function simmer(t){
  foodShadow.visible=t<19.86
  steam.forEach((m,i)=>{
   const u=(t*.73+i/13)%1
   m.position.set(.211*cos(i*2.3)+.05*sin(6*u+i),.239+.423*u,.231*sin(i*2.3))
   m.scale.set(.042+.063*u,.077+.153*u,.04+.07*u)
   m.material.opacity=.133*sin(PI*u)
  })
  bubbles.forEach((m,i)=>{
   const u=(i*.258+t*2.18)%1
   m.position.y=.24+.018*sin(PI*u)
   m.scale.setScalar(.022*sin(PI*u))
  })
 }
 function setting(yaw){
  const seat=group(table);seat.rotation.y=yaw
  const bowl=group(seat,0,.676,-.791)
  cylinder(bowl,0x255385,.149,.125,.072,.076)
  ring(bowl,0xfff9dd,.123,.091,.007)
  ring(bowl,0xa5e9ee,.093,.037,.005)
  cylinder(bowl,0xffefd6,.143,.009,.134)
  ring(bowl,0xffecd6,.148,.14,.009)
  oval(seat,0,-.79,.49,.38,.71,.675)
  const cup=group(seat,.257,.679,-.868)
  cylinder(cup,0x4b939b,.052,.131,.067,.044)
  cylinder(cup,0x763a27,.046,.003,.132)
  ring(cup,0xffd498,.053,.13,.006)
  return bowl
 }
 return {table,melon,simmer,setting}
}
export function battlePlan(actor){
 const map=group(actor.root,0,.48,.28)
 const el=document.createElement('canvas')
 el.width=720;el.height=380
 const p=el.getContext('2d')
 p.fillStyle='#ffdfa2';p.fillRect(0,0,720,380)
 for(let j=0;j<2;j++){
  p.fillStyle=['#74c5cc','#8db06d'][j];p.beginPath()
  for(let x=-10;x<740;x+=6)p.lineTo(x,174+93*j+42*cos(x/81)+24*sin(x/37))
  p.lineTo(722,400);p.lineTo(-2,400);p.fill()
 }
 p.font='900 56px "Microsoft JhengHei"';p.fillStyle='#502023';p.fillText('搶丸作戰',38,75)
 p.strokeStyle='#b72024';p.lineWidth=10;p.setLineDash([18,14]);p.beginPath();p.moveTo(56,306);p.bezierCurveTo(491,341,128,120,579,102);p.stroke()
 p.setLineDash([]);p.beginPath();p.arc(598,109,63,0,7);p.stroke();p.font='bold 71px "Microsoft JhengHei"';p.fillText('丸',563,131)
 p.lineWidth=6;p.strokeStyle='#664534';p.strokeRect(10,10,700,360)
 const tex=new T.CanvasTexture(el);tex.colorSpace=T.SRGBColorSpace
 const plane=at(map,new T.Mesh(new T.PlaneGeometry(.52,.247),flat(0xffffff,{map:tex,side:T.DoubleSide})))
 for(const s of [-1,1])rod(map,0x783025,[s*.263,-.15,0],[s*.263,.15,0],.014)
 return map
}
export function sticks(scene,color){
 const pivot=group(scene)
 for(const side of [-1,1]){
  rod(pivot,0xe4a46b,[.016*side,0,-.18],[.007*side,0,.83],.015,.007)
  rod(pivot,color,[.016*side,0,-.18],[.014*side,0,.08],.017,.015)
  for(const z of [-.15,-.118])rod(pivot,0xffcc55,[.016*side,0,z],[.016*side,0,z+.012],.0178)
 }
 return {pivot,set(from,tip){
  pivot.position.copy(from)
  const dir=tip.clone().sub(from)
  pivot.scale.z=dir.length()/.83
  pivot.quaternion.setFromUnitVectors(V(0,0,1),dir.normalize())
 }}
}
export function fire(scene){
 const g=group(scene)
 // Three overlapping, tapered streams with a glowing base and falling sparks.
 const tips=Array.from({length:7},(_,j)=>{
  const color=[0xff4f0a,0xffc31d,0xff8220,0xff5010,0xff7900,0xffdc2c,0xfff571][j]
  const shape=new T.LatheGeometry([[.001,0],[.041,.067],[.082,.33],[.162,.57],[.155,.699],[.103,.84],[0,1]].map(a=>new T.Vector2(...a)),12)
  return at(g,new T.Mesh(shape,flat(color)))
 })
 const tongue=ball(g,flat(0xffd421),0,.065,0,.036,.102,.036)
 const sparks=Array.from({length:19},(_,j)=>ball(g,flat(j%2?0xffff98:0xff8711),0,0,0,.014))
 return function breathe(t,from,direction,intensity){
  g.visible=intensity>0
  if(!g.visible)return
  g.position.copy(from)
  g.quaternion.setFromUnitVectors(V(0,1,0),direction.normalize())
  g.scale.setScalar(intensity)
  tips.forEach((m,i)=>{
   const angle=2.4*i,mag=i===0?.04:.225+.052*sin(t*15+i)
   m.scale.set(i>4?.68:.9,1.12-i*.065+.072*sin(t*21+i),.87)
   m.rotation.set(mag*cos(angle),0,mag*sin(angle))
  })
  sparks.forEach((m,i)=>{
   const u=(t*2.6+i*.274)%1
   m.position.set(.43*u*sin(i*8),.061+u,.49*u*cos(i*8))
   m.scale.set(.015,.046,.016).multiplyScalar(sin(u*PI))
  })
 }
}
