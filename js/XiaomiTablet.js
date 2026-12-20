import * as T from 'three';

// Xiaomi's sketchpad stays local to the workshop. Neither the preview prop
// nor the grip is part of the saved recipe or the neutral VRM.
function sketch() {
  const canvas = document.createElement('canvas');
  canvas.width = 440;
  canvas.height = 280;
  const pen = canvas.getContext('2d');
  const ink = '#273049';
  pen.fillStyle = '#d9f5ef';
  pen.fillRect(0,0,440,280);
  pen.lineWidth = 9;
  pen.lineJoin = pen.lineCap = 'round';
  pen.strokeStyle = ink;
  function dot(x,y,r,color) {
    pen.beginPath();
    pen.arc(x,y,r,0,2*Math.PI);
    pen.fillStyle = color;
    pen.fill();
  }
  // A cat-eared idea bulb, with a column of pens along the left edge.
  pen.fillStyle = '#fcfffa';
  pen.fillRect(0,0,54,280);
  [ink,'#fa782c','#ffc342','#66c9b3','#8186de'].forEach((c,i) => dot(27,37+51*i,16,c));
  pen.beginPath();
  for (const a of [-1.28,-.84,0,.84,1.28]) {
    pen.moveTo(246+104*Math.sin(a),137-104*Math.cos(a));
    pen.lineTo(246+126*Math.sin(a),137-126*Math.cos(a));
  }
  pen.stroke();
  pen.beginPath();
  pen.moveTo(179,62);
  pen.lineTo(218,86);
  pen.quadraticCurveTo(246,76,274,86);
  pen.lineTo(313,62);
  pen.lineTo(319,138);
  pen.bezierCurveTo(319,188,273,177,273,216);
  pen.lineTo(219,216);
  pen.bezierCurveTo(219,177,173,188,173,138);
  pen.closePath();
  pen.fillStyle = '#ffcf46';
  pen.fill();
  pen.stroke();
  dot(216,131,8,ink);
  dot(276,131,8,ink);
  pen.beginPath();
  pen.moveTo(236,152);
  pen.quadraticCurveTo(246,164,256,152);
  pen.moveTo(224,233);
  pen.lineTo(268,233);
  pen.moveTo(236,249);
  pen.lineTo(256,249);
  pen.stroke();
  const map = new T.CanvasTexture(canvas);
  map.colorSpace = T.SRGBColorSpace;
  return map;
}

function tablet() {
  const pad = new T.Group();
  pad.name = 'XiaomiTablet';
  function layer(w,h,r,depth,z,color) {
    const x = w/2, y = h/2;
    const edge = new T.Shape().moveTo(x-r,y)
      .lineTo(-x+r,y).quadraticCurveTo(-x,y,-x,y-r)
      .lineTo(-x,-y+r).quadraticCurveTo(-x,-y,-x+r,-y)
      .lineTo(x-r,-y).quadraticCurveTo(x,-y,x,-y+r)
      .lineTo(x,y-r).quadraticCurveTo(x,y,x-r,y);
    const body = new T.Mesh(new T.ExtrudeGeometry(edge,{
      depth, curveSegments:5, bevelSegments:2, bevelSize:1, bevelThickness:1,
    }), new T.MeshStandardMaterial({color,roughness:.42,metalness:.22}));
    body.position.set(0,80,z);
    pad.add(body);
  }
  layer(238,158,13,8,-5,0x31364a);
  layer(240,160,14,1,0,0xf47920);
  layer(236,156,12,1,4,0x121622);
  const screen = new T.Mesh(new T.PlaneGeometry(220,140), new T.MeshBasicMaterial({map:sketch()}));
  screen.position.set(0,80,6.1);
  pad.add(screen);
  return pad;
}

export function createTabletGrip(vrm,tall,height) {
  const bone = key => vrm.humanoid.getNormalizedBoneNode('left'+key);
  const pad = tablet();
  pad.visible = false;
  // Pin the lower edge between the thumb and curled fingers. Palm thickness
  // differs across the two rigs, even though the fingertips have similar reach.
  pad.scale.setScalar(height*(tall ? .0007 : .00088));
  pad.position.set(.047,tall ? -.016 : -.034,-.032).multiplyScalar(height);
  pad.rotation.set(Math.PI-.12,-Math.PI/2,0,'YXZ');
  vrm.humanoid.getRawBoneNode('leftHand').add(pad);
  // Derive local rotations from chest-relative frames. Share supination
  // between the forearm and the wrist to avoid twisting the cuff shut.
  const rotation = (x,y,z,order) => new T.Quaternion().setFromEuler(new T.Euler(x,y,z,order));
  // Swing the short upper arm farther forward past the loose hoodie cords,
  // then lower the forearm slightly so the screen stays below the chin.
  const upper = rotation(tall ? -.46 : -.62,0,tall ? -1.28 : -1.20,'XYZ');
  const elbow = rotation(Math.PI+.82,-1.86,tall ? -.02 : -.10,'YZX');
  const palm = rotation(Math.PI,-1.74,0,'YXZ');
  const lower = upper.clone().invert().multiply(elbow);
  const wrist = elbow.clone().invert().multiply(palm);
  const curl = tall ? [.80,.85,.80,.62] : [.54,.63,.54,.41];
  const fingers = ['Index','Middle','Ring','Little'];
  return active => {
    pad.visible = active;
    if (!active) return;
    bone('UpperArm').quaternion.copy(upper);
    bone('LowerArm').quaternion.copy(lower);
    bone('Hand').quaternion.copy(wrist);
    for (const [i,finger] of fingers.entries()) {
      bone(finger+'Proximal').rotation.set(0,0,-curl[i]);
      bone(finger+'Intermediate').rotation.z = -.93;
      bone(finger+'Distal').rotation.z = -.69;
    }
    bone('ThumbMetacarpal').rotation.set(.34,0,tall ? -1.06 : -1.04,'YXZ');
    bone('ThumbProximal').rotation.set(0,.19,.10,'YXZ');
    bone('ThumbDistal').rotation.set(0,.25,.12,'YXZ');
  };
}
