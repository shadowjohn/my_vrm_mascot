// Ten drinks, one for every contestant. Local unit is a metre, +Z faces camera.
import * as T from 'three'

const tau=2*Math.PI
let assets
function tex(w,h,draw) {
  const elem=document.createElement('canvas')
  elem.width=w;elem.height=h
  draw(elem.getContext('2d'),w,h)
  const map=new T.CanvasTexture(elem)
  map.anisotropy=4
  map.colorSpace=T.SRGBColorSpace
  return map
}
function gradient(c,w,h,colors) {
  const g=c.createLinearGradient(0,0,w,h)
  colors.forEach(([x,color])=>g.addColorStop(x,color))
  return g
}
function makeAssets() {
  let seed=2738
  const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
  const brew=tex(768,512,(c,w,h)=>{
    c.fillStyle=gradient(c,0,h,[[0,'#99562d'],[.064,'#fff5dc'],[.116,'#ffebc9'],[.244,'#f8d4a8'],[.594,'#eeb37e'],[.756,'#e89f62'],[.937,'#85401e'],[1,'#401825']])
    c.fillRect(0,0,w,h)
    // Brown sugar streaks inside the cup.
    for(let i=0;i<15;i++) {
      const x=i*52,y=255+rand()*143,d=8+12*rand()
      c.beginPath(); c.moveTo(x-d,447)
      c.bezierCurveTo(x+42,380,x-18,y+40,x+10,y)
      c.bezierCurveTo(x-8,y+75,x+44,361,x+d,447)
      c.fillStyle=gradient(c,0,h,[[0,'#ffedd050'],[.68,'#d4833242'],[.88,'#aa472396'],[1,'#873223bc']])
      c.fill()
    }
    for(let i=0;i<470;i++){
      c.beginPath();c.arc(rand()*w,34+rand()*117,.55+1.6*rand(),0,tau)
      c.fillStyle='#fff8e16b';c.fill()
    }
    for(let i=0;i<4;i++){
      const x=55+i*193
      c.fillStyle='#fffbdb45';c.fillRect(x,0,9,512)
      c.fillStyle='#fffef556';c.fillRect(x+15,7,2,474)
    }
  })
  const brand=tex(1024,192,(c,w,h)=>{
    c.fillStyle='#392334';c.fillRect(0,0,w,h)
    for(let j=0;j<4;j++) {
      c.fillStyle=j%2?'#ffc772':'#fff0c8'
      c.fillRect(0,[0,16,h-9,h-19][j],w,j%2?3:9)
    }
    for(let i=0;i<16;i++) {
      if(i>5&&i<11)continue
      c.save();c.translate(i*64,93);c.rotate(Math.PI/4)
      c.fillStyle=i%2?'#fbb462':'#fff5c9'
      c.fillRect(-9,-9,18,18);c.restore()
    }
    c.font='italic 900 120px Arial Black, Arial, sans-serif'
    c.textAlign='center';c.lineJoin='round';c.fillStyle='#fff5d5';c.lineWidth=2
    c.fillText('3WA',510,126,260);c.strokeStyle='#fff1d7';c.strokeText('3WA',510,126,260)
    c.strokeStyle='#f9a253';c.lineWidth=8;c.lineCap='round'
    c.beginPath();c.moveTo(457,144);c.quadraticCurveTo(523,165,583,136);c.stroke()
    for(const sign of [-1,1]){
      c.save();c.translate(511+sign*157,91);c.scale(.85,1.4);c.rotate(Math.PI/4)
      c.fillStyle='#ffa05c';c.fillRect(-16,-16,32,32);c.restore()
    }
  })
  const wood=tex(1536,1536,(c,w,h)=>{
    c.translate(w/2,h/2)
    const g=c.createRadialGradient(0,0,0,0,0,w/2)
    g.addColorStop(0,'#955442');g.addColorStop(.82,'#a9674b');g.addColorStop(1,'#783d37')
    c.fillStyle=g;c.fillRect(-w/2,-w/2,w,w)
    for(let j=0;j<1250;j++) {
      const x=rand()*w-925,y=rand()*h-768
      c.beginPath();c.moveTo(x,y)
      c.bezierCurveTo(x+157,y+rand()*21,x+266,y-12,x+300+rand()*280,y)
      c.strokeStyle=j%2?'#ffe6ae1e':'#49202b21';c.lineWidth=rand()*3;c.stroke()
    }
    for(let a of [695,719,753]){
      c.strokeStyle='#ecca86';c.lineWidth=a===719?7:2.5
      c.beginPath();c.arc(0,0,a,0,tau);c.stroke()
    }
    for(let j=0;j<72;j++){
      c.save();c.rotate(j*tau/72);c.translate(737,0);c.rotate(Math.PI/4)
      c.fillStyle='#ffda8c';c.fillRect(-4,-4,8,8);c.restore()
    }
  })
  const shadow=tex(128,128,(c,w,h)=>{
    const g=c.createRadialGradient(64,64,0,64,64,64)
    g.addColorStop(0,'#331b22ee');g.addColorStop(.55,'#331320bf');g.addColorStop(1,'#321c2b00')
    c.fillStyle=g;c.fillRect(0,0,w,h)
  })
  const cyl=(top,base,h,n=48,open=false)=>new T.CylinderGeometry(top,base,h,n,1,open,-Math.PI)
  const ring=(r,d)=>new T.TorusGeometry(r,d,8,56).rotateX(Math.PI/2)
  const disk=r=>new T.CircleGeometry(r,80).rotateX(-Math.PI/2)
  const geom={
    brew:cyl(.062,.045,.207,64,false),pearl:new T.SphereGeometry(.0088,12,9),
    bottom:ring(.045,.0027),lid:cyl(.067,.067,.009),lip:ring(.064,.0036),
    plastic:cyl(.064,.047,.211,64,true),seal:ring(.054,.00145),
    brand:cyl(.0597,.0544,.062,64,true),
    straw:cyl(.0098,.0098,.119,20,true),hole:cyl(.008,.008,.006,24),
    band:cyl(.0101,.0101,.004,24),tip:ring(.009,.00125),
    shade:new T.PlaneGeometry(.21,.175).rotateX(-Math.PI/2),sole:cyl(.0465,.045,.006),
    tray:cyl(.675,.664,.044,96),top:disk(.673),ridge:ring(.669,.006),
    base:cyl(.295,.31,.032,72),cap:cyl(.227,.193,.048),stem:cyl(.091,.11,.632),foot:ring(.285,.009),
  }
  const mats={
    satin:new T.MeshPhongMaterial({color:0xffffff,shininess:37,specular:0x70605b}),
    shell:new T.MeshPhongMaterial({color:0xfff9e0,transparent:true,side:T.FrontSide,depthWrite:false,opacity:.087,shininess:34,specular:0x9c8479}),
    pearls:new T.MeshPhongMaterial({color:0x230e1b,shininess:48,specular:0x634e46}),
    tea:new T.MeshLambertMaterial({map:brew}),
    ink:new T.MeshBasicMaterial({map:brand}),
    walnut:new T.MeshLambertMaterial({map:wood}),
    shadow:new T.MeshBasicMaterial({map:shadow,transparent:true,depthWrite:false}),
  }
  return {geom,mats}
}
function set(count) {
  const group=new T.Group(), roster=count===10
  group.name=roster?'After hours':'Bubble tea'
  const {geom,mats}=assets??=makeAssets()
  const batches=new Map()
  function add(name,x,y,z,color,mat='satin',tilt=0,yaw=0) {
    if(!batches.has(name))batches.set(name,{mat,items:[]})
    const m=new T.Matrix4().makeRotationFromEuler(new T.Euler(0,yaw,tilt,'YXZ'))
    m.setPosition(x,y,z)
    batches.get(name).items.push([m,color])
  }
  const brass=0xe4af5f,cream=0xffeecf,ebony=0x30203a
  if(roster){
    add('tray',0,.737,0,0x623644);add('top',0,.76,0,null,'walnut')
    for(const y of [.722,.752])add('ridge',0,y,0,brass)
    add('base',0,.024,0,ebony);add('foot',0,.044,0,brass)
    add('stem',0,.357,0,0x233653)
    for(const y of [.079,.682])add('cap',0,y,0,brass)
    add('base',0,.705,0,ebony)
  }
  const colors=[0xf67267,0x52c4bc,0xfbb442,0x9079ed,0xf88eae,0xf8a649,0x789af3,0xc34c69,0x42b89d,0xd98ee5]
  for(let i=0;i<count;i++){
    const j=i%5-2
    const x=roster?j*.201+(i<5?-.031:.031):0
    const y=roster?.76:0
    const z=roster?(i<5?.177:-.091)-j*j*.019:0
    const tint=colors[i]
    if(roster)add('shade',x+.013,y+.0007,z-.009,null,'shadow')
    add('sole',x,y+.003,z,0x9a5432)
    add('brew',x,y+.1085,z,null,'tea')
    add('plastic',x,y+.109,z,null,'shell')
    add('bottom',x,y+.004,z,0xc99b7c)
    for(let k=0;k<3;k++)for(let n=0;n<15;n++){
      const angle=(n+.51*k)*tau/15+i*.391
      if(k===2&&Math.cos(angle*3)<-.35)continue
      const r=.041+k*.00125
      add('pearl',x+Math.sin(angle)*r,y+.014+.0167*k+.0019*Math.sin(angle*5+i),z+Math.cos(angle)*r,null,'pearls')
    }
    add('brand',x,y+.118,z,null,'ink',0,-x*.24)
    add('lid',x,y+.215,z,tint)
    add('lip',x,y+.22,z,cream)
    add('seal',x,y+.2196,z,cream)
    const angle=(i%2?-.18:.18)+(i%3-1)*.053
    const sx=x+Math.sin(i+1)*.021,sz=z-.008
    function straw(name,offset,color) {
      add(name,sx-offset*Math.sin(angle),y+.218+offset*Math.cos(angle),sz,color,'satin',angle)
    }
    straw('straw',.056,tint);straw('tip',.115,cream);straw('hole',.111,0x31192b)
    straw('band',.093,cream);straw('band',.082,cream)
  }
  for(const [name,batch] of batches){
    const obj=new T.InstancedMesh(geom[name],mats[batch.mat],batch.items.length)
    obj.name=name
    batch.items.forEach(([matrix,color],i)=>{
      obj.setMatrixAt(i,matrix)
      if(color!=null)obj.setColorAt(i,new T.Color(color))
    })
    group.add(obj)
  }
  return group
}
export function tea(scene) {
  const group=set(10)
  group.visible=false
  scene.add(group)
  return group
}
export function singleTea(scene) {
  const group=set(1)
  scene.add(group)
  return group
}
