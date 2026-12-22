// All dimensions in metres. Actors play toward +Z, opposite the kitchen.
export function makeLiving(T, scene) {
  const tau = 2 * Math.PI
  const group = (name, parent = scene) => {
    const g = new T.Group()
    g.name = name
    parent.add(g)
    return g
  }
  const room = group('Top floor sunroom')
  const tv = group('Channel 3 • cabinet and television')
  const gold = 0xdc9e58, walnut = 0x944f31, oak = 0xcb8551
  const dark = 0x151930, blue = 0x254664, trim = 0x65a79a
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
    const n = r ? Math.min(w,h,d)<.08 ? 3 : 5 : 1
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
    const m=put(g,new T.SphereGeometry(1,12,8),c,x,y,z,lit)
    m.scale.set(w,h,d)
    return m
  }
  function tube(g,c,x,y,z,r,h,b=r,lit=false) {
    return put(g,new T.CylinderGeometry(r,b,h,24),c,x,y,z,lit)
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
      const batch=m.material.isMeshBasicMaterial?1:g!==room?0:z>3.9?2:z< -2.48?3:0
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
        const cut=batch===2 ? z>=4.02 : z<=-3.02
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
    shadowPixels.set([48,20,31,Math.round(155*Math.max(0,1-r*r)**2)],(y*64+x)*4)
  }
  const spot=new T.DataTexture(shadowPixels,64,64)
  spot.magFilter=T.LinearFilter
  spot.needsUpdate=true
  const shadowMat=new T.MeshBasicMaterial({map:spot,transparent:true,depthWrite:false})
  function contact(x,z,w,d,y=.001,g=room) {
    const m=plane(g,w,d,shadowMat,x,y,z)
    m.rotation.x=-Math.PI/2
    return m
  }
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
  function officeChair(c,piping) {
    const g=group('Damin • swivel')
    g.position.set(1.4,0,.38)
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
    for (const part of g.children) part.geometry.rotateY(Math.PI)
    g.rotation.y=0
    return g
  }
  // Broad window with an uninterrupted central pane for the cleaning shot.
  const cream=0xffe2b8, milk=0xfff4db, mint=0x68bca6, teal=0x336d72
  const tomato=0xe75839, brass=0xe5ab50, steel=0xaac3cc, honey=0xffbd42
  const spine=[0x206e79,0xf76640,0x347db1,0xe79837,0xffe0a3,0x519e89]
  function backdrop(){
    const c=document.createElement('canvas')
    c.width=1280;c.height=1100
    const p=c.getContext('2d')
    const gradient=p.createLinearGradient(0,0,0,c.height)
    gradient.addColorStop(0,'#67c2ec');gradient.addColorStop(.52,'#bde6ff')
    gradient.addColorStop(.85,'#ffe0ae');gradient.addColorStop(1,'#fff5cb')
    p.fillStyle=gradient;p.fillRect(0,0,c.width,c.height)
    function circle(x,y,r,color){
      p.fillStyle=color;p.beginPath();p.arc(x,y,r,0,tau);p.fill()
    }
    const halo=p.createRadialGradient(240,170,69,240,170,370)
    halo.addColorStop(0,'#fff5b0d0');halo.addColorStop(1,'#fff9c000')
    circle(240,170,370,halo);circle(240,170,76,'#fffee4')
    for(const [x,y,r] of [[376,230,31],[810,109,55],[-57,378,78],[632,462,29],[1066,307,67],[420,490,35]]){
      for(let j=0;j<6;j++){
        const a=r*(.45+.64*Math.sin(Math.PI*j/5))
        circle(x+j*r*.91,y-a*.64,a,'#fffcf1')
      }
      p.fillRect(x,y-.26*r,r*4.6,r*.4)
    }
    let seed=186
    function rand(){seed=(seed*16807)%2147483647;return seed/2147483647}
    for(let layer=0;layer<3;layer++)for(let x=-5;x<1280;){
      const w=78+rand()*96,y=535+143*layer+177*rand()
      p.fillStyle=['#a7c8dc','#769fba','#5a849f'][layer]
      p.fillRect(x,y,w,1100-y);p.fillRect(x+.3*w,y-24,.42*w,28)
      if(rand()>.76)p.fillRect(x+.43*w,y-91,6,96)
      p.fillStyle=['#c4dfeb','#94bad0','#80a8be'][layer]
      p.fillRect(x,y,.81*w,1100-y)
      for(let i=x+9;i<x+w*.71;i+=22)for(let j=y+10;j<1090;j+=36){
        p.fillStyle=rand()>.73?'#fff2cd':'#739db286';p.fillRect(i,j,14,22)
      }
      x+=w+3
    }
    for(let i=0;i<66;i++){
      const x=rand()*1280
      circle(x,1050-70*rand()-190*Math.abs(x-640)/640,76+rand()*98,i%2?'#779f80':'#88bf90')
    }
    p.fillStyle='#fff9eb2e'
    for(const x of [360,525,1190]){
      p.beginPath();p.moveTo(x,0);p.lineTo(x+74,0);p.lineTo(x-470,1100);p.lineTo(x-544,1100);p.fill()
    }
    const map=new T.CanvasTexture(c)
    map.colorSpace=T.SRGBColorSpace
    return plane(room,2.38,2.12,new T.MeshBasicMaterial({map,toneMapped:false}),-3.45,1.64,-3.25)
  }
  const windowPane=backdrop()
  const wood=[0xd78c54,0xde9d5e,0xd49960,0xe2ab73,0xe1a467]
  box(room,0x8f573e,0,-.052,.46,9.83,.1,8.16)
  for(let j=0;j<29;j++)for(let i=0;i<6;i++){
    const x=-6.16+i*2.12+(j%4)*.51
    box(room,wood[(j*7+i*3)%5],x,-.013,-3.17+j*.268,2.114,.026,.263)
    if((i+j)%3===0)box(room,0xc68753,x+.35,.0001,-3.11+j*.268,.94,.001,.004)
  }
  plane(room,9.82,5.3,material(cream),0,2.6,-3.30)
  plane(room,9.82,5.3,material(cream),0,2.6,4.32).rotation.y=Math.PI
  for(const s of [-1,1]){
    plane(room,7.62,5.3,material(0xffd5a8),s*4.9,2.6,.51).rotation.y=-s*Math.PI/2
    box(room,oak,s*4.88,.077,.51,.063,.153,7.62)
    box(room,0xe9a065,s*4.882,.68,.51,.04,.032,7.62)
  }
  for(const z of [-3.26,4.28])box(room,oak,0,.072,z,9.82,.14,.051)
  for(const x of [-4.65,-2.25])box(room,oak,x,1.64,-3.202,.081,2.22,.095,.016)
  for(const y of [.553,2.18,2.706])box(room,oak,-3.45,y,-3.192,2.45,.065,.096,.015)
  for(const x of [-4.06,-2.84])box(room,oak,x,2.444,-3.185,.052,.52,.072,.012)
  box(room,0xf6b569,-3.45,.531,-3.091,2.59,.08,.32,.021)
  rod(room,brass,[-4.83,2.87,-3.09],[-2.079,2.87,-3.09],.023)
  for(const s of [-1,1]){
    ball(room,brass,-3.45+s*1.36,2.87,-3.09,.055)
    for(let j=0;j<5;j++){
      const x=-3.45+s*(.961+j*.075)
      const z=-3.022-j%2*.037
      box(room,j%2?0xf58e4e:0xffac68,x,1.61,z,.126,2.578-j*.021,.135,.055)
      tube(room,0xffdf8d,x,1.27,z,.095,.079)
      box(room,cream,x,.47,z+.074,.102,.024,.012)
    }
  }
  // Amber upholstery with a tufted back and a thin woven rug.
  const sofa=group('Honey couch')
  for(const x of [-2.34,.46])for(const z of [-.671,-.043])tube(sofa,walnut,x,.104,z,.05,.203,.068)
  contact(-.94,-.25,4.85,1.66,.022,sofa)
  box(sofa,0xb44c2a,-.94,.204,-.348,3.148,.184,.83,.082)
  box(sofa,0xd86d31,-.94,.488,-.735,3.114,.713,.245,.114)
  for(const x of [-1.94,-.93,.08]){
    box(sofa,0xfe9a3f,x,.342,-.342,1.0,.166,.788,.068)
    box(sofa,0xffaa46,x,.623,-.639,1.0,.454,.263,.116).rotation.x=-.12
    for(const s of [-1,1])ball(sofa,0xe18431,x+.24*s,.677,-.519,.029,.029,.014)
    box(sofa,0xffca72,x,.316,.049,.912,.012,.014,.006)
  }
  for(const x of [-2.493,.62])box(sofa,0xf48a35,x,.413,-.324,.166,.431,.824,.078)
  for(const [i,col] of [0x356775,0xfff3bc,0xd8724c,0xfbda8f,0x397d87,0x548f98].entries()){
    const t=[1,.98,.969,.949,.91,.891][i]
    tube(room,col,-.17,.002+i*.002,.54,1,.005).scale.set(3.23*t,1,1.603*t)
  }
  for(let j=0;j<58;j++){
    const a=tau*j/58
    box(room,0xc77341,-.17+2.994*Math.cos(a),.011,.54+1.491*Math.sin(a),.032,.002,.032).rotation.y=.785
  }
  // Tiled backsplash, enamel hob and real inset sink.
  const cx=1.48
  box(room,0xc2b89c,cx,1.09,-3.28,7.03,1.23,.054)
  for(let j=0;j<6;j++)for(let k=0;k<20;k++){
    box(room,[0xf6f0ce,0xfff7e2,0xfaf0d6,0xefe8d2][(j*7+k*3)%4],-1.97+k*.357+j%2*.176,.729+.178*j,-3.237,.351,.173,.044,.009)
  }
  box(room,teal,.4,.31,-2.911,4.69,.585,.672,.042)
  box(room,0x365a57,.4,.05,-2.951,4.68,.1,.6)
  for(let j=0;j<6;j++){
    const x=-1.57+j*.782
    box(room,mint,x,.335,-2.55,.771,.49,.061,.026)
    box(room,0x76c9b0,x,.33,-2.514,.687,.408,.022,.01)
    box(room,brass,x,.474,-2.469,.198,.036,.042,.012)
    if(j===0||j===5)box(room,0xd8e9cc,x,.349,-2.419,.283,.275,.046,.019)
  }
  for(const [a,b] of [[-2.018,-.415],[.415,2.835]]){
    box(room,milk,(a+b)/2,.612,-2.88,b-a,.076,.809,.019)
  }
  for(const z of [-3.199,-2.556])box(room,milk,0,.612,z,.84,.076,.163,.015)
  box(room,0x536e7f,0,.614,-2.88,.842,.057,.504,.026)
  box(room,0x76bcc4,0,.639,-2.88,.78,.012,.44,.006)
  for(const z of [-3.125,-2.635])box(room,steel,0,.645,z,.853,.028,.025,.01)
  for(const x of [-.413,.413])box(room,steel,x,.645,-2.88,.029,.028,.5,.01)
  tube(room,0x639494,0,.669,-3.184,.081,.046)
  tube(room,steel,0,.799,-3.184,.031,.273)
  rod(room,steel,[-.105,.77,-3.184],[.05,.77,-3.184],.029)
  tube(room,steel,-.121,.812,-3.184,.018,.12)
  const curve=new T.CatmullRomCurve3([new T.Vector3(0,.898,-3.184),new T.Vector3(0,1.051,-3.13),new T.Vector3(0,1.063,-2.94),new T.Vector3(0,.938,-2.85)])
  put(room,new T.TubeGeometry(curve,20,.027,12),steel,0,0,0)
  tube(room,0x51697a,0,.935,-2.85,.033,.054)
  for(let i=0;i<2;i++){
    const x=-.72+.097*i,h=.197+.051*i
    box(room,i?0xffcb50:0x3da999,x,.65+h/2,-3,.093,h,.102,.032)
    tube(room,cream,x,.65+h,-3,.021,.049)
    box(room,milk,x+.01,.683+h,-3,.086,.027,.03,.011)
    ball(room,cream,x,.724,-2.941,.029,.044,.006)
  }
  for(let j=0;j<4;j++)tube(room,j%2?milk:0xbfd9c7,-1.112,.665+.026*j,-2.826,.157,.031,.127)
  for(let j=0;j<3;j++){
    const x=-1.858+.17*j
    tube(room,[0x995745,tomato,0xeab548][j],x,.79,-3.035,.078,.283)
    tube(room,walnut,x,.947,-3.035,.081,.047)
    box(room,cream,x,.786,-2.96,.107,.089,.014,.006)
  }
  // Shelves, cups and hanging copper pans.
  for(let j=0;j<5;j++){
    const x=-1.585+j*.834
    box(room,teal,x,1.978,-3.035,.845,.763,.49,.035)
    box(room,j%2?0x91d2ad:0x85c7a8,x,1.981,-2.779,.819,.733,.071,.023)
    box(room,j%2?0x9cdebd:0x98d6b4,x,1.978,-2.741,.715,.628,.024,.011)
    ball(room,brass,x+.293,1.737,-2.707,.036)
  }
  box(room,oak,.18,2.381,-3.03,4.59,.085,.58,.026)
  box(room,walnut,-1.11,1.11,-3.1,1.57,.057,.244,.018)
  for(let j=0;j<5;j++){
    const x=-1.714+j*.291
    tube(room,spine[j],x,1.228,-3.075,.091,.182,.068)
    tube(room,cream,x,1.315,-3.075,.093,.018)
    tube(room,0x855541,x,1.327,-3.075,.071,.009)
    put(room,new T.TorusGeometry(.047,.013,8,20),spine[j],x+.085,1.229,-3.071)
  }
  rod(room,brass,[.439,1.445,-3.089],[1.812,1.445,-3.089],.015)
  for(let j=0;j<4;j++){
    const x=.574+j*.333
    put(room,new T.TorusGeometry(.044,.009,8,18),gold,x,1.42,-3.083).rotation.y=1.57
    box(room,walnut,x,1.313,-3.089,.047,.218,.059,.021)
    if(j===1||j===2){
      tube(room,0x973c26,x,1.109,-3.097,.141,.047).rotation.x=Math.PI/2
      tube(room,0xdd7036,x,1.109,-3.064,.13,.036).rotation.x=Math.PI/2
    }else ball(room,oak,x,1.112,-3.09,.066,.107,.021)
  }
  box(room,0x374a54,1.139,.67,-2.828,1.014,.039,.567,.019)
  for(const x of [.89,1.39])tube(room,0x627582,x,.705,-2.82,.182,.033)
  tube(room,tomato,.905,.824,-2.816,.18,.227,.162)
  for(const s of [-1,1])box(room,walnut,.905+s*.199,.877,-2.816,.119,.044,.067,.019)
  ball(room,tomato,.905,.934,-2.816,.183,.055,.183)
  tube(room,gold,.905,.939,-2.816,.184,.018)
  ball(room,walnut,.905,1,-2.816,.043)
  for(let j=0;j<2;j++)box(room,j?0xb46334:oak,2.354+j*.191,.881,-3.118+j*.074,.33,.475,.061,.029).rotation.z=.21-j*.53
  tube(room,milk,2.093,.723,-2.771,.228,.137,.112)
  for(let j=0;j<5;j++){
    const a=j*2.39
    ball(room,j%2?honey:tomato,2.093+.107*Math.cos(a),.788+j*.016,-2.77+.095*Math.sin(a),.087)
  }
  // Retro two-door fridge with magnets, a postcard and a memo.
  contact(3.37,-2.641,1.71,1.27)
  box(room,0x903f2b,3.38,.991,-2.697,1.075,1.965,1.058,.109)
  for(const [y,h] of [[.667,1.238],[1.653,.681]]){
    box(room,0xe66141,3.38,y,-2.143,1.077,h,.224,.095)
    box(room,cream,2.982,y+(y<1?.287:-.101),-1.989,.055,.302,.076,.026)
  }
  for(const [x,y,tilt,col] of [[3.285,1.59,.16,cream],[3.63,1.018,-.08,milk],[3.377,.704,.13,0xffdc69]]){
    const card=group('Memo',room)
    card.position.set(x,y,-2.019);card.rotation.z=tilt
    box(card,col,0,0,0,.234,.284,.021,.01)
    if(y>1.5){
      box(card,0x86cef0,0,.022,.012,.194,.178,.009)
      ball(card,honey,.046,.052,.021,.04,.04,.008)
      box(card,0x5aad78,0,-.035,.023,.19,.055,.008)
    }else for(let j=0;j<4;j++)box(card,0xc47c54,-.004,.052-j*.046,.014,.145-j*.01,.009,.005)
    ball(card,y>1.5?mint:tomato,0,.131,.025,.042,.042,.024)
  }
  // A pendulum-style kitchen clock.
  for(const [r,z,color] of [[.29,-3.223,oak],[.254,-3.176,milk]])tube(room,color,2.334,1.987,z,r,.079).rotation.x=Math.PI/2
  for(let i=0;i<12;i++){
    const a=i*tau/12
    box(room,walnut,2.334+.21*Math.sin(a),1.987+.21*Math.cos(a),-3.121,.014,.031,.009).rotation.z=-a
  }
  for(const [x,y] of [[.14,-.041],[-.07,.163]])rod(room,teal,[2.334,1.987,-3.11],[2.334+x,1.987+y,-3.11],.011)
  ball(room,tomato,2.334,1.987,-3.095,.021)
  // Compact bookcase, plants and warm cone lamp.
  for(let j=0;j<4;j++){
    const y=.098+j*.364
    box(room,oak,4.367,y,-2.614,.837,.047,.468,.021)
    if(j===3)break
    for(let i=0;i<8;i++){
      const h=.217+(i*7+j)%8*.014,x=4.057+i*.086
      box(room,spine[(j+i*5)%6],x,y+.022+h/2,-2.56,.082,h,.299,.008)
      box(room,cream,x,y+h*.84,-2.409,.065,.014,.008)
    }
  }
  for(const x of [3.954,4.745])box(room,walnut,x,.6,-2.614,.048,1.2,.479,.023)
  for(const [x,y,z,s] of [[4.352,1.219,-2.596,.74],[-4.586,0,-1.915,.95],[-1.61,2.444,-3.002,.42],[4.11,0,1.86,1.18],[-4.466,0,2.665,1.15],[3.355,1.998,-2.58,.344]]){
    plant(x,y,z,s);if(!y)contact(x,z,s*1.27,s)
  }
  const lx=3.346,lz=-.64
  contact(lx,lz,1.28,.81)
  tube(room,walnut,lx,.047,lz,.25,.092,.267)
  tube(room,gold,lx,.944,lz,.024,1.825)
  tube(room,0xffb44f,lx,1.727,lz,.232,.496,.405,true)
  for(const y of [1.478,1.979])tube(room,oak,lx,y,lz,y<1.5?.41:.24,.025)
  for(let j=0;j<24;j++){
    const dx=Math.cos(tau*j/24),dz=Math.sin(tau*j/24)
    rod(room,0xffdf99,[lx+.233*dx,1.97,lz+.233*dz],[lx+.408*dx,1.48,lz+.408*dz],.006)
  }
  // Open-front walnut media stand. Local +Z points at the players.
  tv.position.set(0,0,2.75);tv.rotation.y=Math.PI
  contact(0,0,3.81,.89,.001,tv)
  for(const s of [-1,1])for(const z of [-.38,.129])tube(tv,walnut,1.15*s,.09,z,.043,.18)
  for(const y of [.134,.346])box(tv,oak,0,y,-.126,2.879,.06,.739,.025)
  for(const x of [-1.39,-.4,.4,1.39])box(tv,walnut,x,.23,-.129,.043,.204,.699,.014)
  box(tv,0x30313e,0,.219,.036,.635,.095,.321,.035)
  box(tv,0x80f4eb,0,.221,.202,.172,.016,.009,0,true)
  for(const s of [-1,1]){
    box(tv,dark,s*.766,.4,-.072,.265,.05,.416,.024)
    for(let j=0;j<9;j++)box(tv,spine[j%6],s*(.521+.094*j),.234,.048,.087,.133,.322,.009)
    box(tv,teal,s*1.24,.578,-.014,.209,.416,.258,.041)
    for(const dy of [-.07,.079])tube(tv,dark,s*1.24,.58+dy,.109,.069,.025).rotation.x=Math.PI/2
  }
  box(tv,0x282e3f,0,1,-.074,2.083,1.189,.139,.043)
  const screen=plane(tv,2,1.125,new T.MeshBasicMaterial({toneMapped:false}),0,1,0)
  screen.name='Game monitor'
  box(tv,0x71ffd4,.952,.424,-.001,.044,.008,.008,0,true)
  const chair=officeChair(0x287a8b,0x69b9b6)
  const chairShade=contact(1.4,.38,1.246,1.196,.021)
  bake(sofa);bake(room);bake(tv)
  return {chair,sofa,screen,chairShade,windowPane,tv}
}
