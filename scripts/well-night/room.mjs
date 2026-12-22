// All dimensions in metres. The audience looks down -Z, with the TV on the north wall.
export function makeRoom(T, scene, screenMap) {
  const tau = 2 * Math.PI
  const group = (name, parent = scene) => {
    const g = new T.Group()
    g.name = name
    parent.add(g)
    return g
  }
  const room = group('Midnight apartment')
  const tv = group('Channel 3 • cabinet and television')
  const gold = 0xdc9e58, walnut = 0x975836, oak = 0xc77c4c
  const dark = 0x151930, blue = 0x254664, trim = 0x427782
  const paint = new Map()
  function material(color, light = false) {
    const key = color + (light ? 'glow' : '')
    if (!paint.has(key)) {
      paint.set(key, light ? new T.MeshBasicMaterial({color, toneMapped:false}) :
        new T.MeshStandardMaterial({color, roughness:.78}))
    }
    return paint.get(key)
  }
  function put(g, geo, color, x,y,z, light = false) {
    const m = new T.Mesh(geo, material(color,light))
    m.position.set(x,y,z)
    g.add(m)
    return m
  }
  // Project the grid of a box onto a smaller box plus a spherical bevel.
  function box(g,c,x,y,z,w,h,d,r = 0,lit = false) {
    const n = r ? 5 : 1
    const geo = new T.BoxGeometry(w,h,d,n,n,n)
    if (r) {
      r = Math.min(w/2,h/2,d/2,r)
      const a = [w,h,d], p = geo.attributes.position, normal = geo.attributes.normal
      const v = new T.Vector3(), dir = new T.Vector3()
      for (let i=0; i<p.count; ++i) {
        v.fromBufferAttribute(p,i)
        for (let j=0; j<3; ++j) {
          const s = 2*v.getComponent(j)/a[j]
          const q = Math.sign(s)
          dir.setComponent(j, q*Math.max(0,(Math.abs(s)-1/n)/(1-1/n)))
          v.setComponent(j,q*(a[j]/2-r))
        }
        dir.normalize()
        v.addScaledVector(dir,r)
        p.setXYZ(i,v.x,v.y,v.z)
        normal.setXYZ(i,dir.x,dir.y,dir.z)
      }
    }
    return put(g,geo,c,x,y,z,lit)
  }
  function ball(g,c,x,y,z,w,h=w,d=w,lit=false) {
    const m=put(g,new T.SphereGeometry(1,16,10),c,x,y,z,lit)
    m.scale.set(w,h,d)
    return m
  }
  function tube(g,c,x,y,z,r,h,b=r,lit=false) {
    return put(g,new T.CylinderGeometry(r,b,h,32),c,x,y,z,lit)
  }
  function rod(g,c,a,b,r) {
    const from = new T.Vector3(...a), to = new T.Vector3(...b)
    const m=tube(g,c,...from.clone().lerp(to,.5).toArray(),r,from.distanceTo(to))
    m.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),to.sub(from).normalize())
    return m
  }
  // Bake each moving part separately. Keep the two walls' trim in its own
  // batches so an exterior reverse angle can look through the near wall.
  function bake(g) {
    g.updateWorldMatrix(true,true)
    const inv = g.matrixWorld.clone().invert()
    const buckets = [[],[],[],[]]
    g.traverse(m=>{
      if (!m.isMesh || m.material.map || m.material.transparent || m===screen) return
      const z=m.matrixWorld.elements[14]
      const batch=m.material.isMeshBasicMaterial?1:g!==room?0:z>2.8?2:z< -2.48?3:0
      buckets[batch].push(m)
    })
    buckets.forEach((list,batch)=>{
      if (!list.length) return
      const unlit=batch===1
      const geo = new T.BufferGeometry()
      const pos = [], nor = [], rgb = [], idx = []
      for (const m of list) {
        const part = m.geometry
        part.applyMatrix4(new T.Matrix4().multiplyMatrices(inv,m.matrixWorld))
        const off = pos.length/3, c = m.material.color
        for (let i=0; i<part.attributes.position.count; i++) rgb.push(c.r,c.g,c.b)
        for (const i of part.index.array) idx.push(i+off)
        pos.push(...part.attributes.position.array)
        nor.push(...part.attributes.normal.array)
        m.removeFromParent()
        part.dispose()
      }
      for (const [name,a] of [['position',pos],['color',rgb],['normal',nor]]) {
        geo.setAttribute(name,new T.Float32BufferAttribute(a,3))
      }
      geo.setIndex(idx)
      const mat=unlit ? new T.MeshBasicMaterial({vertexColors:true,toneMapped:false}) :
        new T.MeshStandardMaterial({vertexColors:true,roughness:.76})
      const mesh=new T.Mesh(geo,mat)
      mesh.receiveShadow=!unlit
      mesh.castShadow=!unlit && g!==room
      if (batch>1) mesh.onBeforeRender=(_r,_s,camera)=>{
        const z=camera.matrixWorld.elements[14]
        const cut=batch===2 ? z>=3.48 : z<=-2.89
        geo.setDrawRange(0,cut?0:Infinity)
      }
      g.add(mesh)
    })
  }
  function plane(g,w,h,mat,x,y,z) {
    const m=new T.Mesh(new T.PlaneGeometry(w,h),mat)
    m.position.set(x,y,z)
    g.add(m)
    return m
  }
  const shadowPixels = new Uint8Array(64*64*4)
  for (let y=0; y<64; y++) for(let x=0;x<64;x++) {
    const r=Math.hypot(x-31.5,y-31.5)/31.5
    shadowPixels.set([6,5,20,Math.round(190*Math.max(0,1-r*r)**2)],(y*64+x)*4)
  }
  const spot=new T.DataTexture(shadowPixels,64,64)
  spot.magFilter=T.LinearFilter
  spot.needsUpdate=true
  const shadowMat=new T.MeshBasicMaterial({map:spot,transparent:true,depthWrite:false})
  function contact(x,z,w,d,y=.001) {
    const m=plane(room,w,d,shadowMat,x,y,z)
    m.rotation.x=-Math.PI/2
    return m
  }
  // The scenery beyond the panes is a single-sided illustrated skyline.
  function skyline(g,x,y,z,w,h,flip) {
    const c=document.createElement('canvas')
    c.width=1024
    c.height=768
    const p=c.getContext('2d')
    const sky=p.createLinearGradient(0,0,0,768)
    for(const [at,value] of [[0,'#070d2c'],[.5,'#1b487d'],[1,'#9492ba']]) sky.addColorStop(at,value)
    p.fillStyle=sky
    p.fillRect(0,0,1024,768)
    let seed=2037
    function rnd() { seed=(seed*16807)%2147483647; return seed/2147483647 }
    for(let i=0;i<92;i++) {
      const a=rnd()*1024, b=rnd()*490, k=rnd()*3
      p.fillStyle=i%6?'#bedaef':'#fff5be'
      p.fillRect(a,b,k,k)
      if(i%7===0) {
        p.fillRect(a-5,b+1,12,1)
        p.fillRect(a+1,b-6,1,14)
      }
    }
    const mx=flip?735:290
    const halo=p.createRadialGradient(mx,197,55,mx,197,207)
    halo.addColorStop(0,'#b6eeff40')
    halo.addColorStop(1,'#8cccff00')
    p.fillStyle=halo
    p.fillRect(0,0,1024,768)
    p.fillStyle='#fff2ba'
    p.beginPath()
    p.arc(mx,197,82,-.58,2.62)
    p.bezierCurveTo(mx+6,257,mx+85,219,mx+68,152)
    p.fill()
    for(let j=0;j<3;j++) for(let a=-5;a<1024;) {
      const b=367+j*94+rnd()*122, d=52+rnd()*92
      p.fillStyle=['#294474','#1c305a','#0b1c38'][j]
      p.fillRect(a,b,d,768-b)
      p.fillRect(a+d/4,b-12,d/3,14)
      if(rnd()<.24)p.fillRect(a+d/3,b-76,3,66)
      for(let u=a+8;u<a+d-10;u+=18) for(let v=b+12;v<750;v+=29) {
        if(rnd()<.58)continue
        p.fillStyle=rnd()>.66?'#ffe39e':'#6490b1'
        p.fillRect(u,v,8,14)
      }
      a+=d+3
    }
    const map=new T.CanvasTexture(c)
    map.colorSpace=T.SRGBColorSpace
    const m=plane(g,w,h,new T.MeshBasicMaterial({map,toneMapped:false}),x,y,z)
    if (flip)m.rotation.y=Math.PI
  }
  const planks=[0x815043,0x855546,0x905c4b,0x875646,0x76483e]
  box(room,0x402d39,0,-.07,.3,8.5,.1,6.9)
  for(let j=0; j<23;j++) for(let i=0;i<5;i++) {
    box(room,planks[(i*3+j*7)%5],-4.75+2.22*i+(j%3)*.64,-.012,-3+j*.3,2.217,.024,.298)
  }
  const wallMat=material(0x245064)
  for(const [z,turn] of [[-3.15,0],[3.75,Math.PI]]) {
    const wall=plane(room,8.5,5,wallMat,0,2.5,z)
    wall.rotation.y=turn
    const side=Math.sign(-z)
    box(room,blue,0,.44,z+side*.023,8.5,.88,.036)
    for(let i=-10;i<=10;i++)box(room,0x346478,i*.41,.47,z+side*.048,.028,.75,.022)
    box(room,trim,0,.9,z+side*.045,8.5,.087,.069)
    box(room,0xbe8651,0,.953,z+side*.045,8.5,.015,.055)
    box(room,0x1a263f,0,.082,z+side*.072,8.5,.16,.076)
    for(let i=-19;i<=19;i++)box(room,0x29586b,i*.22,2.13,z+side*.007,.022,2.34,.006)
  }
  for(const x of [-4.25,4.25]) {
    plane(room,6.9,5,wallMat,x,2.5,.30).rotation.y=-Math.sign(x)*Math.PI/2
    box(room,blue,x,.44,.30,.05,.88,6.9)
    box(room,trim,x,.91,.30,.10,.1,6.9)
  }
  function windowAt(x,z,back) {
    const s=back?-1:1, w=2.06, h=1.5
    skyline(room,x,1.92,z+s*.048,w,h,back)
    for(const dx of [-w/2,0,w/2])box(room,0x614136,x+dx,1.92,z+s*.092,.059,h+.12,.082,.01)
    for(const dy of [-h/2,-.09,h/2])box(room,0x704636,x,1.92+dy,z+s*.094,w+.09,.065,.086,.01)
    box(room,oak,x,1.115,z+s*.134,w+.29,.082,.235,.02)
    rod(room,gold,[x-1.36,2.8,z+s*.18],[x+1.36,2.8,z+s*.18],.023)
    for(const a of [-1,1]) {
      ball(room,gold,x+a*1.37,2.8,z+s*.18,.053)
      for(let j=0;j<5;j++) {
        const tx=x+a*(.89+j*.077)
        const fabric=0x70394d+(j%2)*0x100707
        box(room,fabric,tx,1.84,z+s*(.175+(j%2)*.032),.13,1.91-j*.015,.114,.054)
        tube(room,gold,tx,1.45,z+s*(.175+(j%2)*.032),.087,.046)
      }
    }
  }
  windowAt(-2.35,-3.15,false)
  windowAt(1.38,3.75,true)
  // Oval, double-welt rug. Keep the centre clear for the cast.
  for(const [i,c] of [0x422d46,0xbd704d,0x944852,0xe8ae70,0x964650,0x304962,0x3b6076].entries()) {
    const t=[1,.978,.95,.92,.912,.885,.844][i]
    tube(room,c,0,.004+i*.002,.13,1,.008).scale.set(2.49*t,1,1.884*t)
  }
  for(let i=0;i<44;i++) {
    const a=i*tau/44
    box(room,0xe4a56d,2.29*Math.cos(a),.015,.13+1.74*Math.sin(a),.051,.003,.051).rotation.y=a+.785
  }

  // Low walnut console with vinyl sleeves and a standby receiver.
  for(const x of [-1.08,1.08])for(const z of [-2.71,-2.09])
    tube(tv,walnut,x,.085,z,.055,.17,.042)
  contact(0,-2.43,3.75,1.25)
  box(tv,0x311f2c,0,.283,-2.77,2.48,.305,.035)
  for(const x of [-1.234,-.405,.405,1.234])box(tv,walnut,x,.28,-2.42,.068,.299,.76,.018)
  for(const y of [.15,.421])box(tv,y<.4?walnut:oak,0,y,-2.42,2.61,.072,.86,.027)
  const spines=[0x528794,0xd6644b,0xeabc76,0x283045,0x87536e,0xc06b4d]
  for(const sign of [-1,1]) for(let i=0;i<10;i++){
    const h=.138+(i*13%10)*.005
    box(tv,spines[(i+(sign>0?2:0))%6],sign*(.49+i*.068),.187+h/2,-2.27,.064,h,.317,.006)
  }
  box(tv,dark,0,.247,-2.265,.655,.11,.398,.018)
  box(tv,0x5dd6ca,0,.25,-2.064,.163,.032,.003,0,true)
  // Screen aperture: its four inner edges match the image exactly.
  box(tv,0x643b32,0,1.19,-2.491,2.42,1.39,.637,.106)
  box(tv,oak,0,1.19,-2.241,2.435,1.385,.19,.086)
  box(tv,0x432936,0,1.19,-2.163,2.36,1.31,.078,.032)
  box(tv,0xc49362,0,1.19,-2.143,2.024,1.184,.063,.026)
  box(tv,dark,0,1.19,-2.122,1.998,1.154,.04,.019)
  for(const s of [-1,1]) {
    box(tv,0x2b2230,s*.932,.48,-2.415,.24,.081,.4,.026)
    const x=s*1.085
    box(tv,0x241e2b,x,1.19,-2.13,.153,1.151,.04,.02)
    for(let j=0;j<23;j++)box(tv,0x684941,x,1.036+.03*j,-2.103,.119,.013,.019,.005)
    for(const y of [.764,.924]){
      tube(tv,gold,x,y,-2.093,.064,.05).rotation.x=Math.PI/2
      tube(tv,0x49404a,x,y,-2.063,.051,.019).rotation.x=Math.PI/2
      box(tv,0xedbe76,x,y,-2.05,.012,.088,.012).rotation.z=s*.58
    }
    ball(tv,s>0?0xf98464:0x83fff1,x,.673,-2.099,.014,.014,.008,true)
    const end=[s*.54,2.36,-2.49]
    rod(tv,0x8193a3,[0,1.92,-2.47],end,.011)
    ball(tv,0xe2c799,...end,.024)
  }
  ball(tv,dark,0,1.884,-2.47,.153,.078,.108)
  const screen=plane(tv,1.92,1.08,new T.MeshBasicMaterial({map:screenMap,toneMapped:false}),0,1.19,-2.10)
  screen.name='Live screen • 16:9'
  const glow=new T.PointLight(0x6cdcff,3.3,5.6,1.7)
  glow.position.set(0,1.27,-1.73)
  scene.add(glow)

  // A pleated warm reading light, a record shelf and broad-leaved plants.
  const lx=1.998, lz=-2.23
  contact(lx,lz,1,.7)
  tube(room,walnut,lx,.047,lz,.244,.092,.275)
  tube(room,gold,lx,.104,lz,.16,.036,.195)
  tube(room,gold,lx,.935,lz,.024,1.68)
  ball(room,gold,lx,1.48,lz,.074)
  tube(room,0xffc273,lx,1.777,lz,.235,.51,.406,true)
  for(const y of [1.519,2.03])tube(room,0xbb7040,lx,y,lz,y>2?.242:.413,.022)
  for(let j=0;j<32;j++){
    const a=j*tau/32
    rod(room,0xf0b663,[lx+.234*Math.sin(a),2.029,lz+.234*Math.cos(a)],
      [lx+.405*Math.sin(a),1.52,lz+.405*Math.cos(a)],.005)
  }
  rod(room,gold,[lx-.187,1.6,lz],[lx-.187,1.224,lz],.006)
  ball(room,gold,lx-.187,1.224,lz,.021)
  const lamp=new T.PointLight(0xffa653,4.2,4.6,1.75)
  lamp.position.set(lx,1.49,lz+.04)
  scene.add(lamp)
  function bookcase(x,z,s) {
    contact(x,z,2.48,.92)
    box(room,0x412b33,x,1.04,z-.193*s,1.35,2.07,.035)
    for(const sign of [-1,1])box(room,walnut,x+sign*.675,1.04,z,.065,2.07,.442,.018)
    for(let j=0;j<6;j++){
      const y=.08+j*.39
      box(room,oak,x,y,z,1.39,.048,.46,.011)
      if(j===5) break
      for(let k=0;k<12;k++) {
        const color=spines[(j*7+k*11+Math.floor(k*j/3))%6], h=.183+(j*23+k*43)%14*.01
        const u=x-.565+k*.099
        box(room,color,u,y+.024+h/2,z+s*.02,.091,h,.31)
        box(room,0xc89661,u,y+h*.75,z+s*.178,.079,.013,.009)
      }
    }
  }
  bookcase(3.278,-2.79,1)
  bookcase(-2.54,3.36,-1)
  function plant(x,y,z,size) {
    const pot=group('Fern',room)
    pot.position.set(x,y,z)
    pot.scale.setScalar(size)
    tube(pot,0xbd6450,0,.215,0,.264,.428,.192)
    tube(pot,0xe39562,0,.426,0,.289,.078)
    tube(pot,0x3f2832,0,.466,0,.25,.014)
    for(let j=0;j<14;j++) {
      const a=2.4*j, h=.193+.38*j/14, r=.281-j*.016
      const leaf=ball(pot,[0x277161,0x439063,0x70a66c][j%3],Math.cos(a)*r,h+.436,Math.sin(a)*r,.114,h*1.18,.062)
      leaf.rotation.order='YXZ'
      leaf.rotation.y=Math.PI/2-a
      leaf.rotation.x=Math.atan2(r,h)
    }
  }
  plant(-2.135,0,-1.89,1.04)
  contact(-2.135,-1.89,1.23,.91)
  plant(-2.891,2.05,3.38,.485)
  plant(3.48,2.05,-2.79,.54)
  plant(-1.415,0,3.04,1.286)
  contact(-1.415,3.04,1.28,1.12)
  bake(room)
  bake(tv)

  function chair(x,c,piping) {
    const g=group(x<0?'Damin • swivel':'Wei • swivel')
    g.position.set(x,0,1)
    const metal=0x414259, rubber=0x202235
    for(let j=0;j<5;j++) {
      const a=j*tau/5, dx=.306*Math.cos(a), dz=.306*Math.sin(a)
      rod(g,metal,[0,.156,0],[dx,.105,dz],.029)
      tube(g,metal,dx,.089,dz,.024,.056)
      const wheel=tube(g,rubber,dx,.053,dz,.052,.072)
      wheel.rotation.z=Math.PI/2
      wheel.rotation.y=-a
      const hub=tube(g,gold,dx,.053,dz,.027,.074)
      hub.rotation.copy(wheel.rotation)
    }
    tube(g,metal,0,.183,0,.063,.166)
    tube(g,gold,0,.287,0,.041,.115)
    box(g,rubber,0,.322,0,.54,.058,.442,.027)
    box(g,piping,0,.357,0,.742,.055,.555,.027)
    box(g,c,0,.389,0,.74,.082,.55,.038)
    for (const s of [-1,1])rod(g,metal,[s*.225,.32,.171],[s*.225,.57,.311],.023)
    box(g,piping,0,.683,.315,.738,.41,.113,.054).rotation.x=.095
    box(g,c,0,.682,.313,.73,.399,.148,.072).rotation.x=.095
    for (const s of [-1,1]) {
      ball(g,piping,s*.21,.681,.39,.022,.022,.008)
      box(g,piping,s*.26,.686,.38,.012,.216,.012,.005).rotation.x=.095
    }
    bake(g)
    return g
  }
  const chairs=[chair(-.85,0x287a8b,0x69b9b6),chair(.85,0xa54a60,0xe08879)]
  const contacts=chairs.map(g=>contact(g.position.x,1,1.267,1.16,.023))
  return {chairs,screen,glow,lamp,tv,room,contacts}
}
