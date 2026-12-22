// A small observatory for three. All distances in metres, with the window to the left.
export function makeBedroom(T,scene){
  const {sin,cos,PI,pow,abs,max,min,exp}=Math
  const vec=(...args)=>new T.Vector3(...args)
  const room=new T.Group(),bed=new T.Group()
  room.name='Bedtime • observatory'
  bed.name='Moonbeam • triple bed'
  scene.add(room,bed)
  let seed=1994
  const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
  const wood=0x9b5b48, honey=0xe7a96c, deep=0x442e45, cream=0xffe1ab
  const jade=0x488b96, cherry=0xc75e57, gold=0xffb957, indigo=0x393b74, ink=0x17213c
  const mats=new Map()
  function mesh(g,geo,col,x=0,y=0,z=0){
    if(typeof col==='number'){
      if(!mats.has(col))mats.set(col,new T.MeshStandardMaterial({color:col,roughness:.82}))
      col=mats.get(col)
    }
    const m=new T.Mesh(geo,col)
    m.position.set(x,y,z);g.add(m)
    return m
  }
  function box(g,c,x,y,z,w,h,d,r=0){
    const n=r?5:1,geo=new T.BoxGeometry(w,h,d,n,n,n)
    if(r){
      const half=[w/2,h/2,d/2], v=vec(), normal=vec(), a=geo.attributes
      r=min(...half,r)
      for(let i=0;i<a.position.count;i++){
        v.fromBufferAttribute(a.position,i)
        for(let j=0;j<3;j++){
          const s=v.getComponent(j)/half[j],l=Math.sign(s)
          normal.setComponent(j,l*max(0,abs(s)-1/n))
          v.setComponent(j,l*(half[j]-r))
        }
        normal.normalize()
        v.addScaledVector(normal,r)
        a.position.setXYZ(i,v.x,v.y,v.z)
        a.normal.setXYZ(i,normal.x,normal.y,normal.z)
      }
    }
    return mesh(g,geo,c,x,y,z)
  }
  function oval(g,c,x,y,z,w,h=w,d=w){
    const m=mesh(g,new T.SphereGeometry(1,22,15),c,x,y,z)
    m.scale.set(w,h,d)
    return m
  }
  function tube(g,c,x,y,z,r,h,b=r){
    return mesh(g,new T.CylinderGeometry(r,b,h,26),c,x,y,z)
  }
  function star(g,x,y,z,r,c,rot=0){
    const p=new T.Shape()
    for(let i=0;i<10;i++){
      const a=2*PI*i/10+rot, l=r*(i%2?.5:1)
      p[i?'lineTo':'moveTo'](l*sin(a),l*cos(a))
    }
    p.closePath()
    return mesh(g,new T.ExtrudeGeometry(p,{depth:r*.18,bevelThickness:.08*r,bevelSize:.07*r,bevelSegments:2}),c,x,y,z)
  }
  function tex(w,h,draw){
    const cvs=document.createElement('canvas')
    cvs.width=w;cvs.height=h
    draw(cvs.getContext('2d'),w,h)
    const t=new T.CanvasTexture(cvs)
    t.colorSpace=T.SRGBColorSpace;t.anisotropy=4
    return t
  }
  const ambientOcclusion=new T.MeshBasicMaterial({
    map:tex(128,128,c=>{
      const g=c.createRadialGradient(64,64,0,64,64,64)
      g.addColorStop(0,'#120c24ed');g.addColorStop(.42,'#170e2dab');g.addColorStop(1,'#170d2c00')
      c.fillStyle=g;c.fillRect(0,0,128,128)
    }),transparent:true,depthWrite:false,opacity:.7
  })
  function shadow(g,x,y,z,w,d){
    const m=mesh(g,new T.PlaneGeometry(w,d),ambientOcclusion,x,y,z)
    m.rotation.x=-PI/2
    return m
  }
  // Walls, wainscot and wooden floor
  box(room,0x4f608a,0,2.4,-1.76,8.96,5,.12)
  box(room,0x31406a,0,.346,-1.666,8.85,.69,.08)
  box(room,0x8f7990,0,.715,-1.624,8.86,.06,.09,.02)
  box(room,wood,0,.066,-1.63,8.84,.126,.113,.018)
  for(let i=0;i<26;i++)box(room,0x384e7c,i*.35-4.38,.38,-1.62,.026,.5,.04)
  for(const s of [-1,1]){
    box(room,0x445382,s*4.46,2.45,1.6,.12,5,6.66)
    box(room,wood,s*4.37,.066,1.6,.13,.13,6.66)
  }
  for(let i=0;i<28;i++)box(room,[0x9d674f,0xa36e57,0xaf7757,0x935e4e][i%4],0,-.028,-1.57+.248*i,8.86,.056,.245)
  oval(room,0x4e4e83,.14,.006,1.29,2.47,.014,1.53)
  oval(room,0xaca8c5,.14,.012,1.29,2.38,.014,1.46)
  oval(room,0x65688d,.14,.018,1.29,2.35,.012,1.43)
  shadow(room,0,.031,.14,5.66,4.32)

  // A field of stars and window lights behind the curtains.
  const night=tex(1024,832,(c,w,h)=>{
    const sky=c.createLinearGradient(0,0,0,h)
    sky.addColorStop(0,'#0f193c');sky.addColorStop(.65,'#384894');sky.addColorStop(1,'#886790')
    c.fillStyle=sky;c.fillRect(0,0,w,h)
    const disc=(x,y,r,col)=>{c.beginPath();c.arc(x,y,r,0,PI*2);c.fillStyle=col;c.fill()}
    for(let i=0;i<193;i++)disc(rand()*w,rand()*h,rand()*2.1,'#e5f6ff')
    const moon=c.createRadialGradient(344,237,24,344,237,260)
    moon.addColorStop(0,'#a9cfff97');moon.addColorStop(1,'#80bdff00')
    c.fillStyle=moon;c.fillRect(0,0,w,h)
    disc(340,220,98,'#fff1be');disc(381,185,88,'#3c5092')
    for(let i=0;i<4;i++){
      const x=rand()*w,y=rand()*178+330
      for(let j=0;j<3;j++){
        c.fillStyle='#9eace12f';c.beginPath();c.ellipse(x+66*j,y-8*j,90,10+rand()*19,0,0,2*PI);c.fill()
      }
    }
    for(let k=0;k<3;k++){
      for(let x=-20;x<w;){
        const wide=48+rand()*98, y=405+185*rand()+k*89
        c.fillStyle=['#293867','#1a2751','#111c3d'][k];c.fillRect(x,y,wide,h)
        if(rand()<.37)c.fillRect(x+wide*.6,y-45,5,59)
        for(let v=y+13;v<h;v+=25)for(let u=x+11;u<x+wide-15;u+=19){
          if(rand()<.42){c.fillStyle=rand()<.7?'#ffcb78':'#84b5ef';c.fillRect(u,v,9,12)}
        }
        x+=wide+1
      }
    }
  })
  const wx=-2.315
  mesh(room,new T.PlaneGeometry(2.55,2.08),new T.MeshBasicMaterial({map:night,toneMapped:false}),wx,1.976,-1.672)
  for(const y of [.935,3.02])box(room,honey,wx,y,-1.59,2.74,.085,.196,.02)
  for(const x of [wx-1.29,wx,wx+1.29])box(room,0x895c56,x,1.98,-1.603,.065,2.05,.11,.01)
  box(room,wood,wx,1.64,-1.603,2.62,.045,.1)
  box(room,honey,wx,3.17,-1.434,3.42,.058,.058,.026)
  for(const s of [-1,1]){
    for(let k=0;k<5;k++){
      const x=wx+s*(1.065+k*.107)
      const f=oval(room,k%2?0x655686:0x766398,x,1.96,-1.422-k%2*.035,.106,1.22,.085)
      f.rotation.z=-s*.108
    }
    box(room,gold,wx+s*1.267,1.62,-1.304,.52,.074,.043,.018)
  }
  // Headboard frame, mattress, three plump pillows
  for(const x of [-1.65,1.65])for(const z of [-.81,1.37])tube(bed,wood,x,.127,z,.098,.25,.072)
  box(bed,wood,0,.256,.285,3.73,.224,2.63,.084)
  box(bed,honey,0,.329,.285,3.76,.078,2.67,.038)
  box(bed,0xffe0c7,0,.455,.285,3.62,.23,2.53,.113)
  box(bed,wood,0,.807,-.946,3.76,.92,.166,.08)
  box(bed,honey,0,1.234,-.937,3.78,.097,.19,.047)
  box(bed,0x675484,0,.909,-.84,3.48,.616,.16,.08)
  for(const s of [-1,1]){
    oval(bed,honey,1.79*s,1.272,-.95,.084)
    star(bed,1.744*s,1.055,-.776,.082,gold,.2*s)
  }
  for(const s of [-1,0,1]){
    const x=s*1.04
    const p=box(bed,0xafa2bf,x,.887,-.593,.979,.726,.301,.149)
    p.rotation.set(-.24,.077*s,-.043*s)
    const front=box(bed,s===0?0xc6bde4:0xd2cbdc,x,.889,-.535,.988,.737,.285,.139)
    front.rotation.copy(p.rotation)
    const f=box(bed,0xece1e8,x,.898,-.508,.988,.718,.278,.138)
    f.rotation.copy(p.rotation)
    shadow(bed,x,.575,-.21,1.27,1.18)
  }
  // Quilt motif follows the fabric over laps, along the cuff and down the sides.
  const cloth=tex(2048,1184,(c,w,h)=>{
    const fill=c.createLinearGradient(0,0,0,h)
    fill.addColorStop(0,'#5061a7');fill.addColorStop(.7,'#4c66ac');fill.addColorStop(1,'#787abd')
    c.fillStyle=fill;c.fillRect(0,0,w,h)
    for(let j=0;j<10;j++)for(let i=0;i<16;i++){
      c.save();c.translate(i*144+(j%2)*72,j*138);c.rotate(rand()*.94-.47)
      c.fillStyle=['#b9c9f0','#fff0ae','#cbc7e1'][j%3]
      if((i*3+j)%7===0){
        c.beginPath();c.arc(0,0,29,0,PI*2);c.fill()
        c.beginPath();c.ellipse(0,0,47,10,0,0,PI*2)
        c.lineWidth=5;c.strokeStyle='#80a5e2';c.stroke()
      }else{
        const r=11+rand()*15
        c.beginPath()
        for(let m=0;m<10;m++){
          const rr=m%2?r*.447:r
          c.lineTo(rr*sin(m*PI/5),rr*cos(m*PI/5))
        }
        c.closePath();c.fill()
      }
      c.fillStyle='#9ebdec';c.beginPath();c.arc(62,50,5,0,2*PI);c.fill();c.restore()
    }
    c.fillStyle='#99bde0';c.fillRect(0,h*.879,w,h*.124)
    c.fillStyle='#dae1fa';c.fillRect(0,h*.89,w,9)
    c.fillStyle='#f8dda0';c.fillRect(0,h*.881,w,5)
  })
  const N=168,M=88,quilt=new T.PlaneGeometry(1,1,N,M), attr=quilt.attributes
  const fold=(u,v)=>{
    const q=(u-.5)*4.36,j=abs(q), edge=max(0,(j-1.77)/.41), foot=max(0,(v-.782)/.218)
    const x=q-Math.sign(q)*(.41*edge-.147*sin(edge*1.38))
    const t=cos(x*2*PI/1.04)
    const z=.048+.054*t*(1-v)+1.96*v-.42*foot+.086*sin(foot*1.42)
    const cuff=.028*exp(-pow((v-.048)/.074,2))-.020*exp(-pow((v-.124)/.016,2))
    const lumps=(.078+.058*t)*exp(-pow((v-.133)/.36,2))
    const wrinkles=(.014*sin(x*21+v*5)+.011*cos(x*37-v*11))*(1-v*.63)
    const y=.717+.031*cos(v*4.2)+lumps+cuff+wrinkles-.056*min(1,j*j*j*j*.127)
      -.393*pow(max(edge,foot),1.14)-.063*min(edge,foot)
    return vec(x, y, z)
  }
  for(let j=0;j<=M;j++)for(let i=0;i<=N;i++){
    const k=j*(N+1)+i,v=j/M,p=fold(i/N,v)
    attr.position.setXYZ(k,p.x,p.y,p.z);attr.uv.setXY(k,i/N,v)
  }
  quilt.computeVertexNormals()
  mesh(bed,quilt,new T.MeshStandardMaterial({map:cloth,roughness:.94,side:T.DoubleSide})).name='Saturn • draped duvet'
  const edge=Array.from({length:N+1},(_,i)=>fold(i/N,0))
  mesh(bed,new T.TubeGeometry(new T.CatmullRomCurve3(edge),168,.031,10,false),0xd8e6f5)
  // A rounded, closed cuff reveals no empty space from the headboard angle.
  const tucked=new T.PlaneGeometry(1,1,N,8)
  for(let j=0;j<=8;j++)for(let i=0;i<=N;i++){
    const p=edge[i],f=j/8
    tucked.attributes.position.setXYZ(j*(N+1)+i,p.x,p.y-.26*f,p.z-.024*sin(PI*f))
  }
  tucked.computeVertexNormals()
  mesh(bed,tucked,new T.MeshStandardMaterial({color:0x86abc8,side:T.DoubleSide,roughness:.93}))

  // Reading light with a dimmable fabric shade.
  const tx=-2.36
  shadow(room,tx,.018,-.21,1.52,1.14)
  for(let k=0;k<2;k++){
    const y=.23+k*.28
    box(room,wood,tx,y,-.22,.77,.29,.68,.045)
    box(room,k?honey:0xc67d56,tx,y,.12,.713,.24,.048,.024)
    oval(room,cream,tx,y,.153,.044,.044,.034)
  }
  box(room,honey,tx,.69,-.22,.842,.078,.74,.038)
  shadow(room,tx,.732,-.22,.54,.47)
  tube(room,indigo,tx,.795,-.24,.15,.136,.189)
  tube(room,gold,tx,.944,-.24,.034,.234)
  const bulb=new T.MeshStandardMaterial({color:0xffce93,emissive:0xffac54,emissiveIntensity:.72,side:T.DoubleSide})
  const shade=mesh(room,new T.CylinderGeometry(.173,.31,.366,44,1,true),bulb,tx,1.203,-.24)
  shade.name='Glow • reading shade'
  for(const [y,r] of [[1.385,.176],[1.018,.312]])tube(room,honey,tx,y,-.24,r,.016)
  star(room,tx,1.435,-.24,.058,gold)
  const lamp=new T.PointLight(0xffb46f,1.2,3.7,1.64)
  lamp.position.set(tx,1.194,.052);scene.add(lamp)
  // Star garland above the bed
  for(let k=0;k<8;k++){
    const x=-.85+.31*k,h=.35+.22*sin(k*2.19),z=-1.494+.057*sin(k)
    tube(room,honey,x,2.67-h/2,z,.0046,h)
    oval(room,cream,x,2.766-h,z,.02)
    star(room,x,2.67-h,z,k%2?.076:.101,k%3?gold:cream,.75*sin(k*1.45))
  }
  box(room,honey,.214,2.697,-1.551,2.51,.078,.276,.031)
  for(let k=0;k<7;k++){
    const h=.24+rand()*.23,x=-.841+k*.099
    box(room,[jade,cherry,indigo,cream][k%4],x,2.736+h/2,-1.533,.096,h,.195,.009)
    box(room,gold,x,2.796,-1.433,.076,.013,.006)
  }
  // Right-hand reading nook and a sleepy little bear.
  const bx=3.482
  box(room,wood,bx,.995,-1.32,1.243,1.975,.537,.066)
  for(let k=0;k<4;k++){
    const y=.13+.454*k
    box(room,deep,bx,y+.234,-1.054,1.085,.394,.037)
    box(room,0xbd7d61,bx,y,-1.005,1.177,.081,.22,.017)
    if(k!==2)for(let j=0;j<9;j++){
      const x=bx-.472+.116*j,h=.222+.155*rand()
      box(room,[jade,cherry,indigo,honey,0x9b82b8][(k+j)%5],x,y+.042+h/2,-.975,.108,h,.201,.014)
      box(room,cream,x,y+.122,-.872,.084,.014,.006)
    }
  }
  const bear=(x,y,z)=>{
    const fur=0xc3895c,blush=0xf7ae82
    oval(room,fur,x,y+.194,z,.182,.206,.144)
    oval(room,cream,x,y+.182,z+.081,.123,.152,.098)
    for(const s of [-1,1]){
      oval(room,fur,x+s*.188,y+.247,z,.073,.132,.072).rotation.z=s*.327
      oval(room,fur,x+s*.134,y+.092,z+.106,.097,.109,.101)
      oval(room,blush,x+s*.134,y+.092,z+.181,.063,.072,.043)
      oval(room,fur,x+s*.15,y+.601,z,.108)
      oval(room,blush,x+s*.15,y+.601,z+.062,.068)
    }
    oval(room,fur,x,y+.464,z,.231,.202,.183)
    for(const s of [-1,1])oval(room,ink,x+s*.091,y+.502,z+.169,.019,.023,.014)
    oval(room,cream,x,y+.424,z+.154,.102,.081,.066)
    oval(room,deep,x,y+.446,z+.224,.031,.023,.017)
    for(const s of [-1,1])oval(room,cherry,x+s*.057,y+.299,z+.138,.069,.044,.032).rotation.z=s*.26
  }
  bear(bx,1.98,-1.28)
  // Red finned toy rocket on the shelf.
  for(const [x,y,z] of [[.984,2.737,-1.554],[3.54,1.08,-.905]]){
    oval(room,cream,x,y+.168,z,.089,.167,.09)
    tube(room,cherry,x,y+.309,z,.014,.128,.082)
    for(const s of [-1,1])oval(room,cherry,x+s*.073,y+.084,z,.043,.089,.046).rotation.z=s*.213
    oval(room,honey,x,y+.192,z+.08,.052,.055,.021)
    oval(room,jade,x,y+.192,z+.092,.037,.038,.022)
  }
  // The clock is a quarter past ten.
  const cx=2.21,cy=2.132
  for(const [r,col,z] of [[.315,honey,-1.63],[.284,deep,-1.601],[.265,cream,-1.59]]){
    tube(room,col,cx,cy,z,r,.075).rotation.x=PI/2
  }
  for(let k=0;k<12;k++){
    const a=k*PI/6
    box(room,indigo,cx+.218*sin(a),cy+.218*cos(a),-1.544,.019,k%3?.026:.048,.01,.004).rotation.z=-a
  }
  box(room,ink,cx+.097,cy,-1.531,.198,.021,.022,.009)
  box(room,ink,cx-.062,cy+.037,-1.528,.145,.029,.022,.011).rotation.z=-.54
  oval(room,cherry,cx,cy,-1.505,.024)
  box(room,cream,2.25,1,-1.627,.196,.262,.092,.033)
  // Flatten static painted details, retaining UV fabrics and moving controls.
  function batch(g){
    const pos=[],norm=[],col=[],idx=[]
    for(const m of g.children.slice()){
      if(!m.isMesh||!mats.has(m.material.color.getHex())||m.material.map||
         m.material===bulb||m.material.side===T.DoubleSide)continue
      m.updateMatrix()
      const geo=m.geometry.applyMatrix4(m.matrix),a=geo.attributes,c=m.material.color,o=pos.length/3
      for(let i=0;i<a.position.count;i++){
        pos.push(a.position.getX(i),a.position.getY(i),a.position.getZ(i))
        norm.push(a.normal.getX(i),a.normal.getY(i),a.normal.getZ(i))
        col.push(c.r,c.g,c.b)
      }
      for(let i=0;i<(geo.index?.count??a.position.count);i++)idx.push(o+(geo.index?geo.index.getX(i):i))
      m.removeFromParent();geo.dispose()
    }
    const geo=new T.BufferGeometry()
    for(const [name,arr] of [['position',pos],['normal',norm],['color',col]])geo.setAttribute(name,new T.Float32BufferAttribute(arr,3))
    geo.setIndex(idx)
    mesh(g,geo,new T.MeshStandardMaterial({vertexColors:true,roughness:.83}))
  }
  batch(room);batch(bed)
  for(const m of mats.values())m.dispose()
  const switches=box(room,0xe0b89b,2.25,1,-1.557,.115,.174,.064,.016)
  switches.name='Reading light • switch'
  return {lamp,bulb,switches,bed,room}
}
