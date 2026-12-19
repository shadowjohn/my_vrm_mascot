import * as T from 'three';

export const photoDuration = 4.2;

// Reach the lens before lifting the camera. Let the shutter return before
// lowering it, and keep the supporting palm in contact on the way down.
export function photoPose(t) {
  const ease = (a, b) => T.MathUtils.smoothstep(t, a, b);
  return {
    support: ease(.18, 1) - ease(3.16, 3.95),
    lift: ease(.92, 1.8) - ease(2.38, 3.22),
    press: ease(1.98, 2.07) - ease(2.13, 2.28),
    smile: ease(2.75, 3.38) - ease(3.72, photoDuration),
  };
}

// Fraction of the lift and forward swing that reaches each strap section.
// The long strap folds below the raised camera. The return loop slides up
// the flank, with the top of the shoulder staying anchored.
function tallStrap(i, count) {
  if (i <= 21) {
    const t = i/21;
    return {rise:(1-t)**1.6, swing:1-t, bow:.040*Math.sin(t*Math.PI)};
  }
  const toLug = count-1-i;
  if (toLug < 7) {
    const rise = [1,.74,.52,.40,.36,.33,.30][toLug];
    const swing = [1,.75,.51,.25,.08,0,0][toLug];
    return {rise,swing,bow:.031*Math.sin(swing*Math.PI), side:-.012*(1-swing)};
  }
  const slide = T.MathUtils.smoothstep(i,30,count-7);
  return {rise:.30*slide, swing:0, bow:-.009*slide, side:-.012*slide};
}

// The piping, ribbon and buckle share the same motion at each section.
function cameraLift(root, tall) {
  const ribbon = root.getObjectByName('CameraStrap').geometry.attributes.position;
  const sections = (ribbon.count-2)/4; // four corners plus two end caps
  const weights = [];
  for (let i=0; i<sections; i++) {
    const z = (ribbon.getZ(i*4)+ribbon.getZ(i*4+2))/2;
    const w = ribbon.getX(i*4)>0 ? T.MathUtils.clamp((z-.115)/.069,0,1)
      : T.MathUtils.clamp((z-.067)/.127,0,1);
    weights.push(tall ? tallStrap(i,sections) : {rise:w,swing:w,bow:.28*.222*w*(1-w)});
  }
  const rigid = {rise:1, swing:1, bow:0};
  const shutterTravel = tall ? .0022 : .004;
  const parts = [];
  root.traverse(mesh => {
    if (!mesh.isSkinnedMesh || !mesh.name.startsWith('Camera')) return;
    const pos = mesh.geometry.attributes.position;
    const ring = mesh.name === 'CameraStrap' ? 4 : mesh.name === 'CameraPiping' ? 8 : 0;
    const influence = Array(pos.count).fill(mesh.name === 'CameraBuckle' ? weights[11] : rigid);
    if (ring) {
      // Each ribbon or tube ends with two cap vertices in start/end order.
      const count = sections*ring;
      for (let i=0; i<pos.count; i++) {
        const index = i % (count+2);
        const section = index < count ? Math.floor(index/ring) : index === count ? 0 : sections-1;
        influence[i] = weights[section];
      }
    }
    parts.push({pos, rest:pos.array.slice(), influence, shutter:mesh.name === 'CameraShutter'});
  });
  let moving = false;
  return (offset, lift, press) => {
    if (!moving && !lift) return;
    moving = Boolean(lift);
    for (const {pos, rest, influence, shutter} of parts) {
      for (let i=0; i<pos.count; i++) {
        const {rise,swing,bow,side=0} = influence[i];
        pos.array[i*3] = rest[i*3] + offset.x*swing + side*lift;
        pos.array[i*3+1] = rest[i*3+1] + offset.y*rise - (shutter ? shutterTravel*press : 0);
        pos.array[i*3+2] = rest[i*3+2] + offset.z*swing + lift*bow;
      }
      pos.needsUpdate = true;
    }
  };
}

// Work in unscaled avatar coordinates so height and build also scale the reach.
export function createCameraGrip(vrm, tall) {
  const root = vrm.scene;
  const grip = root.getObjectByName('CameraGrip');
  if (!grip) throw new Error('正偉缺少相機握把，請重建模型');
  const bone = key => vrm.humanoid.getNormalizedBoneNode(key);
  const spine = bone('spine');
  const v = () => new T.Vector3();
  const local = obj => root.worldToLocal(obj.getWorldPosition(v()));
  const world = point => root.localToWorld(point.clone());
  grip.geometry.computeBoundingBox();
  const handle = grip.geometry.boundingBox.getCenter(v());
  handle.z = grip.geometry.boundingBox.max.z;
  const anchor = spine.worldToLocal(world(handle));
  const moveCamera = cameraLift(root, tall);
  const aim = (joint, child, dest) => {
    const axis = joint.parent.worldToLocal(world(dest)).sub(joint.position).normalize();
    joint.quaternion.setFromUnitVectors(child.position.clone().normalize(), axis);
  };

  function shareRoll(parent, child, angle) {
    const roll = new T.Quaternion().setFromAxisAngle(new T.Vector3(1,0,0), angle);
    parent.quaternion.multiply(roll);
    child.quaternion.premultiply(roll.invert());
  }

  function reach(side, target, palm, weight, lift) {
    const upper = bone(side+'UpperArm'), forearm = bone(side+'LowerArm'), hand = bone(side+'Hand');
    const a = forearm.position.length(), b = hand.position.length();
    const joints = [upper, forearm, hand];
    const start = weight < 1 && joints.map(joint => joint.quaternion.clone());
    const shoulder = local(upper);
    const axis = target.sub(shoulder);
    const d = T.MathUtils.clamp(axis.length(), Math.abs(a-b)+.001, a+b-.001);
    axis.normalize();
    const along = (a*a+d*d-b*b)/(2*d);
    const tuck = tall ? lift : 0;
    const bend = new T.Vector3(side==='right' ? -1+.50*tuck : 1-.18*tuck, -.85-.40*tuck, -.16+.38*tuck);
    bend.addScaledVector(axis,-bend.dot(axis)).normalize();
    const elbow = shoulder.clone().addScaledVector(axis,along)
      .addScaledVector(bend,Math.sqrt(Math.max(0,a*a-along*along)));
    aim(upper, forearm, elbow);
    aim(forearm, hand, shoulder.addScaledVector(axis,d));
    hand.quaternion.copy(forearm.getWorldQuaternion(new T.Quaternion()).invert())
      .multiply(root.getWorldQuaternion(new T.Quaternion())).multiply(new T.Quaternion().setFromEuler(palm));
    if (start) joints.forEach((joint,i) => joint.quaternion.slerp(start[i],1-weight));
    if (tall) {
      // Distribute pronation along the arm without moving the palm. Leaving
      // the entire turn at the wrist collapses the skin as the camera rises.
      const roll = side === 'right' ? -2.10*lift : -.60*weight-2.30*lift;
      shareRoll(forearm, hand, roll);
      shareRoll(upper, forearm, roll*.51);
    }
  }

  return ({hold=true, photo=null} = {}) => {
    const {support=0, lift=0, press=0} = photo ?? {};
    // Align the finder with the left pupil. The longer arms swing forward
    // to clear the shirt and chin before drawing the camera in to the face.
    const arc = Math.sin(Math.PI*lift);
    const offset = tall ? new T.Vector3(.008*lift, .261*lift, .004*lift+.087*arc)
      : new T.Vector3(0, .222*lift, .032*lift+.010*arc);
    moveCamera(offset, lift, press);
    if (!hold) return;
    if (!tall) bone('rightShoulder').rotation.set(0,.61+.45*lift,.24-.81*lift);
    const target = root.worldToLocal(spine.localToWorld(anchor.clone())).add(offset);
    target.add(tall ? new T.Vector3(-.060+.005*lift, -.008+.008*lift, .026-.052*lift+.006*arc)
      : new T.Vector3(-.060+.003*lift, -.008+.041*lift, .026-.027*lift));
    const palm = tall ? new T.Euler(-Math.PI/2, Math.PI-.80*lift, -.35*lift, 'YZX')
      : new T.Euler(Math.PI/2, Math.PI, 0);
    reach('right', target, palm, 1, lift);
    const indexCurl = .65+(tall ? .55 : .64)*lift;
    const gripCurl = tall ? .56+.24*lift : .95;
    for (const finger of ['Index','Middle','Ring','Little']) {
      const curl = finger === 'Index' ? indexCurl : gripCurl;
      bone('right'+finger+'Proximal').rotation.z = .45*curl;
      bone('right'+finger+'Intermediate').rotation.z = .94*curl;
      bone('right'+finger+'Distal').rotation.z = .68*curl;
    }
    // Oppose the thumb on the back of the case and press down with the index.
    const thumb = bone('rightThumbMetacarpal').rotation;
    if (tall) {
      thumb.x += .30*lift;
      thumb.y += 1.30*lift;
      thumb.z += 1.50*lift;
    } else thumb.x += 1.17*lift;
    bone('rightIndexProximal').rotation.y += tall ? .78*lift-.28*press : .50*lift-.20*press;
    if (!support) return;
    if (!tall) bone('leftShoulder').rotation.set(0,-.92*support,.32*lift);
    const cradle = tall ? new T.Vector3(.065,.592,.116) : new T.Vector3(.092,.459,.234);
    reach('left', cradle.add(offset), new T.Euler(0,0,Math.PI), support, lift);
    for (const finger of ['Index','Middle','Ring','Little']) {
      if (tall) {
        bone('left'+finger+'Proximal').rotation.z += (finger==='Ring' ? .15 : .09)*support;
        continue;
      }
      bone('left'+finger+'Proximal').rotation.z -= .05*support;
      bone('left'+finger+'Intermediate').rotation.z -= .25*support;
      bone('left'+finger+'Distal').rotation.z -= .21*support;
    }
  };
}
