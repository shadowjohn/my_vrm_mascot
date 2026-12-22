// Dad signs for his fans before anyone notices what they handed him.
import {T,V,PI,sin,cos,abs,max,min,lerp,ease,B,span,blink,at,group,box,ball,rod,flat,oval,player,sides,createStage,rays,wash,star,label,glow} from './stage.mjs'
import {makeLiving} from './living.mjs'

function card(parent,w,h,x,y,z,W,H,draw){
 const canvas=document.createElement('canvas')
 canvas.width=W;canvas.height=H
 const c=canvas.getContext('2d')
 draw(c)
 const map=new T.CanvasTexture(canvas)
 map.colorSpace=T.SRGBColorSpace;map.anisotropy=8
 const m=at(parent,new T.Mesh(new T.PlaneGeometry(w,h),flat(0xffffff,{map,transparent:true})),x,y,z)
 return {m,c,map}
}

function cheer(p,s,img){
 const color=s<0?'#ec4774':'#3893e8'
 const sign=group(p.root)
 rod(sign,0x80412b,[0,-.245,-.019],[0,0,-.019],.011)
 box(sign,color,0,0,0,.324,.392,.025,.02)
 card(sign,.307,.372,0,0,.013,384,466,c=>{
  c.fillStyle='#fff4cf';c.fillRect(0,0,384,466)
  c.fillStyle=color;c.fillRect(13,13,358,340)
  c.drawImage(img,20,20,344,326)
  label(c,s<0?'大閔最帥':'爸爸萬歲',192,403,74,'#fff',color)
  label(c,'♥',333,58,77,color,'#fff',.23)
 })
 const baton=group(p.root)
 rod(baton,0xeee7ca,[0,-.05,0],[0,.053,0],.017)
 rod(baton,flat(color),[0,.043,0],[0,.247,0],.026)
 ball(baton,flat(0xfff8cd),0,.248,0,.025)
 const band=group(p.raw('head'))
 at(band,new T.Mesh(new T.CylinderGeometry(.181,.183,.047,48,1,true),flat(color)),0,.175,-.008).scale.z=.923
 card(band,.153,.044,0,.176,.166,300,100,c=>{
  c.fillStyle=color;c.fillRect(0,0,300,100)
  label(c,'大閔 ♥',150,53,78,'white',null)
 })
 const badge=group(p.raw('chest'))
 box(badge,color,0,-.012,.117,.149,.083,.018,.009)
 card(badge,.146,.075,0,-.012,.127,286,146,c=>{
  label(c,'★ 粉絲團 ★',143,73,47,'white',null)
 })
 return {sign,baton}
}

function shades(p){
 const vrmGlasses=[]
 p.v.scene.traverse(m=>{if(m.isSkinnedMesh&&/DaminFrames|DaminRimLight/.test(m.name))vrmGlasses.push(m)})
 const halves=[-1,1].map(s=>{
  const g=group(p.raw('head'))
  box(g,0xf2a322,0,0,0,.172,.112,.024,.021)
  box(g,flat(0x1d1933),0,0,.008,.158,.098,.019,.019)
  box(g,0x151526,.085*s,0,-.093,.016,.021,.218,.007)
  box(g,0x19172d,-.091*s,.018,0,.025,.016,.02,.005)
  for(const [x,a] of [[-.03,.017],[-.006,.008]])box(g,flat(0x525277),x,0,.018,a,.088,.002,.001).rotation.z=-.5
  let edge=[0,.05,.02]
  const cracks=[[.021,.015,.02],[-.007,.003,.02],[.023,-.02,.02],[0,-.049,.02]]
  const lines=cracks.map(v=>{
   const r=rod(g,flat(0xbfffff),edge,v,.0025)
   edge=v;return r
  })
  return {g,s,lines}
 })
 return t=>{
  for(const m of vrmGlasses)m.visible=t<8.54
  const slide=ease(t,8.18,8.64),fall=ease(t,26.82,27.45)
  for(const {g,s,lines} of halves){
   g.visible=t>=8.18&&t<27.45
   g.position.set(s*(.093+.19*fall+.003*B(t,26.68,.17)),.128+.51*(1-slide)-.33*fall,.209+.09*(1-slide)+.121*fall)
   g.rotation.set(-.35*fall,-.122*s,s*(.19*(1-slide)-1.53*fall))
   lines.forEach((m,i)=>m.visible=t>=26.54+.038*i)
  }
 }
}

function desk(scene,img){
 const table=group(scene,1.4,.633,.953)
 box(table,0x935331,0,-.066,0,1.58,.116,.779,.048)
 box(table,0xffc067,0,-.025,0,1.582,.047,.785,.021)
 for(const x of [-.66,.66])for(const z of [-.261,.261])
  rod(table,0x7d4939,[x,-.633,z],[x,-.12,z],.041,.061)
 const pen=group(scene)
 rod(pen,0x1e213e,[0,.03,0],[0,.237,0],.017)
 rod(pen,0xf4bf32,[0,0,0],[0,.046,0],.002,.016)
 for(const y of [.068,.18,.226])rod(pen,0xffc32a,[0,y,0],[0,y+.013,0],.019)
 ball(pen,0xf3c64e,0,.238,0,.017)
 const papers=[0,1,2].map(i=>{
  const g=group(table)
  g.rotation.x=-PI/2
  const score=[18,26,12][i]
  const {c,map}=card(g,.413,.556,0,0,0,624,840,c=>{
   c.fillStyle='#fff8e0';c.fillRect(0,0,624,840)
   c.fillStyle='#263452';c.fillRect(18,18,588,113)
   label(c,'家長簽名',119,74,41,'#fff',null)
   c.fillStyle='#fff';c.fillRect(218,26,378,96)
   label(c,['數學','國語','自然'][i],312,236,120,'#243358',null)
   c.strokeStyle='#79869d';c.lineWidth=3;c.strokeRect(18,152,588,664)
   for(let j=0;j<7;j++)c.fillRect(38,327+j*68,540,3)
   c.fillStyle='#f6e8bf';c.fillRect(32,337,560,437)
   label(c,String(score),301,523,275,'#d72632',null,-.123)
   label(c,'分',489,625,73,'#d72632',null)
   c.strokeStyle='#db2631';c.lineWidth=10;c.beginPath()
   c.ellipse(308,531,237,158,-.14,0,PI*2);c.stroke()
   label(c,'請家長過目',314,737,49,'#d72a3a',null)
  })
  const base=c.getImageData(0,0,624,840)
  // The kids folded a star portrait over each score, with a cut-out for the autograph.
  const sleeve=group(g,0,0,.001)
  const ink=['#cc3e64','#297aab','#8848af'][i]
  card(sleeve,.413,.556,0,0,0,624,840,c=>{
   c.fillStyle=ink;c.fillRect(0,0,624,840)
   c.fillStyle='#ffe9a2';c.fillRect(14,140,596,680)
   c.drawImage(img,28,154,568,524)
   label(c,'巨星簽名',119,74,41,'#fff',null)
   label(c,['♥ 大閔最帥 ♥','★ 大閔必勝 ★','♥ 爸爸萬歲 ♥'][i],312,750,78,'#fff',ink)
   c.clearRect(218,26,378,96)
  })
  let prev=-1
  return t=>{
   const u=ease(t,11.05+i*1.56,12.21+i*1.56),z=ease(t,12.16+i*1.56,12.57+i*1.56)
   // Each signed copy leaves the stack and slides into the row.
   g.position.set(lerp(-.24,.464*(i-1),z),.008+(2-i)*.004,lerp(-.013,.053,z))
   g.rotation.z=(-.041+.04*i)*z
   const drop=ease(t,16.78+1.7*i,17.12+1.7*i)
   sleeve.visible=drop<1
   sleeve.position.set(.098*drop,-.778*drop,.001+.02*sin(PI*drop))
   sleeve.rotation.z=drop*.21
   if(prev!==u){
    c.putImageData(base,0,0);c.save();c.beginPath();c.rect(222,25,369*u,99);c.clip()
    c.transform(1,0,-.23,1,0,0)
    label(c,'大 閔',408,80,90,'#224387',null,-.048)
    c.strokeStyle='#244785';c.lineWidth=4;c.beginPath();c.moveTo(250,97);c.lineTo(600,106);c.stroke()
    c.restore();prev=u;map.needsUpdate=true
   }
  }
 })
 return {table,pen,papers}
}

export async function setup(width,height){
 const F=createStage(width,height),{c,scene,shoot,point,light,gl}=F
 const jaw=await (await fetch('/output/q-comedy/sign-jaw.json')).json()
 const [d,a,b,w]=await Promise.all([['damin',1.27],['second',1.33],['second-one',1.31],['mswei',1.57]].map(([id,k])=>player(id,scene,k)))
 const room=makeLiving(T,scene)
 room.tv.visible=false;room.sofa.position.x-=.68
 const hemi=at(scene,new T.HemisphereLight(0xfff0ef,0xffcfb3,1.55))
 const key=light(0xffebc6,1.61,-3,4,3)
 light(0xbfebff,1.1,1,3,-4)
 const mood=at(scene,new T.PointLight(0xff3b23,0,2.2,1.43),1.93,1.29,-.125)
 const img=document.createElement("canvas");img.width=img.height=512
 const setGlasses=shades(d)
 w.root.visible=a.root.visible=b.root.visible=false
 d.pose(1.4,.055,.46,0,0,.03,.09,-.079);d.sit();d.face({happy:1});d.update(true)
 shoot([1.4,1.1,1.54],[1.4,1.06,.573],51)

 img.getContext('2d').drawImage(gl.domElement,(width-height)/2,0,height,height,0,0,512,512)
 const {table,pen,papers}=desk(scene,img)
 const boys=[a,b].map((p,i)=>({p,s:i?1:-1,...cheer(p,i?1:-1,img),shadow:oval(scene,0,0,.68,.51,.61)}))
 const foot=oval(scene,0,0,.91,.63,.47)
 function step(t,reset){
  const intro=t<6.68,signing=t>=10.79&&t<15.97,late=t>=22
  const sweep=span(t,10.74,15.97,.31)
  const starpose=span(t,8.21,10.67,.43),tear=span(t,6.55,8.35,.33)
  const rage=ease(t,22.64,24.54),fear=ease(t,24.16,24.68),crack=B(t,26.65,.17)
  const panic=ease(t,27.05,27.77)
  hemi.intensity=1.54-.66*rage
  key.intensity=1.64-.48*rage
  mood.intensity=(.34+.055*cos(t*22))*rage
  d.root.visible=table.visible=room.chair.visible=room.chairShade.visible=!intro
  pen.visible=signing
  const arms=max(0,sin(t*7))*tear
  const writingT=(t-11.05)/1.56
  const k=max(0,min(2,Math.floor(writingT))),u=ease(writingT-k,0,.744)
  const bob=sin(t*24)
  const shock=sin(t*47)*.012*fear
  d.pose(1.4+shock,.534-d.hip*d.scale+.012*sin(t*6)+.009*sweep*bob+.04*crack,.463,
   -.162*sweep,.17*sweep-.11*tear-.081*starpose-.122*fear,
   .13*tear+.098*sweep-.094*starpose+.043*sin(t*8)+.079*panic+.044*sweep*bob,
   -.1*sweep+.32*starpose*sin(t*6)+.32*B(t,24.53,.88),.11*tear+.09*starpose*sin(7*t)+shock*3-.18*panic)
  d.sit(t,.055*tear+.051*starpose+.12*fear)
  for(const [n] of sides){
   d.bone(n+'UpperLeg').rotation.x+=.35
   d.bone(n+'LowerLeg').rotation.x-=.31
  }
  papers.forEach(draw=>draw(t))
  for(const [side,s] of sides){
   if(signing&&s<0){
    pen.position.set(1.102+.227*u,.652+.031*sin(PI*ease(writingT-k,.745,1)),.703+.024*bob)
    pen.rotation.set(-.108+.033*bob,-.07,.429+.09*sin(30*t))
    d.reach(side,s,pen.localToWorld(V(-.022,.119,-.018)),[-1,-.42,-.4],[.33,-.55,1])
   }else if(starpose>.05){
    d.hand(side,s,[.93*s,.07*starpose,.24],[.29*s,1,.48],.11)
   }else if(tear>.05){
    d.reach(side,s,d.toWorld(.091*s,.569+.018*arms,.161),[s,-1,0],[-s,.19,.14])
   }else if(fear>.05){
    d.hand(side,s,[.64*s,-1,.41],[.22*s,.55+shock*26,1],.2)
   }else d.reach(side,s,V(1.4+.51*s,.757,.59),[s,-1,-.4],[s*.73,.07,.47])
  }
  d.face({blink:max(blink(t,7.85,8.42,13.3,23.01,26.62),.4*tear),happy:1-fear,
   brow:fear>.23?'browSurprise':'auto',mouth:fear>.4?{oh:.47+.45*panic+.077*bob}:null,
   x:.92*B(t,24.56,1),y:.86*B(t,24.82,1)-.68*sweep-.82*B(t,27.19,.49)})
  d.update(reset,signing?'fist':starpose>.03?'point':'open',.88)
  setGlasses(t)
  for(const {p,s,sign,baton,shadow} of boys){
   const wave=t*11+.67*s
   const active=intro?1:span(t,10.7,16,.2)+span(t,21.9,24.3,.32)
   const scare=B(t,24.47,.27)
   const hop=.119*max(0,sin(wave))**2*active+.13*scare
   const lift=.063*sin(wave)+.013*cos(t*19)
   const x=intro?.13+.495*s:1.4+s*.957
   const z=intro?1.34:.634
   p.root.visible=shadow.visible=intro||signing||late
   sign.visible=baton.visible=intro
   shadow.position.set(x,.025,z)
   p.pose(x,hop,z,intro?-.102*s:-.38*s,-.051*active-.086*fear,.046-.1*active-.105*fear,-s*(.11+.28*fear),.088*sin(wave)+.074*s*fear)
   for(const [side,dir] of sides){
    p.bone(side+'UpperLeg').rotation.x=-hop*3
    p.bone(side+'LowerLeg').rotation.x=hop*5
    if(intro){
     const hold=dir===s
     const obj=hold?sign:baton
     const x=dir*(hold?.342:.245)
     const y=hold?.458+lift*.83:.549-lift*.75
     obj.position.set(x,y+(hold?.224:0),.133)
     obj.rotation.z=hold?-.12*s+.044*sin(wave):-.117*s+.37*sin(t*14)
     p.reach(side,dir,obj.localToWorld(V(0,hold?-.209:0,0)),[dir,-1,-.3],[dir*.6,.67,.13])
    }else if(fear>.05)p.reach(side,dir,p.toWorld(.058*dir,.527+shock,.155),[dir,-1,-.3],[-dir,.44,.23])
    else p.hand(side,dir,[dir,-1,.22],[-dir*.38,.92+.16*bob,.31],-.21)
   }
   const say=jaw.boys[Math.round(t*48)]||0
   p.face({happy:1-fear,blink:blink(t,.53+s*.22,3.88+.15*s,5.94,14.6+.2*s,23.68+s*.17,25.7,28.8+.18*s),
    mouth:say>.015?{aa:say}:fear>.1?{oh:.81}:null,brow:fear>.13?'browSurprise':'auto',x:-s*.77*fear,y:.68*fear})
   p.update(reset,intro?'fist':fear>.1?'open':'fist',.84)
  }
  w.root.visible=foot.visible=late
  const entry=ease(t,22,24.14)
  w.pose(1.61+.435*entry,0,-1.66+1.48*entry,-.58,.085+.12*rage,.086+.106*rage,.226,.066*cos(t*3))
  if(entry<.99)w.walk(t,1-entry*.64)
  else for(const [side,s] of sides)w.reach(side,s,w.toWorld(-s*.083,.482+s*.043,.154),[s,-1,0],[-s,.06,.16])
  foot.position.set(w.root.position.x,.023,w.root.position.z)
  w.face({focused:1,brow:'browFurrow',x:-.78,y:-.44,blink:blink(t,23.21,26.31,29.45)})
  w.update(reset||abs(t-22)<.015)
 }
 function film(t){
  const pos=(p,x,y,z)=>point(p.raw('head').localToWorld(V(x,y,z)))
  const focus=(p,x,y,z)=>p.raw('head').localToWorld(V(x,y,z)).toArray()
  if(t<6.68){
   const u=ease(t,0,3.09),v=ease(t,3.09,5.73)
   shoot([.276-.39*u+.28*v,1.13-.28*u+.24*v,4.04-.53*u+.18*v],[.122,.767+.061*u,1.421],39+.83*u,-.033*sin(t*3))
   rays(c,800,423,.26+.15*cos(t*5))
   for(let i=0;i<43;i++){
    const h=((i*13.735+t*.63)%1)
    const x=800+(i%2?1:-1)*(513+(i*376.2)%320)+37*cos(t*5+i*2)
    const y=h*1000-50
    c.save();c.translate(x,y);c.rotate(t*3+i)
    c.fillStyle=['#ee308c','#ffdc32','#40f1ff','#ff7963'][i%4];c.fillRect(-10,-11,19,max(4,20*sin(t*4+i)));c.restore()
   }
   for(const {baton} of boys){
    const [x,y]=point(baton.localToWorld(V(0,.25,0)))
    glow(c,x,y,102,'#ffeb7a',.94)
    star(c,x,y,25+9*cos(15*t),'#fffbc2',t)
   }
   if(t>1.37&&t<5.04)label(c,'大閔！大閔！我們愛你！',800,801,65,'#fff2c8','#321441',.018*sin(12*t))
   if(t>=5.1&&t<6.68)label(c,'爸，簽個名！',800,789,78,'#ffde5c','#371638',-.036)
  }else if(t<10.79){
   const u=ease(t,6.68,8.15),v=ease(t,8.45,9.07),r=ease(t,9.35,10.79)
   shoot([1.03+.39*u+.27*v-.63*r,1.18-.083*u-.13*v,2.08-.39*u+.61*v],[1.39,1.069-.064*v,.533],35,-.04+.074*v)
   const moisten=span(t,6.74,8.41,.35)
   if(moisten>0)for(const s of [1,-1]){
    const [x,y]=pos(d,.088*s,.08,.213)
    c.save();c.translate(x,y+moisten*17);c.scale(moisten,moisten)
    c.beginPath();c.ellipse(0,0,16,21,0,0,7);c.fillStyle='#80e6ffdb';c.fill()
    star(c,4,-7,9,'#fff');c.restore()
   }
   rays(c,800,420,.51*v,'#ffe774')
   if(t>8.47){
    for(let i=0;i<20;i++){
     const a=i*.314+t*.26
     star(c,800+cos(a)*(525+110*sin(i*4)),451+sin(a)*339,21+17*cos(i*2+t*11),'#fff9a1',t+i)
    }
    const [x,y]=pos(d,.129,.147,.225)
    star(c,x,y,89*B(t,8.72,.29),'#fffad0',.34)
    glow(c,x,y,190,'#ffb747',.85*B(t,8.78,.36))
    if(t>9.15)label(c,'★ 超級巨星 ★',800,771,76,'#fee568','#3b1742',-.034)
   }
   wash(c,'#fff6c6',.63*B(t,8.66,.155))
  }else if(t<15.97){
   if(t<12.31)shoot([.83+.35*ease(t,10.79,12.31),1.23,2.64],[1.305,.902,.61],41,-.059)
   else if(t<13.74)shoot([.678,1.074,1.11],[1.152,.773,.712],39,.035)
   else shoot([1.62-.59*ease(t,13.74,15.97),1.35,3.16],[1.4,.836,.765],37,-.028*sin(t*7))
   const [x,y]=point(pen.getWorldPosition(V()))
   star(c,x,y,43*(.5+.5*sin(t*21)),'#ffde52',.76)
   rays(c,x,y,.47)
   const n=min(2,Math.floor((t-10.79)/1.56))
   for(let i=0;i<=n;i++)label(c,'簽！',1171-13*i,117+105*i,89+11*sin(16*t+i),'#fcde65','#34213a',.14*(1-i))
  }else if(t<22){
   const down=ease(t,15.97,17.06)
   const pan=ease(t,18.34,18.86)+ease(t,20.01,20.54)
   const cx=1.4+.465*(pan-1)
   const back=ease(t,21.1,21.81)
   shoot([lerp(1.31,cx,down)-back*.465,1.486+.285*down+.367*back,2.571-1.494*down+.058*back],
    [lerp(1.361,cx,down)-back*.465,.981-.35*down,.674+.332*down],32.5+1.89*back)
   const hit=B(t,17.12,.136)+B(t,18.83,.136)+B(t,20.53,.136)
   wash(c,'#ff4446',.27*hit)
   rays(c,800,430,(.37+.49*hit)*down,'#36142b')
  }else if(t<25.09){
   const u=ease(t,22,24.52)
   shoot([1.135+.455*u,1.17+.035*u,3.35-.42*u],[1.4+.095*u,.974+.11*u,.352],40.5,-.03*u)
   if(t>23.71){
    const [x,y]=pos(w,.24,.235,0)
    c.save();c.translate(x,y);c.rotate(.112*cos(t*16));c.lineCap='round'
    for(let i=0;i<4;i++){
     c.rotate(PI/2);c.beginPath();c.moveTo(8,46);c.quadraticCurveTo(10,8,48,9)
     c.strokeStyle='#fffee3';c.lineWidth=19;c.stroke()
     c.strokeStyle='#ff392d';c.lineWidth=11;c.stroke()
    }
    c.restore()
    rays(c,914,390,.59)
   }
  }else if(t<28.13){
   const u=ease(t,25.09,26.44),fall=ease(t,26.81,27.6)
   shoot([1.387+.011*cos(t*71)*B(t,26.65,.17),1.127,1.704-.198*u+.17*fall],focus(d,.036,.103-.024*fall,.13),33)
   if(t>26.5){
    rays(c,800,443,.84)
    wash(c,'#fff',.79*B(t,26.61,.113))
    for(const s of [1,-1]){
     const [x,y]=pos(d,s*.092,.122,.228)
     star(c,x,y,73*B(t,26.69,.211),'#ffffff',-.253)
    }
   }
  }else{
   const u=ease(t,28.13,29.59)
   shoot([1.5,1.33,3.158+.439*u],[1.4,.923,.415],37,-.045)
   rays(c,887,392,.67)
   for(const {p,s} of boys){
    const [x,y]=pos(p,.17*s,.263,0)
    label(c,'!',x,y,102+11*sin(t*14),'#ffe658','#461539',-.14*s)
   }
   if(t>28.51)label(c,'簽名會結束。',800,774,74,'#ffec9b','#351630',-.041)
  }
 }
 return F.run(step,film)
}
