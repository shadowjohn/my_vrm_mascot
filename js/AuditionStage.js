import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { VRMLoaderPlugin, VRMUtils } from '@pixiv/three-vrm';
import { VRMAnimationLoaderPlugin, createVRMAnimationClip } from '@pixiv/three-vrm-animation';
import { DEFAULT_CHARACTER, getActiveCharacter } from './CharacterPoolClient.js';
import { AUDITION_SECONDS, sampleAudition, pinHorizontalTranslation } from './AuditionTimeline.js';

const $ = id => document.getElementById(id);
const phaseName = { stand:'站立', run:'跑步', stop:'停下' };
const RUN_URL = 'motions/showcase/davinci3_standardRun.vrma';
const LIBRARY_RUN_URL = 'local_assets/vrma/external/davinci_3dchat_batch3/davinci3_standardRun.vrma';
const DISTANCE = 3;
const rigHeight = vrm => vrm.humanoid.getNormalizedBoneNode('head')?.getWorldPosition(new THREE.Vector3()).y || 1.45;

async function load() {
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
  let actor=getActiveCharacter();
  const loadVrm=async url=>{
    const vrm=(await modelLoader.loadAsync(url)).userData.vrm;
    if(!vrm?.humanoid) throw new Error('模型沒有 VRM 骨架');
    return vrm;
  };
  const modelPromise=loadVrm(actor.modelUrl).catch(error=>{
    if(actor.modelUrl===DEFAULT_CHARACTER.modelUrl) throw error;
    actor=DEFAULT_CHARACTER;
    $('status').textContent='目前角色無法載入，改用 Alicia。';
    return loadVrm(actor.modelUrl);
  });
  const [vrm, animationFile]=await Promise.all([modelPromise,animLoader.loadAsync(RUN_URL).catch(()=>animLoader.loadAsync(LIBRARY_RUN_URL))]);
  if(vrm.meta?.metaVersion==='0') VRMUtils.rotateVRM0(vrm);
  const root=new THREE.Group();
  root.add(vrm.scene);
  scene.add(root);
  const height=rigHeight(vrm);
  root.rotation.y=Math.PI/2;
  vrm.scene.traverse(mesh=>{ if(mesh.isSkinnedMesh) mesh.frustumCulled=false; });
  const animation=animationFile.userData.vrmAnimations?.[0];
  if(!animation) throw new Error('跑步素材缺少 VRMA 動畫');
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
  // Lower the arms along the actual rig, not a guessed signed Z rotation.
  // Set the posture before activating the mixer so fades return to this pose.
  for(const side of ['left','right']) {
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
  let view='side', seconds=0, playing=false, lastTime;
  let lastPhase;
  function frame(){
    const aspect=Math.max(1,stage.clientWidth)/Math.max(1,stage.clientHeight);
    const halfW=Math.max(2.75, height*.87*aspect),halfH=halfW/aspect;
    camera.left=-halfW;camera.right=halfW;camera.top=halfH;camera.bottom=-halfH;
    camera.position.set(view==='side'?0:4.5,height*.73+(view==='side'?.6:1.05),7);
    camera.lookAt(0,height*.57,0);
    camera.updateProjectionMatrix();
    renderer.setSize(Math.max(1,stage.clientWidth),Math.max(1,stage.clientHeight),false);
  }
  new ResizeObserver(frame).observe(stage);
  frame();
  function draw(delta){
    const f=sampleAudition(seconds,DISTANCE);
    root.position.x=f.x-DISTANCE/2;
    action.time=f.clipTime%clip.duration;
    action.setEffectiveWeight(f.weight);
    mixer.update(0);
    vrm.update(delta);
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
  for(const name of ['side','wide']) $(name).onclick=()=>{
    view=name;
    for(const id of ['side','wide']) $(id).setAttribute('aria-pressed',String(id===view));
    frame();
  };
  renderer.setAnimationLoop(now=>{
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
