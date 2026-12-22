import {T,V,PI,sin,cos,abs,max,min,ease,B,span,blink,at,group,box,flat,rod,ball,player,sides,oval,createStage,glow,star,wash,label,rays} from './stage.mjs'
import {makeLiving} from './living.mjs'

// A photographer, a family of four ... and an overenthusiastic eraser.
function lensCamera(p){
 const g=group(p.root)
 p.v.scene.traverse(m=>{if(m.isMesh&&m.name.startsWith('Camera'))m.visible=false})
 const dark=0x222436,metal=0xa5b4c7
 box(g,dark,0,0,0,.315,.19,.101,.016)
 box(g,metal,0,.067,0,.322,.045,.105,.009)
 box(g,0x151129,-.119,-.011,.05,.094,.142,.057,.021)
 box(g,0x514e63,0,.1,0,.108,.051,.081,.012)
 box(g,flat(0xdbf8f5),0,.104,.04,.077,.024,.008)
 for(const [r,d,color] of [[.092,.054,dark],[.083,.067,metal],[.079,.094,dark],[.075,.139,metal],[.069,.15,dark],[.058,.16,0x1c426c],[.039,.166,0x081532]]){
  rod(g,color,[.006,-.014,d-.02],[.006,-.014,d],r)
 }
 rod(g,dark,[-.098,.085,.013],[-.098,.102,.013],.021)
 ball(g,flat(0x8cdcf0),.027,.01,.17,.016,.016,.004)
 box(g,flat(0xff5642),.123,.063,.054,.018,.012,.003)
 return g
}

function clutter(scene){
 const mess=group(scene,-1.88,.427,-.091)
 for(let i=0;i<6;i++){
  const carton=group(mess,.048*sin(i),.055+i*.092,0)
  carton.rotation.y=i*.84
  box(carton,[0xd85843,0xffb748,0x507baf][i%3],0,0,0,.49,.091,.396,.014)
  box(carton,0xffedc7,0,.009,.194,.301,.047,.013,.003)
  box(carton,0xffedc7,0,.01,-.194,.29,.047,.013,.003)
  box(carton,0xffedc7,0,.026,0,.494,.019,.401)
 }
 const wrapper=group(mess,.202,.542,.016)
 wrapper.rotation.z=-.24
 rod(wrapper,0xff553c,[0,0,0],[0,.248,0],.103,.13)
 for(let i=0;i<7;i++)box(wrapper,0xffcb3c,.114*cos(i),.136,.114*sin(i),.022,.147,.022)
 rod(wrapper,0xfff3ce,[0,.234,0],[0,.26,0],.135)
 rod(wrapper,0x32a693,[0,.248,.01],[.05,.413,.01],.018)
 const bottles=group(scene,2.08,.023,.68)
 for(const [x,z,dy] of [[0,0,1],[-.16,.08,.82],[.145,.09,.72]]){
  const g=group(bottles,x,0,z)
  g.scale.y=dy
  const mat=new T.MeshPhongMaterial({color:0x45d8e9,shininess:50,specular:0xffffff,transparent:true,opacity:.76})
  rod(g,mat,[0,0,0],[0,.372,0],.086)
  rod(g,mat,[0,.36,0],[0,.464,0],.086,.041)
  rod(g,mat,[0,.46,0],[0,.528,0],.041)
  rod(g,0x277d9c,[0,.513,0],[0,.537,0],.049)
  rod(g,0x142d48,[0,.532,0],[0,.539,0],.033)
  rod(g,0xffffbe,[0,.133,0],[0,.278,0],.088)
  rod(g,0xf47632,[0,.162,0],[0,.249,0],.09)
  ball(g,flat(0xb2ffff),.038,.328,.073,.012,.033,.009)
 }
 oval(bottles,0,0,.92,.61,.58,.001)
 return {mess,bottles}
}

function makeTablet(scene){
 const g=group(scene)
 box(g,0x151634,0,0,0,.61,.373,.039,.018)
 box(g,0x7269a6,0,0,.008,.607,.37,.033,.016)
 box(g,0x9788cc,0,0,.019,.601,.363,.02,.01)
 for(let k=0;k<2;k++){
  const x=.206+.045*k
  ball(g,0x191936,x,.128,.032,.021,.021,.012)
  ball(g,flat(0x9dcdff),x+.006,.136,.044,.005)
 }
 const logo=group(g,0,0,.033)
 for(let i=0;i<4;i++){
  const ray=group(logo);ray.rotation.z=i*PI/2
  rod(ray,flat(0xfbecc8),[0,0,0],[0,.062,0],.022,.001)
 }
 ball(g,flat(0xfbecc8),.048,.041,.032,.012)
 return g
}

function reticle(c,x,y,size,color='#fafff6',thick=5){
 c.save();c.translate(x,y)
 c.strokeStyle=color;c.lineWidth=thick;c.lineCap='round'
 for(let j=0;j<4;j++){
  c.beginPath();c.moveTo(.61*size,size);c.lineTo(size,size);c.lineTo(size,size*.61)
  c.stroke();c.rotate(PI/2)
 }
 c.restore()
}
function panel(c,x,y,w,h,color,r=30){
 c.beginPath();c.roundRect(x,y,w,h,r);c.fillStyle=color;c.fill()
}
function magic(c,t,x,y,at,r){
 const u=t-at,m=ease(u,-.59,-.19)*(1-ease(u,-.065,.08))
 if(m>.01){
  c.save();c.globalAlpha=m
  reticle(c,x,y,r*(1+.34*(1-m)),'#f2ffff',9)
  reticle(c,x,y,r*(1+.34*(1-m)),'#68ffe8',5)
  c.strokeStyle='#92ffd9';c.lineWidth=4;c.setLineDash([19,12])
  c.beginPath();c.arc(x,y,r*.89,0,PI*2);c.stroke()
  const dy=sin(u*11)*r*.8
  glow(c,x,y+dy,r,'#64ffe9',.52)
  panel(c,x-r,y+dy,r*2,5,'#c3ffea',2)
  c.restore()
 }
 if(u>=-.05&&u<.96){
  const k=ease(u,-.05,.85)
  glow(c,x,y,r*2.3,'#fff47e',1-k)
  star(c,x,y,(1-k)**3*r,'#fffde8',k)
  for(let i=0;i<17;i++){
   const a=i*2.4,d=r*(.3+k)*(.78+.22*sin(i))
   star(c,x+cos(a)*d,y+sin(a)*d-32*k,(1-k)*(.172+.105*cos(i*7))*r,i%2?'#ffe345':'#ffffff',a+k)
  }
 }
}
function editor(c,t,photo,targets){
 c.drawImage(photo,0,0,1600,900)
 panel(c,0,-8,1600,106,'#232346',0)
 panel(c,0,799,1600,109,'#232346',0)
 star(c,79,50,24,'#85fae7',.2);star(c,104,31,11,'#ffe28b')
 label(c,'阿寶 AI 修圖',258,53,44,'#f9f7ff','')
 const count=[12.4,14.5,16.8].filter(s=>t>=s).length
 for(let j=0;j<3;j++)panel(c,679+84*j,45,68,11,j<count?'#81ffe4':'#565b8a',6)
 panel(c,1320,19,218,62,'#535286',25)
 label(c,'↶  復原',1429,53,39,'#fff6d8','')
 const col=count===3?'#ffdb78':'#89ffe5'
 for(let j=0;j<3;j++){
  const r=4+4*(1+sin(t*8+j*1.7))
  if(count<3){
   c.fillStyle=col;c.beginPath();c.arc(979+j*25,860,r,0,2*PI);c.fill()
  }else for(const s of [-1,1])star(c,800+(148+26*j)*s,846+sin(j*8)*14,r*1.6,col,.3)
 }
 label(c,count<3?'自動清除雜物':'清除完成',800,850,45,col,'')
 for(const [k,[x,y]] of targets.entries()){
  magic(c,t,x,y,[12.4,14.5,16.8][k],[133,108,181][k])
 }
 if(t>=17.69){
  const [x,y]=targets[2]
  label(c,'？',x+4*cos(t*20),y-108,107+13*sin(t*12),'#ffdd74','#261846',.13)
 }
}
export async function setup(width,height){
 const F=createStage(width,height),{scene,c,shoot,light,point,gl}=F
 const jaw=await(await fetch('/output/q-comedy/retouch-jaw.json')).json()
 const room=makeLiving(T,scene)
 room.tv.visible=false
 at(scene,new T.HemisphereLight(0xfff7ee,0xffdae5,1.43))
 const key=light(0xffe9cc,1.6,-3,5,3)
 light(0xace5ff,1.11,3,3,-4)
 const screenLight=at(scene,new T.PointLight(0xa2efff,0,1.4,1.7),0,.85,1.52)
 const cast=await Promise.all(['mswei','damin','second','second-one','zhengwei','abao'].map((id,i)=>player(id,scene,[1.41,1.34,1.27,1.22,1.42,1.42][i])))
 const [w,d,b,l,z,a]=cast
 const camera=lensCamera(z),tablet=makeTablet(scene)
 const {mess,bottles}=clutter(scene)
 const shades=cast.map(()=>oval(scene,0,0,1.14,.91,.57,.026))
 const head=(p,x=0,y=.126,q=.185)=>p.raw('head').localToWorld(V(x,y,q))
 function mark(){
  for(let i=0;i<cast.length;i++){
   const p=cast[i].root,s=shades[i]
   s.visible=p.visible&&i!==1
   s.position.set(p.position.x,.024,p.position.z)
  }
 }
 function family(t,reset){
  const grin=ease(t,2.49,3.97)
  w.pose(-1.08,0,.323,.215,.038,.012,-.13,-.006-.123*grin)
  w.face({happy:.53+.45*grin,blink:blink(t,1.12,3.57)})
  w.hand('right',-1,[-.33,-1,.2],[.32,-.51,.8])
  w.hand('left',1,[.69,-.63,.13],[.77,.23,.48])
  w.update(reset)
  d.pose(1.4,.541-d.hip*d.scale,.461,-.156,-.022,.019+.095*B(t,1.85,.5),.158,-.054+.135*grin)
  d.sit(t,.009+.066*B(t,.97,.66))
  d.face({happy:.58+.42*grin,blink:blink(t,.31,1.61,3.39)})
  d.hand('left',1,[1,-.41,.21],[.26,.47+.71*grin,.48],-.25)
  d.hand('right',-1,[-.15,-1,.31],[.18,-.29,.85])
  d.update(reset,'open')
  for(const [p,x,j] of [[b,-.35,0],[l,.398,1]]){
   const s=j?1:-1,u=t+.24*j
   const q=sin(u*10)
   p.pose(x,.012+.018*abs(q)*(1-grin),.735-.07*j,-.13*s,.046,-.06-.026*q,.067*s,.073*s+.052*q)
   p.hand(j?'left':'right',s,[s*.7,-.54,.26],[s*.47,.86,.52],-.05+.26*q)
   p.hand(j?'right':'left',-s,[-s*.32,-1,.28],[s*.19,-.19,.88])
   p.face({happy:.71+.29*grin,blink:blink(u,.79,2.13,3.53)})
   p.update(reset,'open')
  }
  mark()
 }
 function frame(){shoot([0,1.275,4.16],[.058,.732,.35],42.3)}
 // Bake each layer from the same lens and the same poses before the animation starts.
 const still=[]
 tablet.visible=z.root.visible=a.root.visible=false
 family(4.5,true)
 frame()
 const targets=[point(V(-1.86,.85,-.06)),point(V(2.09,.29,.68)),point(V(1.4,.795,.49))]
 for(let n=0;n<4;n++){
  mess.visible=n===0;bottles.visible=n<2;d.root.visible=n<3
  frame()
  const img=document.createElement('canvas');img.width=width;img.height=height
  img.getContext('2d').drawImage(gl.domElement,0,0);still.push(img)
 }
 const texture=new T.CanvasTexture(still[0]);texture.colorSpace=T.SRGBColorSpace
 const front=at(tablet,new T.Mesh(new T.PlaneGeometry(.574,.326),flat(0xffffff,{map:texture})),0,0,-.021)
 front.rotation.y=PI
 function step(t,reset){
  if(t>=11.7&&t<18.93)return
  const familyShot=t<5,photoGuy=t<3.22,cry=t>=27.5
  const pair=!familyShot&&!cry
  tablet.visible=a.root.visible=pair
  w.root.visible=!cry;d.root.visible=!pair
  room.chair.visible=room.chairShade.visible=!pair
  b.root.visible=l.root.visible=familyShot
  mess.visible=bottles.visible=familyShot
  z.root.visible=photoGuy
  screenLight.intensity=pair?.018:0
  key.color.set(cry?0xafd8ff:0xffe9cc)
  if(familyShot){
   if(photoGuy){
    const up=ease(t,1.66,2.91)
    z.pose(-.98,0,2.717,PI-.396,.083,.132-.077*up,.04,.064*sin(3*t))
    z.face({happy:1-.87*up,blink:blink(t,.94,2.21)})
    camera.position.set(0,.476+.151*up,.234+.057*up);camera.rotation.x=.064-.165*up
    for(const [n,s] of sides)z.reach(n,s,camera.localToWorld(V(.141*s,-.042,.012)),[s,-1,-.5],[-s,.2,.4])
    z.update(reset,'relaxed')
   }
   family(min(t,4.5),reset)
  }else if(cry){
   const q=ease(t,27.53,28.67),wiggle=cos(32*t)
   d.pose(1.4,.54-d.hip*d.scale+.012*wiggle,.47,-.06,-.043-.106*q,-.147*q+.089*wiggle,.091*sin(14*t),-.123*sin(9*t))
   d.sit(t,.08+.26*q)
   for(const [n,s] of sides)d.hand(n,s,[s*.91,-.66,.29],[s*.23,.55+q*.37+.23*wiggle,.61])
   d.face({brow:'browSurprise',blink:max(blink(t,27.77),q),mouth:q>.2?{aa:0.02,oh:.95-.082*wiggle}:{oh:.65}})
   d.update(reset,'fist',.72)
  }else{
   const shock=ease(t,18.89,19.49)
   const undo=span(t,20.41,23.86,.8)
   const catchHand=span(t,22.18,24.11,.44)
   const smug=ease(t,24.13,24.85)
   const nod=B(t,8.51,.51)+B(t,10.89,.49)
   const speaking=jaw.wei[Math.round(t*48)]||0
   const look=span(t,6.53,8.93,.49)+span(t,22.58,27.6,.39)
   const glance=span(t,6.12,8.76,.35)+span(t,22.83,27.58,.45)
   const button=B(t,11.16,.47)+undo
   const bounce=sin(t*31)*B(t,19.4,.64)
   tablet.position.set(.051,.665+.052*sin(t*3)*.23-button*.084,1.593)
   tablet.rotation.set(-.49-.068*nod-.39*button,.026*sin(t*2),-.04+.044*sin(t*4))
   if(texture.image!==still[shock?3:0]){
    texture.image=still[shock?3:0];texture.needsUpdate=true
   }
   a.pose(-.39,.017*bounce,1.232,.503,.128-.235*shock+.155*undo,
    .18-.194*glance+.152*undo+.19*nod,.234*glance-.093,-.074+shock*.117-.12*glance+.046*bounce)
   a.face({happy:shock?0:.75,blink:blink(t,5.37,7.51,9.36,10.89,19.97,22.84,24.09,25.64,26.83),
    x:.75*glance-.1,y:-.68+.63*glance,brow:shock?'browSurprise':'auto',mouth:shock?{oh:.83+.16*sin(t*7)}:null})
   const aim=tablet.localToWorld(V(-.063,.094,-.082))
   const wrist=aim.clone().add(V(-.132+.067*button,.104+.070*button+.043*catchHand+.21*B(t,21.54,.76),-.052))
   a.reach('left',1,wrist,[.96,-.1,-.35],[.17,-.92,.51],.06*shock+.94*button)
   a.hand('right',-1,[-.6,-1,.37],[.18,-.99+1.89*shock,.74])
   a.update(reset||B(t,18.946,.018)>0,button>.18?'point':'relaxed',.94)
   w.pose(.529,0,1.232,-.53,.063+.062*catchHand,.192-.211*look+.073*speaking-.083*smug,
    -.426*look,.092-.175*smug+.039*sin(t*3))
   w.face({happy:.47-.36*catchHand+.52*smug,x:-.82*look,y:-.65+.63*look,
    brow:smug>.17?'browLeft':catchHand>.51?'browFurrow':'auto',blink:blink(t,5.89,8.99,10.34,19.31,21.71,23.51,24.17,26.37),
    mouth:speaking>.026?{aa:speaking}:null})
   w.reach('left',1,tablet.localToWorld(V(.29,-.059,-.033)),[1,-1,-.4],[-.74,.23,.76])
   const stop=a.bone('leftHand').getWorldPosition(V()).add(V(.049,.015,-.024))
   w.reach('right',-1,tablet.localToWorld(V(.059,-.141,-.055)).lerp(stop,catchHand),[-1,-1,-.4],[-.8,.05,.39])
   w.update(reset)
  }
  mark()
 }
 function film(t){
  if(t<1.56){
   const u=ease(t,0,1.56)
   shoot([-.096+.218*u,1.51+.14*u,4.21],[.036,.873,.51],46-3*u,-.014)
  }else if(t<3.22){
   const u=ease(t,1.56,3.22)
   shoot([-.324,1.091,1.390+.145*u],[-.95,1.038-.036*u,2.658],40+.72*u,.033)
   if(t>2.58){
    const [x,y]=point(camera.localToWorld(V(.057,.095,.034)))
    star(c,x,y,57*B(t,2.91,.31),'#fffbd8',.3)
   }
  }else if(t<5){
   frame()
   const white=1-ease(t,4.50,4.84)
   if(t<4.5){
    for(const p of [w,d,b,l]){
     const [x,y]=point(head(p))
     reticle(c,x,y,98+42*(1-ease(t,3.22,3.72)),t<3.75?'#fffefa':'#86ff99',5)
    }
    label(c,'AF   4 / 4',176,77,36)
    label(c,'1 / 250     F 4.0     ISO 100',1238,827,34)
   }else wash(c,'#fffefa',white)
  }else if(t<11.7||t>=18.93&&t<27.5){
   if(t<8.99){
    const u=ease(t,5,8.99)
    shoot([-.38+.46*u,1.22,3.36-.294*u],[.056,.955,1.24],36-.45*u)
    wash(c,'#fff',.095*(1-ease(t,5,5.19)))
   }else if(t<11.7){
    const u=ease(t,8.99,11.7)
    shoot([.34-.194*u,1.327-.07*u,2.97-.1*u],[-.092,.956-.087*u,1.266],33,-.035)
    star(c,...point(tablet.position),64*B(t,11.28,.33),'#ffeeac',t*5)
   }else if(t<20.84){
    const u=ease(t,18.93,19.6)
    shoot([.095,1.117,2.681-.326*u],[-.321,1.086,1.302],33+.58*u,-.067)
    const [x,y]=point(head(a,-.288,.216,.047))
    label(c,'！',x,y+18*sin(t*18),136,'#ffdf56','#2e1245',-.27)
    rays(c,670,420,.58)
   }else if(t<23.58){
    const u=ease(t,21.91,22.85)
    shoot([.166-.107*u,1.292,3.02-.458*u],[.034,.941-.083*u,1.372],36-.8*u,-.02)
    c.save();c.translate(777,731);c.rotate(-.028)
    panel(c,-147,-47,294,91,'#fff6e3',29)
    c.fillStyle='#fff6e3'
    c.beginPath();c.moveTo(-56,-37);c.lineTo(-116,-73);c.lineTo(-111,-22);c.fill()
    panel(c,-141,-41,282,79,'#22244f',24)
    label(c,'↶  復原',0,1,50,'#f9efd4','');c.restore()
    const j=B(t,22.603,.32)
    if(j>.004){
     const [x,y]=point(a.bone('leftHand').getWorldPosition(V()))
     for(let i=0;i<8;i++)star(c,x+118*cos(i*.786),y+114*sin(i*.786),j*33,'#fff4b8',t+i)
     rays(c,x,y,j*.61)
    }
   }else{
    const u=ease(t,23.59,26.98)
    shoot([-.15+.28*u,1.19,2.776-.462*u],[.458,1.105,1.269],34-.61*u,.034)
    if(t>25.65){
     const [x,y]=point(head(w,.215,.143,.135))
     star(c,x,y,68*B(t,26.75,.4),'#fff286',.12)
    }
   }
   const words=t>=6.1&&t<10.95?'阿寶，把背景那些沒用的東西清掉。':t>=22.95&&t<24.05?'等一下！':t>=24.38&&t<26.87?'上一張比較好看。':''
   if(words)label(c,words,800,815,55,'#fff7d8','#20183a')
  }else if(t<18.93){
   const n=[12.4,14.5,16.8].filter(s=>t>=s).length
   editor(c,t,still[n],targets)
  }else{
   const u=ease(t,27.55,28.5)
   shoot([1.31,1.227,2.545-.762*u],[1.4,1.028,.487],35,-.033)
   wash(c,'#4342aa',.2*u)
   rays(c,802,440,.62*u)
   for(const [n,s] of sides){
    const [x,y]=point(head(d,s*.093,.093,.201))
    for(let j=0;j<45;j++){
     const f=((t-27.5)*1.85+j/45)%1
     c.fillStyle=j%9?'#6edcff':'#dffbff'
     c.beginPath();c.arc(x+s*f*653,y-171*sin(f*PI)+402*f*f,23*u*(1-f*.51)*(1+.19*sin(32*f+9*t))+.1,0,2*PI);c.fill()
    }
    label(c,'嗚',800+s*(503+26*sin(t*12)),322+53*cos(t*12),114*u+1,'#d9fbff','#30194a',s*.29)
   }
  }

 }
 return F.run(step,film)
}
