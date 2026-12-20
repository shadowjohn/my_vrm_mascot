import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { VRMLoaderPlugin, VRMUtils } from '@pixiv/three-vrm';
import { VRMAnimationLoaderPlugin, VRMLookAtQuaternionProxy, createVRMAnimationClip } from '@pixiv/three-vrm-animation';
import { DEFAULT_CHARACTER, getActiveCharacter } from './CharacterPoolClient.js';
import { AUDITION_SECONDS, sampleAudition, pinHorizontalTranslation } from './AuditionTimeline.js';
import { comicGait, closeRunCycle, motionPayload, softenHayamaLeg } from './AuditionMotion.js';
import { poseHayamaHands } from './HayamaHands.js';
import { applyHayamaFace, runningFace } from './HayamaFace.js';
import { bakeHayamaHair } from './HayamaHair.js';
import { createRunTorso } from './HayamaTorso.js';
import { loadComicModel, applyComicRecipe } from './HayamaModel.js';
import { comicActor, readComicRecipe } from './ComicCharacterRecipe.js';

const $ = id => document.getElementById(id);
const phaseName = { stand:'站立', run:'跑步', stop:'停下' };
const RUN_URL = 'motions/showcase/davinci3_standardRun.vrma';
const LIBRARY_RUN_URL = 'local_assets/vrma/external/davinci_3dchat_batch3/davinci3_standardRun.vrma';
const DISTANCE = 3;
const rigHeight = vrm => vrm.humanoid.getNormalizedBoneNode('head')?.getWorldPosition(new THREE.Vector3()).y || 1.45;

async function loadRun(loader, url, comic) {
  const bytes = await new THREE.FileLoader().setResponseType('arraybuffer').loadAsync(url);
  return loader.parseAsync(motionPayload(bytes, comic), THREE.LoaderUtils.extractUrlBase(url));
}

function createSoleGrounding(root, vrm, height, contact, tall) {
  const sole = vrm.scene.getObjectByName('WorkwearSole');
  if (!sole?.isSkinnedMesh) throw new Error('四格角色缺少鞋底蒙皮，請重建模型');
  const vertices = sole.geometry.attributes.position;
  const probes = [];
  for (let i = 0; i < vertices.count; i++) {
    if (vertices.getY(i) < .025) probes.push(i);
  }
  // Place a separate contact shadow under each shoe. Fading it as the foot
  // lifts makes the contact and flight phases legible from the tracking view.
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 128;
  const ctx = canvas.getContext('2d');
  const shade = ctx.createRadialGradient(64,64,0,64,64,64);
  shade.addColorStop(0,'rgba(0,0,0,.75)');
  shade.addColorStop(1,'rgba(0,0,0,0)');
  ctx.fillStyle = shade;
  ctx.fillRect(0,0,128,128);
  const texture = new THREE.CanvasTexture(canvas);
  const ankle = tall ? vrm.humanoid.getRawBoneNode('leftFoot').getWorldPosition(new THREE.Vector3()).y / vrm.scene.scale.y : .055;
  const feet = ['leftFoot','rightFoot'].map(name => {
    const shadow = new THREE.Mesh(new THREE.PlaneGeometry((tall ? .27 : .38)*height,(tall ? .15 : .27)*height),
      new THREE.MeshBasicMaterial({map:texture,transparent:true,depthWrite:false}));
    shadow.rotation.x = -Math.PI/2;
    root.parent.add(shadow);
    return {shadow, bone:vrm.humanoid.getRawBoneNode(name), floor:0};
  });
  const point = new THREE.Vector3();
  return weight => {
    root.position.y = 0;
    root.updateMatrixWorld(true);
    for (const foot of feet) foot.floor = Infinity;
    for (const i of probes) {
      sole.getVertexPosition(i, point).applyMatrix4(sole.matrixWorld);
      const foot = feet[vertices.getX(i)>0 ? 0 : 1];
      foot.floor = Math.min(foot.floor, point.y);
    }
    // The short legs don't reach the original stride. Preserve the airborne
    // phase above the contact envelope, without pulling both feet onto the floor.
    const lowest = Math.min(feet[0].floor,feet[1].floor);
    const clearance = Math.max(0, lowest - contact) * weight;
    root.position.y = clearance - lowest;
    for (const {shadow, bone, floor} of feet) {
      point.set(0, -ankle, .024).applyMatrix4(bone.matrixWorld);
      shadow.position.set(point.x, .001, point.z);
      shadow.material.opacity = .85 / (1 + (floor+root.position.y)*18/height);
    }
  };
}

async function load() {
  const comic = comicActor(location.search);
  const tall = comic?.style === 'tall';
  if (comic) {
    $('actor').textContent=comic.name;
    $('studioLink').href='comic_studio.html?actor='+comic.id+(tall ? '&style=tall' : '');
    if (tall) $('slateTitle').textContent='SCREEN TEST / '+comic.heads+' 頭身';
    $('studioLink').textContent='返回'+comic.name+'工房';
    $('follow').hidden=false;
    $('side').setAttribute('aria-pressed','false');
  }
  const stage=$('stage');
  const renderer=new THREE.WebGLRenderer({antialias:true});
  renderer.setPixelRatio(Math.min(devicePixelRatio,2));
  stage.appendChild(renderer.domElement);
  const scene=new THREE.Scene();
  scene.background=new THREE.Color(0x2d3734);
  const key=new THREE.DirectionalLight(0xffecdc,2.1);
  key.position.set(1,4,4);
  scene.add(key,new THREE.HemisphereLight(0xe8f2ff,0x484039,1.8));
  const camera=new THREE.OrthographicCamera(-3,3,2,-2,.1,60);
  const grid = new THREE.GridHelper(24,48,0x70857c,0x44524e);
  grid.position.y=-.004;
  scene.add(grid);
  const line=(x1,z1,x2,z2,color) => new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(x1,.003,z1), new THREE.Vector3(x2,.003,z2)]),new THREE.LineBasicMaterial({color}));
  scene.add(line(-1.5,0,1.5,0,0x92aaa0),line(-1.5,-.55,-1.5,.55,0xffad76),line(1.5,-.55,1.5,.55,0xffad76));
  const modelLoader=new GLTFLoader().register(p=>new VRMLoaderPlugin(p));
  const animLoader=new GLTFLoader().register(p=>new VRMAnimationLoaderPlugin(p));
  let actor=comic ? {name:comic.name} : getActiveCharacter();
  const loadVrm=async url=>{
    const vrm=(await modelLoader.loadAsync(url)).userData.vrm;
    if(!vrm?.humanoid) throw new Error('模型沒有 VRM 骨架');
    return vrm;
  };
  const modelPromise=comic ? loadComicModel(comic) : loadVrm(actor.modelUrl).catch(error=>{
    if(actor.modelUrl===DEFAULT_CHARACTER.modelUrl) throw error;
    actor=DEFAULT_CHARACTER;
    $('fallback').textContent='目前角色無法載入，改用 Alicia。';
    return loadVrm(actor.modelUrl);
  });
  const runPromise = loadRun(animLoader,RUN_URL,comic)
    .catch(()=>loadRun(animLoader,LIBRARY_RUN_URL,comic))
    .catch(cause=>{throw new Error('無法讀取跑步動作 davinci3_standardRun.vrma，請確認本機素材', {cause});});
  const [vrm, animationFile]=await Promise.all([modelPromise,runPromise]);
  const recipe = comic ? applyComicRecipe(vrm,readComicRecipe(comic)) : null;
  if(vrm.meta?.metaVersion==='0') VRMUtils.rotateVRM0(vrm);
  const root=new THREE.Group();
  root.add(vrm.scene);
  scene.add(root);
  const height=comic ? comic.height*recipe.height/100 : rigHeight(vrm);
  const legHeight=tall ? vrm.humanoid.getRawBoneNode('leftUpperLeg').getWorldPosition(new THREE.Vector3()).y : 0;
  const gait=comic ? comicGait(comic, height, legHeight) : null;
  const ground=comic ? createSoleGrounding(root, vrm, height, gait.contact, tall) : null;
  root.rotation.y=Math.PI/2;
  vrm.scene.traverse(mesh=>{ if(mesh.isSkinnedMesh) mesh.frustumCulled=false; });
  const animation=animationFile.userData.vrmAnimations?.[0];
  if(!animation) throw new Error('跑步素材缺少 VRMA 動畫');
  if (comic) {
    const proxy = new VRMLookAtQuaternionProxy(vrm.lookAt);
    proxy.name = 'VRMLookAtQuaternionProxy';
    vrm.scene.add(proxy);
  }
  const clip=createVRMAnimationClip(animation,vrm);
  const hips=vrm.humanoid.getNormalizedBoneNode('hips');
  const track=clip.tracks.find(t=>t.name===hips?.name+'.position');
  if(track) {
    const values=pinHorizontalTranslation(track.values);
    const startY=values[1];
    for(let i=0;i<values.length;i+=3){
      values[i]=hips.position.x;
      // Retain relative bounce, not the source rig's absolute pelvis height.
      values[i+1]=hips.position.y+values[i+1]-startY;
      values[i+2]=hips.position.z;
    }
    track.values=values;
  }
  const hasLegs=['leftUpperLeg','rightUpperLeg'].every(bone=>clip.tracks.some(t=>t.name===vrm.humanoid.getNormalizedBoneNode(bone)?.name+'.quaternion'));
  if(!hasLegs||!(clip.duration>0)) throw new Error('跑步片段缺少腿部軌跡或長度');
  if (comic) {
    for (const side of ['left', 'right']) {
      for (const segment of ['UpperLeg', 'LowerLeg']) {
        const node = vrm.humanoid.getNormalizedBoneNode(side + segment);
        const rotation = clip.tracks.find(t => t.name === node?.name + '.quaternion');
        if (rotation) rotation.values = softenHayamaLeg(segment, rotation.values, tall);
      }
    }
    closeRunCycle(clip);
  }
  // Lower the arms along the actual rig, not a guessed signed Z rotation.
  // Set the posture before activating the mixer so fades return to this pose.
  if (!comic) for(const side of ['left','right']) {
    const upper=vrm.humanoid.getNormalizedBoneNode(side+'UpperArm');
    const lower=vrm.humanoid.getNormalizedBoneNode(side+'LowerArm');
    const torso=vrm.humanoid.getNormalizedBoneNode('chest') || hips;
    if(!upper?.parent || !lower || !torso) continue;
    const shoulder=upper.getWorldPosition(new THREE.Vector3());
    const arm=lower.getWorldPosition(new THREE.Vector3()).sub(shoulder);
    if(arm.lengthSq()<1e-8) continue;
    const out=shoulder.clone().sub(torso.getWorldPosition(new THREE.Vector3()));
    out.y=0;
    out.normalize();
    const down=out.multiplyScalar(.18);
    down.y=-1;
    const invParent=upper.parent.getWorldQuaternion(new THREE.Quaternion()).invert();
    arm.applyQuaternion(invParent).normalize();
    down.applyQuaternion(invParent).normalize();
    upper.quaternion.premultiply(new THREE.Quaternion().setFromUnitVectors(arm,down));
  }
  const action=new THREE.AnimationMixer(vrm.scene).clipAction(clip).play();
  const mixer=action.getMixer();
  action.paused=true;
  let view=comic?'follow':'side', seconds=0, playing=false, lastTime;
  let lastPhase, needsDraw = true;
  const head = comic && vrm.humanoid.getNormalizedBoneNode('head');
  const clipRotation = head && head.quaternion.clone();
  const direction = new THREE.Vector3();
  let cameraYaw, elevation;
  function frame(){
    needsDraw = true;
    const aspect=Math.max(1,stage.clientWidth)/Math.max(1,stage.clientHeight);
    const halfW=view==='follow'?Math.max(height*(tall ? .67 : .77)*aspect,height*(tall ? .55 : .7)):Math.max(comic?2.25:2.75, height*.87*aspect),halfH=halfW/aspect;
    camera.left=-halfW;camera.right=halfW;camera.top=halfH;camera.bottom=-halfH;
    camera.position.set(view==='side'?0:view==='follow'?3:4.5,height*.73+(view==='side'?.6:1.05),7);
    camera.lookAt(0,height*(tall ? .53 : .57),0);
    camera.getWorldDirection(direction);
    cameraYaw = Math.atan2(-direction.x,-direction.z)-root.rotation.y;
    elevation = Math.asin(-direction.y);
    camera.updateProjectionMatrix();
    renderer.setSize(Math.max(1,stage.clientWidth),Math.max(1,stage.clientHeight),false);
  }
  new ResizeObserver(frame).observe(stage);
  frame();
  function poseAt(f, delta){
    root.position.x=f.x-DISTANCE/2;
    // Tie cadence to actual travel so easing and scrubbing use the same pose.
    action.time=(gait ? f.x/gait.speed : f.clipTime)%clip.duration;
    action.setEffectiveWeight(f.weight);
    // The mixer can skip a write when seeking between two idle frames.
    // Give it the previous clip pose, without the end-of-run head turn.
    if (head) head.quaternion.copy(clipRotation);
    mixer.update(0);
    if (comic) {
      poseHayamaHands(vrm, 'run', f.weight);
      const face = runningFace(f.time, f.weight, cameraYaw, elevation);
      clipRotation.copy(head.quaternion);
      if (face.headYaw) head.rotation.set(face.headPitch, face.headYaw, 0, 'YXZ');
      applyHayamaFace(vrm, face);
    }
    vrm.update(delta);
    if (ground) ground(f.weight);
  }
  const torso = tall && vrm.springBoneManager?.joints.size && ['mswei','abao','xiaomi'].includes(comic.id)
    ? createRunTorso(vrm,height) : null;
  const hair = comic && vrm.springBoneManager?.joints.size ? bakeHayamaHair(vrm.springBoneManager, time => {
    poseAt(sampleAudition(time,DISTANCE), 0);
    // Grounding adjusts the actor's Y after the humanoid has been posed.
    root.updateMatrixWorld(true);
    torso?.record();
  }, recipe.height / 100) : null;
  function draw(delta){
    needsDraw = false;
    const f=sampleAudition(seconds,DISTANCE);
    torso?.seek(f.time);
    poseAt(f, hair ? 0 : delta);
    if (hair) hair(f.time);
    if (view==='follow') camera.position.x=root.position.x+3;
    $('seek').value=f.time.toFixed(2);
    $('distance').textContent=f.x.toFixed(2)+' / 3.00 m';
    $('elapsed').textContent=f.time.toFixed(2)+' / 5.00 s';
    if(lastPhase!==f.phase){
      lastPhase=f.phase;
      $('status').textContent='試鏡階段：'+phaseName[f.phase];
    }
    renderer.render(scene,camera);
  }
  function setPlaying(value){
    playing=value;
    lastTime=undefined;
    $('play').textContent=value?'暫停':seconds>=AUDITION_SECONDS?'重播':'播放';
  }
  $('actor').textContent=actor.name;
  $('controls').disabled=$('play').disabled=$('seek').disabled=false;
  $('play').onclick=()=>{
    if(playing) return setPlaying(false);
    if(seconds>=AUDITION_SECONDS) seconds=0;
    setPlaying(true);
  };
  $('seek').oninput=e=>{seconds=Number(e.target.value);setPlaying(false);draw(0);};
  const views = ['side','wide','follow'];
  for(const name of views) $(name).onclick=()=>{
    view=name;
    for(const id of views) $(id).setAttribute('aria-pressed',String(id===view));
    frame();
  };
  renderer.setAnimationLoop(now=>{
    if (comic && !playing && !needsDraw) return;
    const dt=lastTime===undefined?0:Math.min(.08,Math.max(0,(now-lastTime)/1000));
    lastTime=now;
    if(playing){
      seconds=Math.min(AUDITION_SECONDS,seconds+dt*Number($('speed').value));
      if(seconds>=AUDITION_SECONDS) setPlaying(false);
    }
    draw(playing?dt:0);
  });
}
load().catch(error=>{$('status').textContent='試鏡未就緒：'+error.message;console.error(error);});
