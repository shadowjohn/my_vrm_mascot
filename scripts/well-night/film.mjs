import * as T from 'three'
import {actor,castSeats,apparition,seated,ease,bump,line} from './players.mjs'
import {makeRoom} from './room.mjs'
import {makeWell} from './well.mjs'
const {PI,sin,cos,max,min,abs}=Math
const vec=(...a)=>new T.Vector3(...a)
const lens=(eye,focus,fov,roll=0)=>({eye,focus,fov,roll})
function camera(t){
  const breathe=sin(2*t)*.012
  const rise=ease(t,0,2.05)
  if(t<2.04)return lens([-.48+.71*rise,1.71-.21*rise,3.57-.50*rise],[0,.966,-1.13],47-6*rise)
  if(t<4)return lens([.15-.18*(t-2),1.21+breathe,-1.86+.26*(t-2)],[.01,.775,1],36.5)
  if(t<8.0){
    const u=ease(t,4,7.88)
    return lens([.16*(1-u),1.29+.08*sin(1.4*t),.92-1.02*u],[0,1.17,-2.1],35-7*u,-.022*u)
  }
  if(t<9.12)return lens([-.68,1.05,-.51+.155*bump(t,8.23,.34)],[-.85,.954,1],34,-.055*bump(t,8.28,.43))
  if(t<10.5)return lens([.70,1.1,-.57+.14*bump(t,9.33,.46)],[.85,.964,1],36.5,.063*bump(t,9.36,.43))
  if(t<12.7){
    const u=ease(t,10.5,12.7)
    return lens([-.04+.21*u,1.34,-.29+.43*u],[0,1.19,-2.09],33+4*u,.038*u)
  }
  if(t<14.68){
    const u=ease(t,12.7,14.68)
    return lens([1.91+.22*u,1.38-.58*u,-.48+.38*u],[0,1.12,-1.93+.67*u],38+3*u,-.064)
  }
  if(t<15.55)return lens([-.34,.68,.77],[0,.79,-.88],61,-.055)
  if(t<16.87)return lens([.04+.07*sin(6*t),1.09+sin(35*t)*.015,-1.90],[0,.88,1],34,sin(14*t)*.022)
  if(t<18.04)return lens([-.55+.16*cos(t*4),.9+.015*sin(24*t),-.44],[-.85,1,1],31-4*ease(t,16.87,18),.085)
  if(t<20.04){
    const u=ease(t,18,19.97)
    return lens([-.94+.65*u,1.29-.62*u,.56],[0,.94,-.69],44-4*u,-.065+.115*u)
  }
  if(t<22.5){
    const u=ease(t,20.04,22.42)
    return lens([-.52+.52*u,1.52+.12*u,3.35-.43*u],[-.66+.66*u,1.17+.15*sin(PI*u),-.45-u*1.59],52-29*u+6*sin(PI*u),-.14*sin(PI*u))
  }
  if(t<24.52){
    const u=ease(t,22.5,24.52)
    return lens([.08-.14*u,1.18,-.23+.5*u],[0,1.19,-2.10],31+2*u,.025*cos(7.854*t))
  }
  if(t<26.38){
    const u=ease(t,24.52,26.38)
    return lens([-.08+.22*u,1.43-.12*u,2.25+.19*u],[0,.95,-1.69],36.5+2.1*u)
  }
  if(t<27.55)return lens([-.15,1.07,.59],[-.98,.89,-.81],34,.06)
  if(t<28.75)return lens([.14,1.07,.59],[.98,.89,-.81],34,-.055)
  if(t<29.73)return lens([.01,1.16,-.22],[0,1.19,-2.1],31-.65*sin(t*15.71),.05)
  return lens([.07*cos(3*t),1.27+.045*sin(3*t),2.21+.32*ease(t,29.73,32)],[0,.95,-1.42],37.4)
}
function glowTexture(){
  const el=document.createElement('canvas')
  el.width=el.height=128
  const c=el.getContext('2d'),g=c.createRadialGradient(64,64,0,64,64,64)
  g.addColorStop(0,'#ffffff');g.addColorStop(.29,'#ffffffac');g.addColorStop(.68,'#ffffff33');g.addColorStop(1,'#ffffff00')
  c.fillStyle=g;c.fillRect(0,0,128,128)
  return new T.CanvasTexture(el)
}
function halo(scene,map,col,x,y,z,r){
  const m=new T.Sprite(new T.SpriteMaterial({map,color:col,blending:T.AdditiveBlending,transparent:true,depthWrite:false,opacity:.6}))
  m.position.set(x,y,z);m.scale.setScalar(r)
  scene.add(m)
  return m
}
function pen(c,color,w){
  c.strokeStyle=color;c.lineWidth=w;c.lineCap='round';c.lineJoin='round'
}
function poly(c,pts,fill){
  c.beginPath()
  for(let i=0;i<pts.length;i+=2)c.lineTo(pts[i],pts[i+1])
  c.closePath()
  if(fill){c.fillStyle=fill;c.fill()}else c.stroke()
}
function spark(c,x,y,r,color){
  c.save();c.translate(x,y);c.scale(r,r)
  poly(c,[0,-1.38,.23,-.22,1,0,.21,.22,0,1.38,-.21,.22,-1,0,-.21,-.22],color)
  c.restore()
}
const random=i=>{const n=sin(129.83*i+8.91)*43971.3;return n-Math.floor(n)}
function comic(c,t,who,point,i){
  const effect=bump(t,8.28,.54)+bump(t,9.37,.44)+bump(t,15.84,.71)+bump(t,17.43,.66)+bump(t,20.35,.3)
  if(effect>.01){
    c.save()
    c.translate(800,455)
    for(let j=0;j<74;j++){
      c.rotate(PI*2/74)
      const k=random(j+Math.floor(i/2)*19)
      poly(c,[1100,-10,1100,9,980-effect*(365+310*k),0],'rgba(205,246,255,'+(.07+.32*k)*effect+')')
    }
    c.restore()
  }
  function word(s,x,y,size,a,color,edge='#291c38'){
    c.save();c.translate(x,y);c.rotate(a);c.textAlign='center';c.textBaseline='middle'
    c.font='1000 '+Math.round(size)+'px "Microsoft JhengHei",sans-serif'
    pen(c,edge,size*.115);c.strokeText(s,0,0);c.fillStyle=color;c.fillText(s,0,0)
    c.restore()
  }
  if(t>=8&&t<10.5||t>=15.55&&t<18.04){
    for(const a of who.slice(0,2)){
      if((t<9.12||t>16.86)&&a.id!=='damin'||(t>=9.12&&t<10.5)&&a.id==='damin')continue
      const [x,y]=point(a.raw('head').getWorldPosition(vec())),s=a.id==='damin'?1:-1
      const both=t>15&&t<16.87
      const z=both?.51:1
      c.save();c.translate(x+s*(both?137:306),y-(both?120:255)+sin(t*19)*9);c.scale(z*s,z)
      for(let j=0;j<3;j++){
        c.save();c.rotate((j-1)*.44)
        poly(c,[49,-5,132,-25,132,15],'#372342')
        poly(c,[58,-4,126,-17,126,10],'#ffce56');c.restore()
      }
      c.restore()
      c.save();c.translate(x-s*300*z,y-(both?92:154)*z+24*sin(15*t));c.scale(z*s,z)
      c.beginPath();c.moveTo(0,-49);c.bezierCurveTo(0,-15,-50,17,-18,35);c.bezierCurveTo(30,55,24,-4,0,-49)
      c.fillStyle='#46c8ee';c.fill();pen(c,'#243560',5);c.stroke()
      c.beginPath();c.ellipse(-14,15,5,10,.36,0,2*PI);c.fillStyle='#ecffff';c.fill();c.restore()
    }
  }
  if(t>18.35&&t<22.45){
    const pos=t<20.04?who[2].raw('rightHand').getWorldPosition(vec()):who[0].raw('chest').getWorldPosition(vec())
    const [x,y]=point(pos)
    for(let j=0;j<17;j++){
      const angle=t*4+j*2.4
      const r=(t<20.04?180:433)*(.14+.95*((t*1.26+j*.234)%1))*min(1,(t-18.35)*3)
      spark(c,x+cos(angle)*r,y+sin(angle)*r*.66,4+13*random(j)*abs(cos(j+t*5)),j%3?'#ffe697':'#9cfff8')
    }
  }
  if(t>=25.38){
    for(let s=0;s<2;s++){
      if(t>28.75&&t<29.73||s===0&&t>=27.55&&t<28.75||s===1&&t>=26.38&&t<27.55)continue
      const close=t>=26.38&&t<28.75
      for(let j=0;j<3;j++){
        if(t<25.38+j*.12+(1-s)*.24)continue
        const tim=(t*1.68+j*.28+s*.35)%1
        const x=(close?310:116)+j*(close?100:63)
        const y=(close?304:247)-j*55-47*tim+17*cos(t*15+j)
        c.globalAlpha=.6+.4*sin(PI*tim)
        word('哈',s?1600-x:x,y,(close?92:69)*(1-.15*tim),(s?1:-1)*(.32+.12*sin(t*26+j)),s?'#ffc8d9':'#fff2ae')
      }
    }
    c.globalAlpha=1
  }
  const flash=bump(t,4,.12)*.62+bump(t,11.0,.2)*.85+bump(t,15.25,.11)*.40+bump(t,20.04,.13)*.7+bump(t,22.50,.16)*.87
  if(flash>.001){c.fillStyle='rgba(174,245,255,'+flash+')';c.fillRect(0,0,1600,900)}
  for(const ct of [4,10.99,22.49])if(abs(t-ct)<.22){
    for(let j=0;j<37;j++){
      c.fillStyle='rgba(196,251,255,'+(.24*random(i+j))+')'
      c.fillRect(random(i*j-1)*960,random(i*77+j)*900,70+890*random(j),random(7*j)*9)
    }
  }
}
export async function setup(width,height){
  const gl=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,alpha:false,powerPreference:'high-performance'})
  gl.setSize(width,height,false)
  const out=document.createElement('canvas')
  out.width=width;out.height=height
  const c=out.getContext('2d',{alpha:false})
  c.scale(width/1600,height/900)
  const main=new T.Scene(),inside=new T.Scene()
  main.background=new T.Color(0x111831)
  const tvCam=new T.PerspectiveCamera(26,16/9,.03,100)
  tvCam.position.set(0,1.68,4.8);tvCam.lookAt(0,.94,0)
  const cam=new T.PerspectiveCamera(40,16/9,.025,42)
  const target=new T.WebGLRenderTarget(1440,810,{samples:4})
  const room=makeRoom(T,main,target.texture)
  const well=makeWell(T,inside)
  const [d,w,a]=await Promise.all(['damin','mswei','abao'].map(actor))
  const seats=castSeats(main,room.chairs,d,w)
  const dir=(color,str,x,y,z)=>{
    const l=new T.DirectionalLight(color,str)
    l.position.set(x,y,z);main.add(l)
    return l
  }
  const key=dir(0xaccfff,1.26,-3,4,-3)
  dir(0xffd8af,1.25,4,4,2)
  main.add(new T.HemisphereLight(0xc3dfff,0xb297a4,1.36))
  const dust=glowTexture()
  const aura=halo(main,dust,0x68f4ff,0,1.23,-2.05,2.45)
  const magic=halo(main,dust,0xffc558,0,1.2,-.33,.75)
  const shadow=new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({map:dust,color:0x09071d,transparent:true,depthWrite:false,opacity:.69}))
  shadow.rotation.x=-PI/2;main.add(shadow)
  const partnerShadow=shadow.clone()
  partnerShadow.position.set(1.04,.027,-.82)
  partnerShadow.scale.set(.94,.52,1)
  main.add(partnerShadow)
  const sparkle=[]
  for(let j=0;j<30;j++)sparkle.push(halo(main,dust,0x78fff9,0,1,-2,.065+.084*random(j)))
  // Concentric waves sit on the glass. Limbs in front of it occlude them.
  const rings=[]
  for(let j=0;j<4;j++){
    const r=new T.Mesh(new T.RingGeometry(.984,1,84),new T.MeshBasicMaterial({
      color:j%2?0x73ffeb:0xa2d5ff,depthWrite:false,transparent:true,blending:T.AdditiveBlending
    }))
    r.position.set(0,1.19,-2.089);room.tv.add(r);rings.push(r)
  }
  const fan=new T.Group()
  inside.add(fan)
  for(let j=0;j<65;j++){
    const angle=j*2.4
    const r=.94+.7*random(j)
    const bar=new T.Mesh(new T.PlaneGeometry(.15+.53*random(j+99),.008+random(j-5)*.012),
      new T.MeshBasicMaterial({color:j%3?0xb1efff:0xffdd82,transparent:true,opacity:.19+.61*random(j+3),depthWrite:false}))
    bar.position.set(r*cos(angle),r*sin(angle),0)
    bar.rotation.z=angle-.55
    fan.add(bar)
  }
  fan.position.set(0,1,-.37)
  const vignette=c.createRadialGradient(800,426,234,800,445,970)
  vignette.addColorStop(0,'rgba(15,8,44,0)');vignette.addColorStop(.74,'rgba(9,5,31,.10)');vignette.addColorStop(1,'rgba(9,7,33,.46)')
  function point(v){v.project(cam);return [(1+v.x)*800,(1-v.y)*450]}
  let prev=-1
  function tick(t,dt,restart){
    const feed=t<11,spin=t>=22.5
    const location=feed?inside:main
    if(a.root.parent!==location){location.add(a.root);restart=true}
    a.root.visible=t>=4.39&&(t<15.55||(t>=18.04&&t<20.04)||t>=23.4)
    if(!spin&&seats[0].pivot.parent!==main)main.add(seats[0].pivot)
    if(spin&&seats[0].pivot.parent!==inside)inside.add(seats[0].pivot)
    apparition(a,feed?min(t,10.49):t,dt,restart)
    for(const s of seats)seated(s,t,dt,restart)
    if(t<23.4&&w.root.parent!==seats[1].core)seats[1].core.add(w.root)
  }
  return i=>{
    const t=i/24
    const reset=i===0||prev!==i-1
    for(let j=reset?0:1;j>=0;j--){
      const at=t-j/48
      tick(at,1/48,reset||[11,22.5,23.4].some(x=>at>=x&&at<x+1/48))
    }
    prev=i
    const spin=t>=22.5
    well.update(t)
    well.well.visible=t<11
    fan.visible=spin;fan.rotation.z=-t*3.75
    for(let j=0;j<rings.length;j++){
      const r=rings[j],k=(t*.91+j/4)%1,phase=t<17?k:1-k
      const amount=t<17?ease(t,10.65,11.13)*(1-ease(t,12.7,13.62)):ease(t,21.1,21.8)*(1-ease(t,22.42,22.8))
      r.visible=amount>.001
      r.scale.set(.18+phase*.72,.16+phase*.36,1)
      r.material.opacity=amount*.54*sin(phase*PI)
    }
    const reverse=t>=2.04&&t<4||t>=8&&t<10.5||t>=15.55&&t<18.04
    room.tv.visible=!reverse
    room.contacts[0].visible=t<20.05
    room.contacts[1].visible=t<23.4
    const portal=ease(t,10.55,11.28)*(1-ease(t,14.4,15.26))+ease(t,20.9,22.25)*(1-ease(t,22.5,22.89))
    room.glow.position.set(-.25,1.85,-2.42)
    room.glow.intensity=(t>10.45&&t<15.9?.53:2.24)+.08*sin(24*t)+.16*portal+bump(t,4,.32)*2
    key.intensity=1.18+.06*sin(26*t)+.42*portal
    aura.material.opacity=.025+.16*portal+.017*cos(t*24)
    aura.visible=!reverse
    partnerShadow.visible=t>=23.4
    shadow.visible=t>13.72&&a.root.visible
    shadow.position.set(a.root.position.x,.027,a.root.position.z)
    shadow.scale.set(.94,.52,1)
    magic.visible=t>18.25&&t<20.04
    magic.material.opacity=.41+.29*sin(t*17)
    magic.position.copy(a.raw('rightHand').getWorldPosition(vec()))
    for(const [j,s] of sparkle.entries()){
      s.visible=portal>.01
      if(!s.visible)continue
      const u=(j*.377+t*.91)%1
      s.position.set((random(j)-.5)*1.83,.63+1.12*u,-2.045+.13*u)
      s.material.opacity=.57*portal*sin(PI*u)
    }
    if(room.tv.visible){
      gl.setRenderTarget(target);gl.render(inside,tvCam);gl.setRenderTarget(null)
    }
    const shot=camera(t)
    cam.position.set(...shot.eye)
    cam.lookAt(...shot.focus)
    cam.rotateZ(shot.roll);cam.fov=shot.fov;cam.updateProjectionMatrix()
    gl.render(main,cam)
    c.drawImage(gl.domElement,0,0,1600,900)
    c.fillStyle=vignette;c.fillRect(0,0,1600,900)
    comic(c,t,[d,w,a],point,i)
    if(t<.32){c.fillStyle='rgba(9,9,23,'+(1-ease(t,0,.32))+')';c.fillRect(0,0,1600,900)}
    return out.toDataURL('image/jpeg',.968).split(',')[1]
  }
}
