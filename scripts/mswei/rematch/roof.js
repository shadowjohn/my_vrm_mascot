// Evening on the flight deck. All distances are in metres and the mat is at Y=0.
import * as T from 'three'

const tau = 2*Math.PI
function canvas(w,h,draw) {
  const c=document.createElement('canvas')
  c.width=w; c.height=h
  draw(c.getContext('2d'),w,h)
  const t=new T.CanvasTexture(c)
  t.colorSpace=T.SRGBColorSpace
  t.anisotropy=4
  return t
}
function gradient(g,stops) {
  for(const [s,c] of stops) g.addColorStop(s,c)
  return g
}
function halo(c,x,y,w,h,paint) {
  c.save();c.translate(x,y);c.scale(w,h)
  const g=c.createRadialGradient(0,0,0,0,0,1)
  paint.forEach((color,i)=>g.addColorStop(i/(paint.length-1),color))
  c.fillStyle=g;c.fillRect(-1,-1,2,2);c.restore()
}
function circle(c,x,y,r,paint) {
  c.fillStyle=paint;c.beginPath();c.arc(x,y,r,0,tau);c.fill()
}
function panorama(radius,bottom,top) {
  const strips=144,pos=[],index=[],uv=[]
  for(let i=0;i<=strips;i++){
    const t=i/strips,angle=tau*(t-.5),x=Math.sin(angle)*radius,z=-Math.cos(angle)*radius
    pos.push(x,bottom,z,x,top,z);uv.push(t,0,t,1)
    if(i<strips){const k=i*2;index.push(k,k+2,k+1,k+1,k+2,k+3)}
  }
  const g=new T.BufferGeometry()
  g.setAttribute('position',new T.Float32BufferAttribute(pos,3))
  g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(index)
  return g
}
export function roof(scene) {
  const group=new T.Group()
  group.name='Horizon • west deck'
  scene.add(group)
  scene.background=new T.Color('#111537')
  scene.fog=null
  let seed=73531
  const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296)
  const pick=a=>a[(rand()*a.length)|0]
  const mesh=(g,settings)=>{
    const m=new T.Mesh(g,new T.MeshBasicMaterial({...settings,fog:false,toneMapped:false}))
    group.add(m);return m
  }
  // A wide warm west and cool eastern sky share a seamless violet horizon.
  const sky=canvas(8192,2048,(c,w,h)=>{
    const sx=w*.457,sy=1002,r=78
    c.fillStyle=gradient(c.createLinearGradient(0,0,0,h),[
      [0,'#111537'],[.16,'#19225b'],[.35,'#424595'],[.46,'#9668b1'],
      [.527,'#ffa09e'],[.568,'#ffb590'],[.65,'#9c76a7'],[1,'#312c62']])
    c.fillRect(0,0,w,h)
    for(let j=-1;j<=1;j++)halo(c,j*w,1123,3100,780,['#37d2f5','#3694e9bb','#2d59e200'])
    halo(c,sx,1110,1840,770,['#ffbc6b','#ff806fbc','#fa496c42','#c23d7a00'])
    for(let i=0;i<1450;i++) {
      const x=rand()*w,y=rand()*910,q=rand()**6
      c.globalAlpha=rand()*.72*(1-y/1040)
      circle(c,x,y,.42+q*1.14,'#fff7e1')
      if(q>.9)halo(c,x,y,5,5,['#dcf6ffbf','#a4b8ff00'])
    }
    c.globalAlpha=1
    halo(c,sx,sy,498,500,['#ffefa8e0','#ffb15c94','#ff9f763b','#fe765b00'])
    halo(c,sx,sy,130,130,['#fffbe0','#ffdda6','#ffdda600'])
    circle(c,sx,sy,r,gradient(c.createLinearGradient(0,sy-r,0,sy+r),[[0,'#fffdf0'],[.55,'#fff4bb'],[1,'#ffbb7d']]))
    // Stretched high clouds, separate curls and sunlit margins.
    for(let i=0;i<126;i++) {
      const x=rand()*w,y=524+Math.sqrt(rand())*594
      const spread=80+rand()*355,dy=2+rand()**3*28,k=rand()*5
      const west=Math.abs(x-sx)<1500
      for(let off=-1;off<=1;off++) {
        if(x+off*w+spread<0||x+off*w-spread>w)continue
        c.save();c.translate(x+off*w,y);c.rotate(.018*Math.cos(k))
        c.beginPath();c.moveTo(-spread,0)
        for(let j=-21;j<=21;j++){
          const u=j/21
          const height=(1-u*u)*(.76+.18*Math.sin(k+u*11)+.11*Math.sin(u*23+2*k)+.05*Math.sin(u*56))
          c.lineTo(u*spread,-height*dy)
        }
        c.quadraticCurveTo(-spread*.15,dy*.4,-spread,0)
        c.fillStyle=gradient(c.createLinearGradient(0,-dy,0,dy*.18),west
          ? [[0,'#713b7c1a'],[.78,'#b9487357'],[.91,'#ff95904f'],[1,'#ffe2b06b']]
          : [[0,'#30297705'],[.78,'#38236933'],[.94,'#df92e336'],[1,'#ffc7e953']])
        c.fill();c.restore()
      }
    }
    // Layered silhouettes, roof plant and thin mast lights.
    for(let j=0;j<4;j++){
      let x=0
      while(x<w){
        const bw=10+rand()*(19+j*12),bh=(23+rand()**2*90)*(1+j*.17)
        let y=1158+j*45-bh+17*Math.cos(x*.019)
        const nearSun=Math.abs(x-sx)
        if(nearSun<108)y=Math.max(y,1062)
        const shade=['#90659aa6','#765593c0','#5f4786d9','#463d75'][j]
        c.fillStyle=shade
        c.fillRect(x,y,bw,h-y)
        c.fillRect(x+bw*.19,y-5,bw*.48,5)
        if(rand()>.76){c.fillRect(x+bw*.25,y-18,1.6,16);circle(c,x+bw*.25,y-18,1.25,'#ff9d7d')}
        c.fillStyle=j%2?'#fedcb97d':'#b3cfff77'
        for(let a=2;a<bw-4;a+=6)for(let b=4;b<bh;b+=7)
          if(rand()>.7)c.fillRect(x+a,y+b,3.4,1.4)
        x+=bw-.45
      }
    }
  })
  sky.wrapS=T.RepeatWrapping
  mesh(panorama(38,-23,34),{map:sky})

  // Real parallax for the nearer offices. UV islands share one facade atlas.
  const towers=canvas(2048,2048,(c,w,h)=>{
    for(let tile=0;tile<8;tile++){
      const x=tile%4*512,y=tile>=4?1024:0
      const light=['#76548c','#664d88','#4e538e','#605692','#413874','#373568','#323567','#3a4073'][tile]
      c.fillStyle=gradient(c.createLinearGradient(0,y,0,y+1024),[[0,light],[.68,'#232759'],[1,'#151c3c']]);c.fillRect(x,y,512,1024)
      const row=tile%3===0?35:28
      for(let b=12;b<1020-row;b+=row){
        c.fillStyle='#1819426a';c.fillRect(x+4,y+b,504,row*.72)
        if(tile%2){c.fillStyle='#f296b42a';c.fillRect(x+4,y+b-2,504,1.6)}
        const n=tile%2?17:23,dx=490/n
        const chance=.14+.46*rand()
        const colors=rand()<.46?['#ffbd8f','#fcadaa','#fcdeab']:['#a0bcee','#71c9f7','#bbbdef']
        for(let a=0;a<n;a++){
          if(rand()<chance){
            c.fillStyle=pick(colors)
            c.globalAlpha=.24+.64*rand()**1.5
            c.fillRect(x+11+a*dx,y+b+2,dx-3,row*(.25+rand()*.33));c.globalAlpha=1
          }
        }
      }
      for(let a=1;a<512;a+=128){c.fillStyle='#26204888';c.fillRect(x+a,y,5,1024)}
      c.fillStyle=tile%2?'#ff7fae':'#8ce3ff';c.fillRect(x+1,y+1,510,2)
    }
  })
  let pos=[],uv=[],index=[]
  function wall(a,b,bottom,top,tile,u=.99,visible=.99) {
    const k=pos.length/3
    for(const [x,z,y] of [[...a,bottom],[...b,bottom],[...a,top],[...b,top]])pos.push(x,y,z)
    const x=tile%4*.25+.001,y=1-(tile>=4?.5:0)-.0006
    uv.push(x,y-.496*visible,x+.248*u,y-.496*visible,x,y,x+.248*u,y)
    index.push(k,k+1,k+2,k+2,k+1,k+3)
  }
  function building(x,z,w,d,top,bt,tile,u=.99,v=.99) {
    const p=[[x-w/2,z-d/2],[x+w/2,z-d/2],[x+w/2,z+d/2],[x-w/2,z+d/2]]
    for(let j=0;j<4;j++)wall(p[j],p[(j+1)%4],bt,top,(tile+j%2*4)%8,u,v)
    const k=pos.length/3
    p.forEach(([a,b])=>{pos.push(a,top,b);uv.push(.01,.025)})
    index.push(k,k+1,k+2,k,k+2,k+3)
  }
  const beacons=[]
  for(let j=0;j<2;j++) {
    const n=j===0?50:29
    for(let i=0;i<n;i++){
      const a=tau*(i+.3*rand())/n,rad=(j===0?28:17)+rand()*3.5
      const x=rad*Math.sin(a),z=-rad*Math.cos(a)
      const w=rad*tau/n*(.61+.61*rand()),d=w*(.72+.46*rand())
      const clear=Math.abs(Math.sin(a))<.42 && Math.cos(a)>.7
      const top=(j===0?1.9:-1.4)+rand()**2*(clear?1.7:6.7)-rand()*2.4
      if((x< -7.6 && x> -12.7 && z< -17)||(x>9&&x<13&&z< -17))continue
      const tile=(j*4+Math.floor(rand()*4))%8
      building(x,z,w,d,top,-18,tile)
      if(rand()>.46)building(x,z,w*.65,d*.54,top+.44,top,tile,.61,.041)
      if(rand()>.71)beacons.push([x+.21*w,top+.52,z])
    }
  }
  // Two stepped towers flank the west-facing stage.
  for(const [x,z,top] of [[-11.3,-24,6.9],[10.8,-22,8.55],[-14.9,8,7],[6,24,8.5]]){
    building(x,z,3.6,3.5,top-3.7,-17,1)
    for(let i=0;i<6;i++) {
      const w=3.32-i*.39
      building(x,z,w,w,top-3+i*.66,top-3.72+i*.66,2,.89-i*.09,.083)
    }
    building(x,z,.1,.1,top+1.44,top+.3,4,.02,.28)
    beacons.push([x,top+1.5,z])
  }
  const city=new T.BufferGeometry()
  city.setAttribute('position',new T.Float32BufferAttribute(pos,3))
  city.setAttribute('uv',new T.Float32BufferAttribute(uv,2));city.setIndex(index)
  mesh(city,{map:towers,side:T.DoubleSide})
  const mat=canvas(3072,3072,(c,w,h)=>{
    const r=w/2,unit=w/16.8
    c.translate(r,r)
    const v=c.createRadialGradient(0,0,0,0,0,r)
    c.fillStyle=gradient(v,[[0,'#48507a'],[.49,'#374064'],[.74,'#273153'],[1,'#151d3c']])
    c.fillRect(-r,-r,w,h)
    halo(c,-410,-815,1115,1505,['#ea7f9347','#eb716e18','#d9739200'])
    halo(c,1180,-90,875,1375,['#3edfff56','#598ce62b','#4e79ff00'])
    for(let j=-r;j<=r;j+=unit){
      c.fillStyle='#11183455'
      c.fillRect(-r,j,w,2);c.fillRect(j,-r,2,h)
      c.fillStyle='#d4d9fa18'
      c.fillRect(-r,j+2,w,1.7);c.fillRect(j+2,-r,1.7,h)
      for(let k=-r;k<=r;k+=unit){
        c.fillStyle='#96a4e156';c.fillRect(j-7,k-.8,14,1.6);c.fillRect(j-.8,k-7,1.6,14)
      }
    }
    c.lineCap='butt'
    function ring(radius,paint,thick=2,start=0,end=tau){
      c.beginPath();c.strokeStyle=paint;c.lineWidth=thick;c.arc(0,0,unit*radius,start,end);c.stroke()
    }
    ring(7.95,'#121731',143)
    ring(7.32,'#131a31',22)
    ring(7.32,'#97acda',3)
    ring(6.86,'#9c95be',2.5)
    ring(4.18,'#b9a3aa',2.1)
    ring(3.96,'#deb576',9)
    ring(3.87,'#deb576',1.8)
    ring(1.08,'#f0bd7b86',2.8)
    ring(.9,'#edbd7c50',6)
    for(let j=0;j<36;j++){
      const t=j*tau/36,b=t+tau/36
      const light=Math.cos(t)>.02
      const hue=light?'#71e3ff':'#ff7c9a'
      c.save();c.rotate(t)
      c.globalCompositeOperation='lighter'
      halo(c,unit*7.62,0,329,211,light?['#30abff48','#326fff0f','#326fff00']:['#ff496850','#e5547816','#ff5b6c00'])
      c.restore()
      ring(7.6,hue,8,t+.009,b-.009)
      ring(6.99,'#bac7e569',7,t+.012,t+.039)
      if(!(j%3)) {
        c.save();c.rotate(t)
        c.fillStyle='#f4d5a2'
        c.beginPath();c.moveTo(3.71*unit,0);c.lineTo(3.91*unit,-12);c.lineTo(3.91*unit,12);c.fill()
        for(let i=-2;i<=2;i++){
          c.fillStyle=i===0?'#e4a86c':'#b9b3c795'
          c.fillRect(4.3*unit,i*18,i===0?67:22,3.5)
        }
        c.restore()
      }
      for(let i=0;i<5;i++)ring(4.052,'#f7d7a298',i?6:13,t+i*tau/180,t+i*tau/180+.0026)
    }
    // A swept pair of wings in brushed brass.
    for(const s of [-1,1]){
      c.save();c.scale(s,1);c.fillStyle='#efc68083'
      for(let i=0;i<3;i++){
        c.beginPath();c.moveTo(6,4+26*i);c.lineTo(155-i*24,-72+27*i)
        c.lineTo(124-i*24,-32+26*i);c.lineTo(6,22+26*i);c.fill()
      }
      c.restore()
    }
    c.save();c.rotate(Math.PI/4);c.fillStyle='#e4c984ad';c.fillRect(-16,-52,29,29);c.restore()
    const pixels=c.getImageData(0,0,w,h),rgba=pixels.data
    for(let k=0;k<rgba.length;k+=4){
      const g=(rand()-.5)*10
      rgba[k]+=g;rgba[k+1]+=g;rgba[k+2]+=g
    }
    c.putImageData(pixels,0,0)
  })
  const matPlane=mesh(new T.CircleGeometry(8.4,144),{map:mat})
  matPlane.rotation.x=-Math.PI/2
  // Draw the perimeter in one batch. Cut out near-camera bars during wide sweeps.
  pos=[];uv=[];index=[]
  const colors=[]
  function bar(a,b,low,high,r,color) {
    const k=pos.length/3,col=new T.Color(color)
    for(const [ang,y] of [[a,low],[b,low],[a,high],[b,high]]){
      pos.push(Math.sin(ang)*r,y,-Math.cos(ang)*r);colors.push(col.r,col.g,col.b)
    }
    index.push(k,k+1,k+2,k+2,k+1,k+3)
  }
  const deck=[]
  for(let j=0;j<36;j++) {
    const a=tau*j/36,b=a+tau/36,r=7.91
    const hue=Math.sin(a+.01)>0?'#5cdbff':'#ff829f'
    bar(a,b,-1.1,.14,r,'#181e39');bar(a,b,.12,.15,r-.008,hue)
    bar(a,b,.58,.641,r,'#20233c');bar(a,b,.601,.616,r-.004,hue)
    bar(a,b,.336,.352,r,'#373858')
    bar(a-.005,b-tau/36+.005,0,.71,r-.024,'#20243d')
    bar(a-.003,a+.003,.465,.702,r-.03,hue)
    if(!(j%3)) {
      bar(a-.006,a+.006,.68,.778,r-.05,hue)
      deck.push([Math.sin(a)*(r-.08),.722,-Math.cos(a)*(r-.08)])
    }
  }
  const rim=new T.BufferGeometry()
  rim.setAttribute('position',new T.Float32BufferAttribute(pos,3))
  rim.setAttribute('color',new T.Float32BufferAttribute(colors,3));rim.setIndex(index)
  const rails=mesh(rim,{vertexColors:true,side:T.DoubleSide})
  rails.material.onBeforeCompile=shader=>{
    shader.vertexShader='varying vec2 world;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n world=position.xz;')
    shader.fragmentShader='varying vec2 world;\n'+shader.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n if(distance(world,cameraPosition.xz)<4.5)discard;')
  }
  const glow=canvas(128,128,c=>{
    halo(c,64,64,64,64,['#ffffffff','#ffffff38','#ffffff0a','#ffffff00'])
    circle(c,64,64,5,'#ffffff')
  })
  const lights=[...deck,...beacons].map((p,i)=>{
    const near=i<deck.length
    const m=new T.Sprite(new T.SpriteMaterial({map:glow,color:near&&p[0]>=0?0x63dfff:0xff5867,
      fog:false,blending:T.AdditiveBlending,depthWrite:false,transparent:true,toneMapped:false}))
    m.position.set(...p);m.scale.setScalar(near ? .86 : .7)
    // A wide orbit can move behind the near rail. Keep its flare out of the lens.
    if(near) m.onBeforeRender=(_renderer,_scene,camera)=>{
      const distance=Math.hypot(camera.position.x-p[0],camera.position.z-p[2])
      m.material.opacity=m.userData.strength*T.MathUtils.smoothstep(distance,4.5,5.75)
    }
    m.userData.strength=.53
    group.add(m);return m
  })
  return time=>{
    for(const [i,s] of lights.entries()) {
      if(i<deck.length)s.userData.strength=.53+.17*Math.cos(time*2.3+i*1.17)
      else s.material.opacity=.14+.8*Math.pow(.5+.5*Math.cos(time*4.7+i*2.2),7)
    }
  }
}
