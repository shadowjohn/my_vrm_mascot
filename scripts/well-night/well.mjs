// A moonlit theatre inside the TV. The stone lip is at y=.78; r=.54 to .74.
export function makeWell(T, scene) {
  let seed = 36297
  const rand = () => (seed = Math.imul(1664525, seed) + 1013904223 >>> 0) / 4294967296
  const range = (a, b) => a + (b - a) * rand()
  const { PI, sin, cos } = Math
  const tau = PI * 2
  const at = (parent, obj, x=0, y=0, z=0) => {
    obj.position.set(x, y, z)
    parent.add(obj)
    return obj
  }
  const mesh = (parent, geo, mat, ...xyz) => at(parent, new T.Mesh(geo, mat), ...xyz)
  const flat = props => new T.MeshBasicMaterial({toneMapped:false, ...props})
  function paint(w, h, draw) {
    const canvas = document.createElement('canvas')
    canvas.width = w
    canvas.height = h
    draw(canvas.getContext('2d'), w, h)
    const map = new T.CanvasTexture(canvas)
    map.colorSpace = T.SRGBColorSpace
    return map
  }
  scene.background = new T.Color(0x1e1c50)
  // The distant layers form one painted cyclorama. The near lawn, masonry
  // and garden remain separate in depth so an approaching lens sees parallax.
  const hills = paint(2048, 1280, (g,w,h) => {
    const sky = g.createLinearGradient(0,0,0,800)
    for (const [y,c] of [[0,'#0c0d34'],[.23,'#212664'],[.46,'#444592'],[.68,'#9482c2'],[.88,'#709ec4'],[1,'#224962']]) sky.addColorStop(y,c)
    g.fillStyle = sky
    g.fillRect(0,0,w,h)
    const oval = (x,y,rx,ry,c) => {
      g.fillStyle = c
      g.beginPath()
      g.ellipse(x,y,rx,ry,0,0,tau)
      g.fill()
    }
    const poly = (points, c) => {
      g.fillStyle=c
      g.beginPath()
      points.forEach(([x,y])=>g.lineTo(x,y))
      g.closePath()
      g.fill()
    }
    for(let i=0; i<500; i++) {
      const x=rand()*w, y=rand()*592, r=range(.65,2.2)
      oval(x,y,r,r,rand()>.4?'#fff8d6ce':'#bec8ff88')
      if(i%15===0) {
        oval(x,y,1,9,'#fffad6cc')
        oval(x,y,6,1,'#fffad6cc')
      }
    }
    const mx=552, my=366, mr=102
    const halo=g.createRadialGradient(mx,my,50,mx,my,412)
    halo.addColorStop(0,'#ffe08ebf')
    halo.addColorStop(.24,'#f4b67365')
    halo.addColorStop(1,'#df8d6700')
    oval(mx,my,412,412,halo)
    const moon=g.createLinearGradient(mx,my-mr,mx,my+mr)
    moon.addColorStop(0,'#fffde4')
    moon.addColorStop(1,'#ffc76a')
    oval(mx,my,mr,mr,moon)
    for (const [x,y,r] of [[52,-35,17],[24,-56,9],[-38,51,22],[-67,19,8],[-5,61,7]]) {
      oval(mx+x,my+y,r,r,'#dc975432')
    }
    for(const [x,y,l] of [[678,438,420],[311,369,355],[1390,287,339],[1498,340,130],[908,200,250],[1010,523,520]]) {
      oval(x,y,l*.5,5,'#ffd2bf57')
      oval(x+l*.07,y-5,l*.18,9,'#ffd2bf32')
      oval(x-l*.18,y+16,l*.21,2,'#c1c3f487')
    }
    function pine(x,y,s,c) {
      g.fillStyle=c
      g.fillRect(x-s*.018,y-s*.61,s*.036,s*.64)
      for(let j=0;j<4;j++) {
        const u=y-s*(1-j*.18), a=s*(.09+j*.033), b=u+s*.34
        poly([[x,u],[x+a*.58,b-s*.09],[x+a,b],[x+.3*a,b-4],[x,b+1],[x-a,b],[x-a*.48,b-.12*s]],c)
      }
    }
    for (let j=0;j<4;j++) {
      const c=['#655a99','#414381','#25365e','#132444'][j]
      const edges=[]
      for(let x=0;x<=w;x+=16) {
        const q=Math.abs(x-1024)/870
        const y=560+j*64-q*q*185+47*sin(x*.008+4*j)+13*cos(x*.018+j)+range(-6,6)
        edges.push([x,y])
        if(j>=1) pine(x,y+6,range(10,36)*j,c)
      }
      poly([...edges,[w,h],[0,h]],c)
    }
    for (const [x,s] of [[186,550],[323,270],[404,190],[1790,590],[1683,422],[1570,293],[1460,214]]) {
      pine(x,753,s,'#0d1b36')
    }
    for(let i=0;i<65;i++) {
      const x=range(60,2000), y=range(570,709)
      oval(x,y,range(15,180),range(1,6),'#78bdd815')
    }
  })
  mesh(scene,new T.PlaneGeometry(9,5.625),flat({map:hills}),0,.55,-3.40)
  const lawn=paint(1024,1024,(g,w,h)=>{
    const grad=g.createLinearGradient(0,0,0,h)
    grad.addColorStop(0,'#152342')
    grad.addColorStop(.46,'#205465')
    grad.addColorStop(.65,'#18445a')
    grad.addColorStop(1,'#09152c')
    g.fillStyle=grad
    g.fillRect(0,0,w,h)
    for(let i=0;i<800;i++) {
      g.fillStyle=rand()<.5?'#10314e88':'#72cca226'
      g.beginPath()
      g.ellipse(rand()*w,rand()*h,range(2,25),range(1,4),0,0,tau)
      g.fill()
    }
  })
  mesh(scene,new T.PlaneGeometry(9,6.64),flat({map:lawn}),0,0,0).rotation.x=-PI/2
  const well=at(scene,new T.Group())
  well.name='Moonwell'
  const shade=paint(128,128,g=>{
    const grad=g.createRadialGradient(64,64,0,64,64,64)
    grad.addColorStop(0,'#07122efe')
    grad.addColorStop(.56,'#08162bdc')
    grad.addColorStop(.66,'#0d1e3ea5')
    grad.addColorStop(1,'#09193400')
    g.fillStyle=grad
    g.fillRect(0,0,128,128)
  })
  mesh(well,new T.PlaneGeometry(2.3,2.15),flat({map:shade,transparent:true,depthWrite:false}),0,.004,0).rotation.x=-PI/2
  const mortar=flat({color:0x1a2741,side:T.DoubleSide})
  mesh(well,new T.CylinderGeometry(.624,.63,.54,64,1,true),mortar,0,.272,0)
  mesh(well,new T.CylinderGeometry(.681,.681,.196,64,1,true),mortar,0,.656,0)
  // Batch all stone wedges into a single mesh. Two bevels around the top and
  // bottom catch the blue light even when the well is tiny in a wide shot.
  const pos=[], col=[]
  const put=(p,c)=>{pos.push(...p); col.push(c.r,c.g,c.b)}
  const tri=(p,q,r,c)=>{put(p,c);put(q,c);put(r,c)}
  const quad=(p,q,r,s,c)=>{tri(p,q,r,c);tri(p,r,s,c)}
  const finish=(parent,mat)=>{
    const geo=new T.BufferGeometry()
    geo.setAttribute('position',new T.Float32BufferAttribute(pos,3))
    geo.setAttribute('color',new T.Float32BufferAttribute(col,3))
    geo.computeVertexNormals()
    pos.length=col.length=0
    return mesh(parent,geo,mat)
  }
  const palette=[0x8691a4,0x7f8baf,0x7281a1,0x687b90,0x7287aa,0x8e91ae,0x657391]
  for(let n=0;n<4;n++) {
    const crown=n===3, count=crown?12:15, step=tau/count
    let edge=-.17+n*.29
    const origin=edge
    for(let i=0;i<count;i++) {
      const a=edge+.006
      edge=origin+(i+1)*step+(i+1===count?0:range(-.042,.042))
      const b=edge-.006
      const r=crown?.74:range(.645,.661)
      const y=n*.18+.003, top=crown?.78:(n+1)*.18-.003
      const color=new T.Color(palette[Math.floor(rand()*palette.length)]).multiplyScalar(crown?1.35:.78)
      const profile=[
        [.54,y+.025],[.56,y],[r-.025,y],[r,y+.024],
        [r,top-.03],[r-.009,top-.012],[r-.031,top],[.558,top],[.54,top-.024],
      ]
      const ring=angle=>profile.map(([radius,height])=>[radius*sin(angle),height,radius*cos(angle)])
      const left=ring(a), right=ring(b)
      let start=left
      for(let j=1;j<=5;j++) {
        const stop=j===5?right:ring(a+(b-a)*j/5)
        for(let k=0;k<profile.length;k++) {
          const m=(k+1)%profile.length
          quad(start[k],stop[k],stop[m],start[m],color)
        }
        start=stop
      }
      for(let j=1;j<profile.length-1;j++) {
        tri(left[0],left[j],left[j+1],color)
        tri(right[j+1],right[j],right[0],color)
      }
    }
  }
  finish(well,new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide}))
  const water=flat({color:0x65e4e6})
  mesh(well,new T.CircleGeometry(.544,64),water,0,.427,0).rotation.x=-PI/2
  function leaf(x,y,z,dx,dy,dz,r,c){
    const u=[x,y,z], v=[x+dx,y+dy,z+dz]
    const p=[x+dx*.56-r,y+dy*.56,z+dz*.56], q=[p[0]+2*r,p[1],p[2]]
    quad(u,p,v,q,new T.Color(c))
  }
  function bloom(x,y,z,r,pigment){
    for(let k=0;k<5;k++){
      const a=k*tau/5
      const tip=[x+r*cos(a),y+r*sin(a),z]
      const p=[x+r*.59*cos(a-.55),y+r*.59*sin(a-.55),z+.002]
      const q=[x+r*.59*cos(a+.55),y+r*.59*sin(a+.55),z+.002]
      quad([x,y,z],p,tip,q,new T.Color(pigment))
    }
    quad([x-r*.32,y,z+.004],[x,y+r*.32,z+.004],[x+r*.32,y,z+.004],[x,y-r*.32,z+.004],new T.Color(0xffdc69))
  }
  for(let n=0;n<25;n++) {
    const a=rand()*tau, h=n%3===0?.54:rand()*.53
    for(let j=0;j<8;j++){
      const u=a+range(-.18,.18)
      leaf(.674*sin(u),h+rand()*.06,.674*cos(u),sin(u)*.03,-range(.03,.13),cos(u)*.03,.025,rand()<.5?0x196565:0x387b78)
    }
  }
  finish(well,flat({side:T.DoubleSide,vertexColors:true}))
  for(let i=0;i<245;i++){
    const x=range(-2.8,2.8),z=range(-2.9,.64)
    if(Math.hypot(x,z)<.76 || (Math.abs(x)<.74&&z>-.2)) continue
    const deep=z<-1
    const h=range(.085,deep?.45:.25)
    for(let j=0;j<10;j++){
      const color=deep?(rand()<.5?0x164355:0x102f47):(rand()<.5?0x258383:0x115463)
      leaf(x+range(-.08,.08),0,z,range(-.14,.14),h*range(.47,1.17),range(-.06,.06),range(.012,.04),color)
    }
    if(!deep&&rand()>.52){
      leaf(x,0,z,0,h+.02,0,.007,0x469690)
      bloom(x,h+.01,z+.01,range(.025,.054),rand()<.6?0xd6d1fd:0xe0a1c9)
    }
  }
  finish(scene,flat({side:T.DoubleSide,vertexColors:true}))
  const glow=paint(128,128,g=>{
    const grad=g.createRadialGradient(64,64,0,64,64,64)
    grad.addColorStop(0,'#ffffff')
    grad.addColorStop(.075,'#fffffdfa')
    grad.addColorStop(.125,'#ffffff72')
    grad.addColorStop(.28,'#ffffff32')
    grad.addColorStop(1,'#ffffff00')
    g.fillStyle=grad
    g.fillRect(0,0,128,128)
  })
  const spark=(parent,c)=>at(parent,new T.Sprite(new T.SpriteMaterial({
    map:glow, color:c, blending:T.AdditiveBlending, transparent:true, depthWrite:false, toneMapped:false,
  })))
  const flies=Array.from({length:25},(_,i)=>{
    const x=range(.79,2.18)*(i%2?1:-1)
    return {fly:spark(scene,0xffeb6e), x,y:range(.19,1.23),z:range(-1.2,.63),a:rand()*tau}
  })
  const wick=at(well,new T.PointLight(0x4ffffe,.35,1.45,1.8),0,.72,.03)
  const aura=spark(well,0x4be8ff)
  aura.position.set(0,.81,.07)
  aura.scale.set(2.22,1.11,1)
  at(scene,new T.HemisphereLight(0xe0e8ff,0x8496d4,1.47))
  at(scene,new T.DirectionalLight(0xffe6c3,1.59),-2.2,4,2.3)
  at(scene,new T.DirectionalLight(0x76caff,2.39),2.3,2,-3.1)
  function update(t) {
    const rise=Math.min(1,Math.max(0,(t-4)/1.4))
    const intensity=(.36+.64*rise)*(.96+.12*sin(t*4)+.05*sin(t*7))
    wick.intensity=.43*intensity
    aura.material.opacity=.57*intensity
    for(const {fly,x,y,z,a} of flies) {
      const blink=.6+.38*sin(2.7*t+a*5)
      fly.position.set(x+.083*sin(1.12*t+a),y+.091*sin(1.7*t+a*3),z+.067*cos(t*.83+a))
      fly.material.opacity=blink
      fly.scale.setScalar(.08+blink*.115)
    }
  }
  update(0)
  return {update,well}
}
