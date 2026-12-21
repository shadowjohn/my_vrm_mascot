import * as T from 'three'
import {performer} from './step.mjs'
const {PI,sin,cos,min,max,abs,pow}=Math,tau=2*PI
const V=(...a)=>new T.Vector3(...a)
const ease=(t,a,b)=>T.MathUtils.smoothstep(t,a,b)
const lerp=T.MathUtils.lerp
const solid=(color,extras={})=>new T.MeshBasicMaterial({color,...extras})
const soft=(color,extras={})=>new T.MeshStandardMaterial({color,roughness:.54,...extras})
const starGeo=(k=.8)=>{
 const path=new T.Shape()
 path.moveTo(0,1)
 path.quadraticCurveTo(.12,.13,k,0);path.quadraticCurveTo(.12,-.13,0,-1)
 path.quadraticCurveTo(-.12,-.13,-k,0);path.quadraticCurveTo(-.12,.13,0,1)
 return new T.ShapeGeometry(path,12)
}
function mapFor(w,h,fn){
 const c=document.createElement('canvas');c.width=w;c.height=h
 fn(c.getContext('2d'),w,h)
 const m=new T.CanvasTexture(c);m.colorSpace=T.SRGBColorSpace
 return m
}
const fade=(g,x,y,r,stops)=>{
 const f=g.createRadialGradient(x,y,0,x,y,r)
 for(const [t,c] of stops)f.addColorStop(t,c)
 g.fillStyle=f;g.fillRect(x-r,y-r,2*r,2*r)
}
function studio(scene){
 let seed=1967
 const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
 const add=(mesh,x,y,z,group=scene)=>{mesh.position.set(x,y,z);group.add(mesh);return mesh}
 const mesh=(geom,mat,...args)=>add(new T.Mesh(geom,mat),...args)
 const disc=(r,y,h,c)=>mesh(new T.CylinderGeometry(r,r,h,180),c,0,y,0)
 const ring=(r,w,y,c)=>{const m=mesh(new T.RingGeometry(r,r+w,200),solid(c),0,y,0);m.rotation.x=-PI/2;return m}
 const sky=mapFor(8,1024,(g,w,h)=>{
   const l=g.createLinearGradient(0,0,0,h)
   for(const [stop,col] of [[0,'#0a1d37'],[.36,'#103459'],[.66,'#337894'],[.89,'#72c3cb'],[1,'#ffc795']])l.addColorStop(stop,col)
   g.fillStyle=l;g.fillRect(0,0,w,h)
 })
 const halo=mapFor(128,128,(g)=>fade(g,64,64,64,[[0,'#ffffffff'],[.1,'#fff9'],[.32,'#fff3'],[1,'#fff0']]))
 const sprite=(col,x,y,z,s,o,group=scene)=>{
   const m=add(new T.Sprite(new T.SpriteMaterial({map:halo,color:col,blending:T.AdditiveBlending,opacity:o,transparent:true,depthWrite:false})),x,y,z,group)
   m.scale.setScalar(s);return m
 }
 scene.background=new T.Color(0x102c50)
 mesh(new T.CylinderGeometry(7,7,7.8,160,1,true),solid(0xffffff,{side:T.BackSide,map:sky}),0,3.3,0)
 const stars=[],pips=[],stripes=[],bars=[],drops=[]
 const diamond=starGeo(),dot=new T.CircleGeometry(1,12)
 for(let i=0;i<314;i++){
   const a=rand()*tau,r=3.4+rand()*2.6,y=.12+rand()*4.5,s=(i<44?.038+rand()*.082:.005+rand()*.014)
   const m=mesh(i<44?diamond:dot,solid([0xffedab,0xfff6e1,0x72f1ec,0xffc995][i%4]),r*sin(a),y,-r*cos(a))
   m.rotation.y=-a
   stars.push({m,s,y,a:rand()*tau,r:i<44})
 }
 // Backlit bands on two different walls give the rear shot its own stage.
 for(const [theta,r] of [[0,2.33],[PI,2.45],[PI/2,2.9],[-PI/2,2.9]]){
   const wall=add(new T.Group(),r*sin(theta),0,-r*cos(theta))
   wall.rotation.y=-theta
   const main=abs(sin(theta))<.1
   const colors=main?[0xffeaaf,0xffaa76,0xff6b68,0xd64f70]:[0xffebaf,0x84eee4,0x48bfc8,0x218da9]
   for(let k=0;k<4;k++){
     const radius=1.47+k*.091,mat=solid(colors[k])
     const arc=mesh(new T.RingGeometry(radius,radius+.075,144,1,0,PI),mat,0,.65,-.012*k,wall)
     for(const side of [-1,1])mesh(new T.BoxGeometry(.075,.7,.03),mat,side*(radius+.0375),.302,-.012*k,wall)
   }
   for(let j=0;j<=40;j++){
     const a=j*PI/40
     const bulb=mesh(dot,solid(0xfff3cf),cos(a)*1.39,.65+sin(a)*1.39,.01,wall)
     bulb.scale.setScalar(.0145);pips.push({m:bulb,idx:j})
     if(j%3===1)sprite(0xffd19c,cos(a)*1.39,.65+sin(a)*1.39,.022,.58,.46,wall)
   }
   for(let j=-20;j<=20;j++){
     const x=j*.086
     const bar=mesh(new T.BoxGeometry(.055,1,.07),solid(0x83e0e1),x,0,.08,wall)
     bars.push({bar,i:j})
   }
 }
 // Recessed brass rim, fine grooves and radial floor colour.
 disc(8,-.158,.06,solid(0x174966))
 disc(1.74,-.105,.20,soft(0x155174))
 disc(1.745,-.055,.028,solid(0xffc674))
 const floor=mapFor(1024,1024,(g,w,h)=>{
   fade(g,512,512,760,[[0,'#c8eeed'],[.22,'#92d5d8'],[.54,'#4ea2b8'],[.68,'#246481'],[1,'#12517b']])
   g.lineWidth=1.35
   for(let i=0;i<48;i++){
     const a=i*tau/48
     g.strokeStyle='#13678447'
     g.beginPath();g.moveTo(512+cos(a)*243,512+sin(a)*243);g.lineTo(512+cos(a)*464,512+sin(a)*464);g.stroke()
   }
   for(const [r,w,c] of [[169,1.5,'#f4ffff88'],[241,2,'#fffdcfbb'],[250,1,'#3591a8aa'],[378,2,'#c3fafc88'],[462,6,'#fff5c6'],[481,5,'#ff9e76']]){
     g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.arc(512,512,r,0,tau);g.stroke()
   }
 })
 const top=mesh(new T.CircleGeometry(1.74,192),solid(0xffffff,{map:floor}),0,0,0)
 top.rotation.x=-PI/2
 ring(1.705,.02,.0005,0xfff6d1)
 // Stacked speakers, with moving cones and brass bezels.
 for(let j=0;j<8;j++){
   const a=(j+.5)*tau/8,x=2.21*sin(a),z=-2.21*cos(a)
   const grp=add(new T.Group(),x,0,z);grp.rotation.y=-a
   const box=(w,h,d,c,x,y,z)=>mesh(new T.BoxGeometry(w,h,d),c,x,y,z,grp)
   box(.46,.87,.35,soft(0x163653),0,.275,0)
   box(.415,.812,.03,solid(0x11304a),0,.275,.169)
   for(const [height,r] of [[.16,.173],[.525,.104]]){
     mesh(new T.TorusGeometry(r,.009,10,56),solid(0xffb277),0,height,.204,grp)
     mesh(new T.TorusGeometry(r*.82,.017,10,56),soft(0x26608b),0,height,.197,grp)
     const cone=mesh(new T.SphereGeometry(r*.50,24,14),soft(0x446b83),0,height,.194,grp)
     stripes.push(cone)
   }
   for(let k=0;k<3;k++)box(.112,.017,.02,solid(k===0?0xfbd794:0x6fe8e0),(k-1)*.135,.693,.167)
   const lamp=sprite(j%2?0x5edaff:0xffbb82,x,.74,z,1.01,.48)
   pips.push({m:lamp,idx:j})
 }
 for(let i=0;i<74;i++){
   const a=rand()*tau, r=1.25+rand()*1.44
   const m=mesh(new T.PlaneGeometry(.021,.049),solid([0xffc962,0xff8878,0x9af4ed,0xffedc3][i%4],{side:T.DoubleSide}),r*sin(a),0,-r*cos(a))
   drops.push({m,a,x:r*sin(a),t:rand()*.7,v:.9+rand()*1.05})
 }
 const smap=mapFor(192,192,(g)=>fade(g,96,96,96,[[0,'#123248ce'],[.4,'#14405e82'],[1,'#205a7c00']]))
 const shadows=[0,1,2].map(i=>{
   const m=mesh(new T.PlaneGeometry(1,1),solid(0xffffff,{map:smap,depthWrite:false,transparent:true}),0,.002,0)
   m.rotation.x=-PI/2
   return m
 })
 return (t,actor,flight)=>{
   const beat=pow(.5+.5*cos(tau*2*t),4)
   stars.forEach(({m,y,a,s,r})=>{
     m.position.y=y+.046*sin(a+t*1.1)
     m.scale.setScalar(s*(.9+.33*sin(a+t*3)+.11*beat))
     if(r)m.rotation.z=.22*sin(t+a)
   })
   pips.forEach(({m,idx})=>{const k=pow(.5+.5*cos(tau*t*2-idx*.47),2);if(m.isSprite)m.material.opacity=.24+.39*k;else m.scale.setScalar(.012+.009*k)})
   bars.forEach(({bar,i})=>{
     bar.scale.y=.32+(.5+.5*sin(t*8+i*.59))*(.23+.075*sin(t*4-i*.34))+.092*beat
     bar.position.y=bar.scale.y*.5-.158
   })
   stripes.forEach(m=>m.scale.z=.44+.36*beat)
   drops.forEach(({m,a,x,t:wait,v})=>{
     const u=t-11.2-wait
     m.visible=u>=0&&u*v<2.85
     if(!m.visible)return
     m.position.x=x+.21*sin(4*u+a)
     m.position.y=2.87-u*v
     m.rotation.set(a+4*u,2*a+6*u,-a-3.4*u)
   })
   const hips=actor.joints.hips.getWorldPosition(V())
   shadows[0].position.set(hips.x-.055,.001,hips.z-.046)
   shadows[0].scale.set(1.44,.83,1);shadows[0].material.opacity=.34-flight*.65
   for(let j=0;j<2;j++){
     const s=j?'left':'right',p=actor.joints[s+'Foot'].getWorldPosition(V()).lerp(actor.joints[s+'Toes'].getWorldPosition(V()),.41)
     const sh=shadows[j+1]
     sh.position.set(p.x,.002,p.z)
     sh.material.opacity=min(.87,.87*pow(2,-max(0,p.y-.052)*17))
     sh.scale.set(.36,.42,1)
   }
 }
}

export async function setup(width,height,vrm,stance){
 const show=await performer(vrm,stance)
 const {actor,seek}=show
 const scene=new T.Scene()
 const camera=new T.PerspectiveCamera(28,width/height,.04,26)
 const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
 renderer.setSize(width,height,false)
 scene.add(actor.root)
 const key=new T.DirectionalLight(0xfff5e7,1.28)
 key.position.set(-3,4,4)
 const rim=new T.DirectionalLight(0xfff0d9,1.16);rim.position.set(2,3,-4)
 scene.add(key,rim,new T.HemisphereLight(0xf9fdff,0xf9e3d8,1.12))
 const update=studio(scene)
 const motion=(t,mode)=>{
   const hips=actor.joints.hips.getWorldPosition(V())
   let angle=-11+23*ease(t,0,4),cy=.821,eye=1.06,height=2.11-.045*ease(t,0,4)+.114*Math.pow(Math.sin(PI*ease(t,1.65,2.6)),2),follow=.64,dist=4.25
   if(t>=4&&t<6){
    angle=24-36*ease(t,3.7,6.3);height=1.35-.12*ease(t,4,6);cy=1.11;eye=1.32;follow=.82
   }else if(t>=6&&t<8){
    angle=133+62*ease(t,5.6,8.4);height=1.223;cy=1.141;eye=1.40;follow=.84
   }else if(t>=8&&t<10.5){
    angle=21-46*ease(t,8,10.5);height=2.035;eye=.87;cy=.828;follow=.67
   }else if(t>=10.5&&t<12){
    angle=-10+27*ease(t,10.38,12.2);eye=.63+.20*ease(t,10.45,11.85);cy=.907;height=2.22
   }else if(t>=12){
    angle=-21+29*ease(t,12,15.3);eye=1.01+.27*ease(t,13.7,15.96)
    cy=.828+.232*ease(t,13.72,15.7);height=2.07-.747*ease(t,13.72,15.7);follow=.7
   }
   if(mode!=='cut'){
     angle=mode==='back'?180:mode==='side'?82:typeof mode==='number'?mode:0
     eye=1.07;cy=.865;follow=.57;height=2.16
   }
   const a=angle*PI/180
   const target=V(hips.x*follow,cy,0)
   // Film through the opening in the front half of the circular set.
   camera.near=dist-1.08
   camera.position.set(dist*sin(a)+target.x,eye,dist*cos(a))
   camera.lookAt(target)
   camera.fov=2*Math.atan(height/(2*dist))*180/PI
   camera.updateProjectionMatrix()
 }
 function draw(t,mode='cut',active=true){
   const {flight}=seek(t,active)
   update(t,actor,flight);motion(t,mode)
   renderer.render(scene,camera)
   return renderer.domElement
 }
 return Object.assign(draw,{show,camera,scene,renderer,motion})
}
