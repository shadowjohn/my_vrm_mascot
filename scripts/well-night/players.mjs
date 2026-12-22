import * as T from 'three'
import {loadComicModel} from '../../js/HayamaModel.js'
import {CAST} from '../../js/ComicCharacterRecipe.js'
import {poseHayamaHands} from '../../js/HayamaHands.js'
import {applyHayamaFace} from '../../js/HayamaFace.js'

const {sin,cos,PI,abs,max,min}=Math
const V=(...args)=>new T.Vector3(...args)
export const sat=x=>max(0,min(1,x))
export const ease=(x,a,b)=>{const u=sat((x-a)/(b-a));return u*u*(3-2*u)}
export const bump=(x,c,r)=>ease(abs(x-c),r,0)
export const line=(t,keys)=>{
  for(let i=1;i<keys.length;i++)if(t<=keys[i][0])
    return T.MathUtils.lerp(keys[i-1][1],keys[i][1],ease(t,keys[i-1][0],keys[i][0]))
  return keys.at(-1)[1]
}
const blink=(t,starts)=>max(...starts.map(k=>bump(t,k,.098)))
const sides=[['left',1],['right',-1]]
const up=v=>v.normalize()
const aim=(a,b)=>new T.Quaternion().setFromUnitVectors(up(a),up(b))
export async function actor(id){
  const v=await loadComicModel(CAST.find(p=>p.id===id))
  const root=new T.Group()
  root.add(v.scene)
  const b=k=>v.humanoid.getNormalizedBoneNode(k)
  const raw=k=>v.humanoid.getRawBoneNode(k)
  // Preserve the original VRM files. Only the ghost's stage costume is dyed.
  if(id==='abao'){
    v.scene.traverse(m=>{
      if(!m.isSkinnedMesh)return
      for(const a of [].concat(m.material)){
        if(a.isOutline)continue
        const light=/Workwear(Canvas|Cotton|Rib)|PantsCanvas|WorkwearDenim/.test(m.name)
        const dark=/Workwear(Pleat|Fold|Ink|Stitch|Seam)|Pants(Pleat|Fold|Stitch)/.test(m.name)
        if(light||dark){
          a.color.set(light?0xe8f6ff:0x92b7d5)
          a.shadeColorFactor?.set(light?0xacd0e9:0x758cbf)
        }
      }
    })
  }
  function limb(side,s,upper,lower,wrist){
    const x=V(s,0,0),q=aim(x,V(...upper)),fore=aim(x,V(...lower))
    b(side+'UpperArm').quaternion.copy(q)
    b(side+'LowerArm').quaternion.copy(q.invert().multiply(fore))
    b(side+'Hand').rotation.set(wrist,0,0)
  }
  // Lift the centre of each closed eyelid into a laughing crescent for the last shot.
  const eyes=[]
  v.scene.traverse(m=>{
    if(!m.isSkinnedMesh||!m.name.startsWith('UpperLids'))return
    const pos=m.geometry.attributes.position
    const xs=Array.from({length:pos.count},(_,i)=>Math.abs(pos.getX(i)))
    const lo=Math.min(...xs),hi=Math.max(...xs)
    const original=pos.array.slice()
    eyes.push(enabled=>{
      for(let i=0;i<pos.count;i++){
        const u=2*(xs[i]-lo)/(hi-lo)-1
        pos.setY(i,original[3*i+1]+(enabled?.023*(1-u*u)-.006:0))
      }
      pos.needsUpdate=true
    })
  })
  return {id,v,b,raw,root,limb,eyes}
}
const mix=(a,b,f)=>a.map((x,i)=>x+(b[i]-x)*f)
// Two-bone reach in the shoulder parent's frame. An outward elbow keeps
// each palm on the near lip instead of sending it through the masonry.
function grip(p,n,s,goal,weight){
  if(!weight)return
  const upper=p.b(n+'UpperArm'),fore=p.b(n+'LowerArm'),wrist=p.b(n+'Hand')
  const v=upper.parent.worldToLocal(p.root.localToWorld(goal)).sub(upper.position)
  const a=fore.position.length(),b=wrist.position.length()
  const d=max(abs(a-b)+.001,min(a+b-.0001,v.length()))
  v.normalize()
  const pole=V(s,.14,-.44)
  pole.addScaledVector(v,-pole.dot(v)).normalize()
  const x=(d*d+a*a-b*b)/(2*d)
  const elbow=v.clone().multiplyScalar(x).addScaledVector(pole,Math.sqrt(max(0,a*a-x*x)))
  const one=aim(fore.position.clone(),elbow.clone())
  const two=aim(wrist.position.clone(),v.multiplyScalar(d).sub(elbow))
  upper.quaternion.slerp(one,weight)
  fore.quaternion.slerp(one.invert().multiply(two),weight)
  wrist.quaternion.slerp(two.invert().multiply(aim(V(s,0,0),V(s*.22,-.26,1))),weight)
}
function finish(p,dt,restart){
  p.root.updateWorldMatrix(true,true)
  if(restart){
    p.v.humanoid.update()
    p.root.updateWorldMatrix(true,true)
    p.v.springBoneManager?.reset()
  }
  p.v.update(dt)
  p.root.updateWorldMatrix(true,true)
}

export function castSeats(Tscene,chairs,d,w){
  return [d,w].map((p,i)=>{
    const pivot=new T.Group(), core=new T.Group()
    pivot.add(core); core.position.y=-.71
    Tscene.add(pivot)
    const seat=chairs[i]
    core.add(seat)
    seat.position.set(0,0,0)
    core.add(p.root)
    p.root.scale.setScalar(1.19)
    return {pivot,core,p,seat}
  })
}
export function seated(r,t,dt,restart){
  const {pivot,p,seat}=r
  const {root,v,b,limb}=p
  const male=p.id==='damin',side=male?-1:1, tv=male&&t>=22.5
  const flip=male?ease(t,20.22,22.22):0
  const vanish=male?ease(t,21.0,22.49):0
  const laugh=male?0:ease(t,24.95,25.45)
  const shock=male?8.05:8.31
  const first=ease(t,shock,shock+.16)*(1-.55*ease(t,shock+.45,10.2))
  const horror=ease(t,male?14.85:15.18,male?15.23:15.46)
  const fear=max(first,horror)*(male?1:1-ease(t,20.6,23.6))
  const swivel=male?0:ease(t,22.7,24.4)
  const burst=bump(t,shock+.16,.19)+bump(t,male?15.29:15.49,.26)
  const tremble=sin(57*t+side)*.014*fear
  const giggle=sin(29*t+side)*laugh
  const whirl=2*PI*(t-22.5)/.8
  if(tv){
    pivot.position.set(.28*sin(2.9*t),1.04+.073*sin(6.2*t),0)
    pivot.rotation.set(.055*sin(whirl),PI+whirl+1.30,PI+.13*cos(whirl),'ZXY')
    pivot.scale.setScalar(1.16)
  }else{
    const levitate=male?ease(t,19.82,20.58):0
    const x=male?-.85+.85*ease(t,20.42,22.36):.85+swivel*.45
    pivot.position.set(x+tremble,.71+levitate*.64+.10*sin(t*14)*levitate-.16*vanish,
      1+.16*fear-3.12*vanish+.74*swivel)
    pivot.rotation.set(-.085*burst, male?flip*3*PI+vanish*2*PI:-.12,
      -.035*fear*sin(t*20)+PI*flip,'ZXY')
    pivot.scale.setScalar(1-vanish*.65)
  }
  if(!male&&t>=23.4){
    // The reverse cut finds her on the TV side of the seat.
    standBesideTV(p)
    root.scale.setScalar(1.19)
    root.position.set(1.04,.008+.024*giggle,-.82)
    root.rotation.set(0,line(t,[[23.4,-2.65],[25.0,-2.45],[26.1,-1.17],[27.5,-.68],[29.1,-1.19],[30.5,-.65],[32,-.95]]),0)
    seat.visible=false
  }else{
    seat.visible=true
    root.position.set(tremble,.115-.018*flip+.11*burst+abs(tremble),-.148-.03*burst+.067*flip)
    root.rotation.set(0,PI+side*.16,0)
  }
  const stood=!male&&t>=23.4
  const lean=stood?.13+.13*giggle:-.04-.12*fear-.08*burst+sin(t*3)*.035
  const exchanging=bump(t,2.63,.75)+bump(t,9.58,.70)
  b('spine').rotation.set(lean,0,0)
  b('chest').rotation.set(0,stood?.09:side*.11*exchanging,tremble*1.4)
  const bob=.07*sin(4*t)+.18*burst
  b('head').rotation.set(stood?-.12+giggle*.10:-.06-lean*.55-bob*.5+.03*fear*cos(39*t),
    stood?.16*sin(5*t):side*(.44*exchanging+.025)+.082*fear*sin(9*t),
    (stood?.15+.1*sin(4*t):side*.044*cos(t*3))+tremble*3+.13*flip*sin(whirl))
  for(const [n,s] of sides){
    const kick=.18*sin(9*t+s)+.26*flip*cos(whirl+s)
    const knee=stood?0:1.50+.21*fear+kick*fear
    b(n+'UpperLeg').rotation.set(-knee,0,s*(stood?.085:.14))
    b(n+'LowerLeg').rotation.set(stood?0:knee-.27-.25*fear-kick,0,0)
    b(n+'Foot').rotation.set(.12*fear,0,0)
    const high=sin(t*13+side+s*1.55)
    let upper=mix([s*.18,-1,.48],[s*(.72+.22*high),.04+.38*high,.85],fear)
    let lower=mix([-s*.42,-.18,1],[s*.22,1+.14*high,.59],fear)
    if(flip>0){
      upper=mix(upper,[s,.34+.38*sin(whirl+s),.06],flip)
      lower=mix(lower,[s*.42,1,.44],flip)
    }
    if(stood){
      upper=s===1?[s*.26,-.94,.34]:[s*.31,-.89,.23]
      lower=s===1?[-s,.92+.16*giggle,.65]:[-s,.25,.91]
    }
    limb(n,s,upper,lower,-.77-.2*fear)
  }
  poseHayamaHands(v,fear>.3?'open':stood?'fist':'relaxed',stood?.55:.88)
  const closed=stood&&t>25.28
  if(p.closed!==closed){p.eyes.forEach(f=>f(closed));p.closed=closed}
  const chuckle=.5+.5*sin(29*t+side)
  const shocked=(!stood&&fear>.24)
  applyHayamaFace(v,{happy:stood?laugh:0,blink:closed?1:blink(t,male?[1.27,3.56,8.04,13.36,16.39,19.75,23.9,27.91]:[.63,2.03,3.88,8.30,11,16.17,20.28,24.74]),
    brow:shocked?'browSurprise':t>3.7&&t<8?'browFurrow':'auto',
    mouth:shocked?{oh:.98-.20*cos(20*t)}:null,
    x:stood?-.45:side*(.2+.73*exchanging),y:stood?.05:.25-.33*fear})
  if(closed)v.expressionManager.setValue('mouthHappy',.62+.38*chuckle)
  finish(p,dt,restart)
}
function standBesideTV(p){
  if(!p.root.parent.isScene){
    let top=p.root
    while(top.parent)top=top.parent
    top.add(p.root)
  }
}

export function apparition(p,t,dt,restart){
  const {root,v,b,limb}=p
  const feed=t<10.5
  const exit=ease(t,10.58,14.7)
  const landing=bump(t,15.23,.31)
  const laugh=ease(t,25.11,25.62)
  const giggle=laugh*sin(27*t-.3)
  const joke=t>=23.4
  const spell=ease(t,18.05,19.84)*(1-ease(t,21.9,23.3))
  let bodyTilt,headTurn,reach
  if(feed){
    const y=line(t,[[4,-.62],[5.15,-.39],[5.68,-.152],[6.14,-.226],[6.63,.035],[7.08,.234],[7.72,.692],[8.08,.778],[10.5,.78]])
    root.scale.setScalar(1.1)
    root.position.set(.05*sin(5*t),y,line(t,[[4,-.06],[5.74,.08],[6.69,.205],[7.17,.255],[7.62,.34],[8,.617],[10.5,.63]]))
    root.rotation.set(0,-.05+.15*sin(t*2),0)
    bodyTilt=.16+.06*sin(t*3.3)+.29*bump(t,7.25,.61)
    headTurn=.08*sin(4*t)
    reach=ease(t,4.55,5.7)
  }else if(joke){
    root.scale.setScalar(1.19)
    root.position.set(-1.04,.006+.025*giggle,-.82)
    root.rotation.set(0,line(t,[[23.4,2.62],[25.28,2.35],[26.1,1.12],[27.5,.76],[28.91,1.16],[30.52,.59],[32,.89]]),0)
    bodyTilt=.1+.10*giggle
    headTurn=-.17*sin(4.1*t)
    reach=0
  }else{
    root.scale.setScalar(1.03+.16*exit)
    root.position.set((.035+.065*bump(t,12.3,1.5))*sin(6*t),line(t,[[10.5,.664],[11.88,.663],[12.45,.666],[13.33,.637],[14.13,.68],[14.86,.47],[15.2,-.018],[15.57,.025],[16,0],[20,0]]),
      line(t,[[10.5,-2.315],[11.33,-2.22],[12.15,-2.184],[13.10,-2.067],[13.64,-1.955],[14.5,-1.55],[15.26,-.69],[16,-.68]]))
    root.rotation.set(0,-.08-.46*ease(t,17.7,19.4),.04*sin(t*6))
    bodyTilt=.79*ease(t,10.28,11.14)*(1-ease(t,13.79,14.94))+.34*landing+.04*sin(4*t)
    headTurn=-.14*spell
    reach=1-ease(t,14.12,15.32)
  }
  b('spine').rotation.set(bodyTilt,0,.04*sin(4*t))
  b('head').rotation.set(-bodyTilt*.87+.12*sin(t*4)-.12*spell,headTurn,.11*sin(3*t)+.07*giggle)
  for(const [n,s] of sides){
    const wave=sin(6*t+s*1.56)
    const tuck=(feed?bump(t,s>0?7.52:7.93,.58):bump(t,s>0?13.6:14.34,1.08))
    b(n+'UpperLeg').rotation.set(-1.5*tuck-.39*landing,0,s*(.088+.14*tuck))
    b(n+'LowerLeg').rotation.set(1.39*tuck+.8*landing+.63*ease(t,10.5,10.96)*(1-ease(t,12.8+s*.18,13.37+s*.18)),0,0)
    b(n+'Foot').rotation.set(-.4*landing,0,0)
    let upper=mix([s*.35,-1,.1],[s*.43,.38+.3*wave,1],reach)
    let lower=mix([s*.28,-1,.35],[s*.09,.1+wave*.36,1],reach)
    if(feed&&t<7.56){
      const lift=bump(t,s>0?5.74:6.18,.72)
      const push=ease(t,6.32,7.24)
      upper=[s*.57,.94+.92*lift-1.55*push,1]
      lower=[s*.22,.89+.7*lift-1.72*push,1]
    }
    if(s<0){
      upper=mix(upper,[-.23,.42+.31*cos(9*t),1],spell)
      lower=mix(lower,[-.13,.28+.76*sin(6*t),1],spell)
    }else upper=mix(upper,[1,.12,.2],spell)
    if(joke){
      upper=s>0?[.28,-1,.33]:[-.50,-.38,.81]
      lower=s>0?[-1,.24,.66]:[.98,.88+.15*giggle,.45]
    }
    limb(n,s,upper,lower,-.65+.19*wave)
    if(feed){
      const slide=ease(t,6.39+.095*s,6.86+.095*s)
      const contact=ease(t,6.23+.095*s,6.63+.095*s)*(1-ease(t,7.16+s*.09,7.54+s*.09))
      const at=V(s*.264,.82+.065*sin(PI*slide),.358+.17*slide)
      at.sub(root.position).applyQuaternion(root.quaternion.clone().invert()).divideScalar(root.scale.x)
      grip(p,n,s,at,contact)
    }
  }
  poseHayamaHands(v,joke?'fist':spell>.45?'point':'open',joke?.56:.88)
  const closed=joke&&t>25.57
  if(p.closed!==closed){p.eyes.forEach(f=>f(closed));p.closed=closed}
  applyHayamaFace(v,{focused:t<14.5?.95:0,happy:joke?laugh:t>17.6?.75:0,
    blink:closed?1:blink(t,[6.72,11.78,14.98,18.3,21.32,24.9]),brow:t>17.55&&t<22.5?'browLeft':'auto',
    mouth:t>14.2&&t<16.3?{aa:.89}:null,
    x:joke?.42:-.11,y:feed?.44:0})
  if(closed)v.expressionManager.setValue('mouthHappy',.81+.19*sin(27*t-.3))
  finish(p,dt,restart)
}
