import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const html = readFileSync(new URL('../character_pool.html', import.meta.url), 'utf8');
const pages = {
  runtime: readFileSync(new URL('../mascot_runtime.html', import.meta.url), 'utf8'),
  demo: readFileSync(new URL('../demo.php', import.meta.url), 'utf8'),
  poseDemo: readFileSync(new URL('../demo.html', import.meta.url), 'utf8'),
  training: readFileSync(new URL('../pose_training_lab.html', import.meta.url), 'utf8'),
  motionCapture: readFileSync(new URL('../motion_capture_lab.html', import.meta.url), 'utf8'),
  compare: readFileSync(new URL('../demo_vrma_vs_pose_json.html', import.meta.url), 'utf8'),
};
const vrmMascotSource = readFileSync(new URL('../js/VrmMascot.js', import.meta.url), 'utf8');
const motionControllerSource = readFileSync(new URL('../js/MotionController.js', import.meta.url), 'utf8');
const humanMotionSource = readFileSync(new URL('../js/HumanMotionLayer.js', import.meta.url), 'utf8');
const lookAtSource = readFileSync(new URL('../js/LookAtController.js', import.meta.url), 'utf8');

function getFunctionBody(source, name) {
  const signature = new RegExp(`(?:async\\s+)?(?:function\\s+)?${name}\\s*\\([^)]*\\)\\s*\\{`);
  const match = signature.exec(source);
  assert.ok(match, `function ${name} should exist`);

  const bodyStart = match.index + match[0].length;
  let depth = 1;
  for (let index = bodyStart; index < source.length; index += 1) {
    if (source[index] === '{') depth += 1;
    if (source[index] === '}') depth -= 1;
    if (depth === 0) return source.slice(bodyStart, index);
  }

  assert.fail(`function ${name} should have a complete body`);
}

function testCharacterActivationIsExplicit() {
  assert.match(html, /import \{ getActiveCharacter, setActiveCharacter \} from ['"]\.\/js\/CharacterPoolClient\.js['"]/);
  assert.match(html, /<button id="activateCharacterButton" class="secondary" type="button" disabled>設為目前角色<\/button>/);
  assert.match(html, /let activeCharacter = getActiveCharacter\(\)/);
  assert.match(html, /setActiveCharacter\(currentCharacter\)/);
  assert.match(html, /active-character-badge/);
  assert.match(html, /activeCharacter\?\.id === item\.id/);

  assert.doesNotMatch(getFunctionBody(html, 'renderCharacters'), /setActiveCharacter\s*\(/);
  const selectBody = getFunctionBody(html, 'selectCharacter');
  assert.doesNotMatch(selectBody, /setActiveCharacter\s*\(/);
  assert.match(selectBody, /\$\('activateCharacterButton'\)\.disabled = false/);

  const activateBody = getFunctionBody(html, 'activateCurrentCharacter');
  assert.match(activateBody, /if \(!currentCharacter\) throw/);
  assert.match(activateBody, /activeCharacter = setActiveCharacter\(currentCharacter\)/);
  assert.match(activateBody, /renderCharacters\(\)/);
  assert.match(activateBody, /目前角色：/);

  const loadBody = getFunctionBody(html, 'loadCharacters');
  assert.match(loadBody, /目前角色：/);
  assert.match(loadBody, /目前角色已移除，請重新選擇/);
  assert.doesNotMatch(loadBody, /setActiveCharacter\s*\(/);

  const initBody = getFunctionBody(html, 'init');
  assert.match(initBody, /activateCharacterButton/);
  assert.match(initBody, /showError/);
}

function testCharacterPoolNormalizesVRM0Orientation() {
  const loadBody = getFunctionBody(html, 'loadModel');
  const normalizeVrm0 = loadBody.indexOf('VRMUtils.rotateVRM0(this.vrm)');

  assert.ok(normalizeVrm0 !== -1, 'Character Pool must normalize VRM 0 orientation');
  assert.doesNotMatch(loadBody, /this\.vrm\.scene\.rotation\.y\s*=\s*Math\.PI/);
}

function testCharacterPoolGuardsBrokenVrmaTracks() {
  const playBody = getFunctionBody(html, 'play');

  assert.match(html, /VrmaPreviewGuard\.js/);
  assert.match(playBody, /resetNormalizedPose/);
  assert.match(playBody, /repairInvalidRestHips\(animation\)/);
  assert.match(playBody, /stabilizeHipsPosition\(clip, this\.vrm\)/);
  assert.match(playBody, /filterPreviewTracks\(clip, this\.vrm, name\)/);
  assert.match(html, /data-motion="victory"/);
  assert.match(html, /data-motion="salute"/);
  assert.match(html, /davinci_victoryIdle\.vrma/);
  assert.match(html, /davinci_salute\.vrma/);
  assert.match(html, /victory:\s*0\.833/);
  assert.match(html, /salute:\s*1\.458/);
  assert.match(playBody, /MOTION_HOLD_TIMES\[name\]/);
}

function testStaleSelectionCannotUpdateUi() {
  const selectBody = getFunctionBody(html, 'selectCharacter');
  const guard = 'if (selectionToken !== selectionVersion) return;';
  const loadGuardText = 'if (!loaded || selectionToken !== selectionVersion) return;';

  assert.match(html, /let selectionVersion = 0/);
  assert.match(selectBody, /const selectionToken = \+\+selectionVersion/);

  const disable = selectBody.indexOf("$('activateCharacterButton').disabled = true");
  const loadModel = selectBody.indexOf('await preview.loadModel');
  const loadGuard = selectBody.indexOf(loadGuardText, loadModel);
  const play = selectBody.indexOf("await preview.play('')", loadGuard);
  const completionGuard = selectBody.indexOf(guard, play);
  const uiUpdates = [
    selectBody.indexOf("$('activateCharacterButton').disabled = false"),
    selectBody.indexOf('renderCharacters()'),
    selectBody.indexOf('renderChecklist()'),
    selectBody.indexOf('setDebug(currentCharacter)'),
    selectBody.indexOf('setStatus(`已載入'),
  ];

  assert.ok(disable !== -1 && disable < loadModel, 'latest selection must disable activation before loading');
  assert.ok(loadModel < loadGuard && loadGuard < play, 'loadModel completion must be guarded');
  assert.ok(play < completionGuard, 'preview completion must be guarded');
  assert.ok(
    uiUpdates.every((index) => index > completionGuard),
    'stale completion must not enable or overwrite rendered UI'
  );
  assert.match(
    selectBody,
    /catch \(error\) \{\s*if \(selectionToken !== selectionVersion\) return;\s*throw error;\s*\}/,
    'stale preview errors must not reach showError'
  );
}

function testPreviewLoadCommitsOnlyLatestGeneration() {
  const loadBody = getFunctionBody(html, 'loadModel');
  const selectBody = getFunctionBody(html, 'selectCharacter');

  assert.match(html, /this\.loadGeneration = 0/);
  assert.match(loadBody, /const loadGeneration = \+\+this\.loadGeneration/);

  const loadAsync = loadBody.indexOf('await loader.loadAsync(url)');
  const generationGuard = loadBody.indexOf(
    'if (loadGeneration !== this.loadGeneration) return false;',
    loadAsync
  );
  const vrmAssignment = loadBody.indexOf('this.vrm = gltf.userData.vrm');
  const sceneAdd = loadBody.indexOf('this.scene.add(this.vrm.scene)');
  const success = loadBody.indexOf('return true', sceneAdd);

  assert.ok(loadAsync < generationGuard, 'generation must be checked after loadAsync');
  assert.ok(generationGuard < vrmAssignment, 'stale load must not assign this.vrm');
  assert.ok(generationGuard < sceneAdd, 'stale load must not add to the scene');
  assert.ok(sceneAdd < success, 'latest load must report a successful commit');

  const loaded = selectBody.indexOf('const loaded = await preview.loadModel(currentCharacter.modelUrl)');
  const loadedGuard = selectBody.indexOf(
    'if (!loaded || selectionToken !== selectionVersion) return;',
    loaded
  );
  const play = selectBody.indexOf("await preview.play('')", loadedGuard);

  assert.ok(loaded !== -1 && loaded < loadedGuard, 'selection must inspect the load result');
  assert.ok(loadedGuard < play, 'failed or stale loads must not reach play');
}

function testPrimaryPagesUseActiveCharacter() {
  for (const [name, source] of Object.entries(pages)) {
    assert.match(
      source,
      /import \{[^}]*DEFAULT_CHARACTER[^}]*getActiveModelUrl[^}]*\} from ['"]\.\/js\/CharacterPoolClient\.js['"]/s,
      `${name} should import the active-character client`
    );
    assert.match(source, /getActiveModelUrl\(\)/, `${name} should resolve the active model URL`);
    assert.match(source, /DEFAULT_CHARACTER\.modelUrl/, `${name} should retain the Alicia fallback`);
  }
}

function testRuntimeLoadsActiveCharacterWithOneFallback() {
  const source = pages.runtime;
  const body = getFunctionBody(source, 'loadRuntimeModel');

  assert.match(source, /import \{ DEFAULT_CHARACTER, getActiveCharacter, getActiveModelUrl \}/);
  assert.match(source, /const activeCharacter = getActiveCharacter\(\)/);
  assert.match(source, /const activeModelUrl = getActiveModelUrl\(\)/);
  assert.match(source, /selector\.options\[0\]\.value = activeModelUrl/);
  assert.match(source, /selector\.options\[0\]\.textContent = activeCharacter\.name/);
  assert.match(body, /await mascot\.load\(url\)/);
  assert.match(body, /return url/);
  assert.match(body, /if \(url === DEFAULT_CHARACTER\.modelUrl\) throw error/);
  assert.match(body, /console\.warn\(/);
  assert.match(body, /selector\.options\[0\]\.value = DEFAULT_CHARACTER\.modelUrl/);
  assert.match(body, /selector\.options\[0\]\.textContent = DEFAULT_CHARACTER\.name/);
  assert.match(body, /await mascot\.load\(DEFAULT_CHARACTER\.modelUrl\)/);
  assert.match(body, /return DEFAULT_CHARACTER\.modelUrl/);
  assert.equal((source.match(/const selector\s*=\s*document\.getElementById\('modelSelector'\)/g) || []).length, 1);
  assert.equal(
    (source.match(/loadRuntimeModel\((?:activeModelUrl|selector\.value)\)\.catch\(error => mascot\.onLoadError\?\.\(error\)\)/g) || []).length,
    2
  );
  assert.doesNotMatch(source, /selector\.addEventListener\('change', async/);
}

function testDemoRetriesDefaultModelOnce() {
  const source = pages.demo;

  assert.match(source, /import \{ DEFAULT_CHARACTER, getActiveModelUrl \}/);
  assert.match(source, /const activeModelUrl = getActiveModelUrl\(\)/);
  assert.match(source, /model: new URL\(activeModelUrl, baseUrl\)\.href/);
  assert.match(source, /if \(activeModelUrl !== DEFAULT_CHARACTER\.modelUrl\)/);
  assert.match(source, /appendLog\(`active model load failed:/);
  assert.match(source, /urls\.model = new URL\(DEFAULT_CHARACTER\.modelUrl, baseUrl\)\.href/);
  assert.match(source, /appendLog\(`\$\{urls\.model\} loaded`\)/);
  assert.doesNotMatch(source, /appendLog\(['"]models\/mascot\.vrm loaded['"]\)/);
}

function testPoseDemoLoadsActiveCharacterWithFallback() {
  const source = pages.poseDemo;
  const loadBody = getFunctionBody(source, 'loadPoseDemoModel');
  const initBody = getFunctionBody(source, 'init');

  assert.match(source, /const ACTIVE_VRM_MODEL_URL = getActiveModelUrl\(\)/);
  assert.match(source, /const ACTIVE_CHARACTER = getActiveCharacter\(\)/);
  assert.match(loadBody, /await state\.mascot\.load\(modelUrl\)/);
  assert.match(loadBody, /if \(modelUrl === DEFAULT_CHARACTER\.modelUrl\) throw error/);
  assert.match(loadBody, /await state\.mascot\.load\(DEFAULT_CHARACTER\.modelUrl\)/);
  assert.match(initBody, /await loadPoseDemoModel\(ACTIVE_VRM_MODEL_URL\)/);
  assert.match(initBody, /setPoseDemoTitle\(loadedModelUrl/);
}

function testPoseDemoSupportsVrm1Runtime() {
  const source = pages.poseDemo;

  assert.match(source, /<script type="importmap">/);
  assert.match(source, /VRMLoaderPlugin/);
  assert.match(source, /window\.THREE\s*=/);
  assert.match(source, /await import\(['"]\.\/js\/VrmMascot\.js['"]\)/);
  assert.doesNotMatch(source, /vendor\/three-vrm\.min\.js/);
  assert.match(vrmMascotSource, /loader\.register\(\(parser\) => new THREE\.VRMLoaderPlugin\(parser\)\)/);
  assert.match(vrmMascotSource, /gltf\.userData\?\.vrm/);
  assert.match(vrmMascotSource, /if \(gltf\.userData\?\.vrm\)/);
  assert.doesNotMatch(vrmMascotSource, /vrm\.scene\.rotation\.y \+= Math\.PI/);
  assert.match(vrmMascotSource, /options\.cameraDistance/);
  assert.match(vrmMascotSource, /#camera\.position\.set\(0\.0, 0\.75, cameraDistance\)/);
  assert.match(motionControllerSource, /getNormalizedBoneNode/);
  assert.doesNotMatch(motionControllerSource, /swapMirroredArmSide/);
  assert.match(motionControllerSource, /retargetMirroredQuaternion/);
  assert.doesNotMatch(motionControllerSource, /#applyMirroredShoulderBasis/);
  assert.match(motionControllerSource, /typeof humanoid\?\.getNormalizedBoneNode === 'function'/);
  assert.match(humanMotionSource, /getNormalizedBoneNode/);
  assert.match(lookAtSource, /getNormalizedBoneNode/);
}

function testTrainingPreviewUsesLoadAsAuthority() {
  const source = pages.training;
  const body = getFunctionBody(source, 'bootAliciaPreview');
  const loadBody = getFunctionBody(source, 'loadTrainingModel');

  assert.match(source, /const ACTIVE_VRM_MODEL_URL = getActiveModelUrl\(\)/);
  assert.match(body, /async function loadTrainingModel\(modelUrl\)/);
  assert.match(loadBody, /await state\.mascot\.load\(modelUrl\)/);
  assert.match(loadBody, /return modelUrl/);
  assert.match(loadBody, /if \(modelUrl === DEFAULT_CHARACTER\.modelUrl\) throw error/);
  assert.match(loadBody, /console\.warn\(/);
  assert.match(loadBody, /await state\.mascot\.load\(DEFAULT_CHARACTER\.modelUrl\)/);
  assert.match(loadBody, /return DEFAULT_CHARACTER\.modelUrl/);
  assert.match(body, /const loadedModelUrl = await loadTrainingModel\(ACTIVE_VRM_MODEL_URL\)/);
  assert.match(body, /loadedModelUrl !== ACTIVE_VRM_MODEL_URL/);
  assert.match(body, /已改用 Alicia/);
  assert.doesNotMatch(body, /fetch\([^)]*HEAD/);

  const disposeMascot = body.indexOf("if (typeof state.mascot?.dispose === 'function') state.mascot.dispose()");
  const clearMascot = body.indexOf('state.mascot = null', disposeMascot);
  assert.ok(disposeMascot !== -1 && clearMascot !== -1, 'training failure must dispose and clear the mascot');
  assert.ok(disposeMascot < clearMascot, 'training mascot must be disposed before its reference is cleared');
}

function testMotionCaptureChecksActiveThenDefault() {
  const source = pages.motionCapture;
  const body = getFunctionBody(source, 'bootAliciaPreview');
  const loadBody = getFunctionBody(source, 'loadPreviewModel');

  assert.match(source, /const ACTIVE_VRM_MODEL_URL = getActiveModelUrl\(\)/);
  assert.match(body, /let previewModelUrl = ACTIVE_VRM_MODEL_URL/);
  assert.match(body, /let hasModel = await checkModelAvailable\(previewModelUrl\)/);
  assert.match(body, /if \(!hasModel && previewModelUrl !== DEFAULT_CHARACTER\.modelUrl\)/);
  assert.match(body, /previewModelUrl = DEFAULT_CHARACTER\.modelUrl/);
  assert.match(body, /hasModel = await checkModelAvailable\(DEFAULT_VRM_MODEL_URL\)/);
  assert.match(loadBody, /await state\.mascot\.load\(previewModelUrl\)/);
  assert.match(loadBody, /if \(previewModelUrl === DEFAULT_CHARACTER\.modelUrl\) throw error/);
  assert.match(loadBody, /console\.warn\(/);
  assert.match(loadBody, /await state\.mascot\.load\(DEFAULT_VRM_MODEL_URL\)/);
  assert.match(body, /previewModelUrl = await loadPreviewModel\(previewModelUrl\)/);
  assert.match(body, /previewModelUrl !== ACTIVE_VRM_MODEL_URL/);
  assert.match(body, /using Alicia/);
  assert.match(body, /Skeleton JSON export remains usable/);
}

function testCompareKeepsBothPanesOnOneModel() {
  const source = pages.compare;
  const directLoadBody = getFunctionBody(source, 'loadModel');
  const panesBody = getFunctionBody(source, 'loadComparisonPanes');
  const loadBody = getFunctionBody(source, 'loadComparisonModel');
  const initBody = getFunctionBody(source, 'init');

  assert.match(source, /const ACTIVE_VRM_MODEL_URL = getActiveModelUrl\(\)/);
  assert.match(panesBody, /await Promise\.allSettled\(\[\s*state\.vrmaPreview\.loadModel\(modelUrl\),\s*state\.poseMascot\.load\(modelUrl\),?\s*\]\)/);
  assert.match(panesBody, /results\.find\(\(result\) => result\.status === 'rejected'\)/);
  assert.match(panesBody, /if \(failure\) throw failure\.reason/);
  assert.match(panesBody, /return modelUrl/);
  assert.match(loadBody, /return await loadComparisonPanes\(modelUrl\)/);
  assert.match(loadBody, /if \(modelUrl === DEFAULT_CHARACTER\.modelUrl\) throw error/);
  assert.match(loadBody, /console\.warn\(/);
  assert.match(loadBody, /return loadComparisonPanes\(DEFAULT_CHARACTER\.modelUrl\)/);
  assert.match(initBody, /await Promise\.all\(\[\s*loadComparisonModel\(ACTIVE_VRM_MODEL_URL\),\s*loadRows\(\),?\s*\]\)/);

  const loadAsync = directLoadBody.indexOf('const gltf = await loader.loadAsync(url)');
  const nextVrm = directLoadBody.indexOf('const nextVrm = gltf.userData.vrm', loadAsync);
  const stopAction = directLoadBody.indexOf('if (this.action) this.action.stop()', nextVrm);
  const clearMixer = directLoadBody.indexOf('this.mixer = null', stopAction);
  const clearAction = directLoadBody.indexOf('this.action = null', clearMixer);
  const oldVrm = directLoadBody.indexOf('const oldVrm = this.vrm', clearAction);
  const removeCurrent = directLoadBody.indexOf('this.scene.remove(oldVrm.scene)', oldVrm);
  const disposeCurrent = directLoadBody.indexOf('DirectVRMUtils.deepDispose(oldVrm.scene)', removeCurrent);
  const assignNext = directLoadBody.indexOf('this.vrm = nextVrm', disposeCurrent);
  const normalizeNext = directLoadBody.indexOf('DirectVRMUtils.removeUnnecessaryVertices(this.vrm.scene)', assignNext);
  const addNext = directLoadBody.indexOf('this.scene.add(this.vrm.scene)', normalizeNext);

  assert.ok(
    [loadAsync, nextVrm, stopAction, clearMixer, clearAction, oldVrm, removeCurrent, disposeCurrent, assignNext, normalizeNext, addNext]
      .every((index) => index !== -1),
    'comparison replacement lifecycle markers must all exist'
  );
  assert.ok(loadAsync < nextVrm, 'replacement must start only after the next model loads');
  assert.ok(nextVrm < stopAction && stopAction < clearMixer && clearMixer < clearAction, 'existing animation state must stop before replacement');
  assert.ok(clearAction < oldVrm && oldVrm < removeCurrent, 'current model must be captured before scene removal');
  assert.ok(removeCurrent < disposeCurrent && disposeCurrent < assignNext, 'current model must be disposed before assigning the next model');
  assert.ok(assignNext < normalizeNext && normalizeNext < addNext, 'the next model must be normalized before it is added');
}

testCharacterActivationIsExplicit();
testCharacterPoolNormalizesVRM0Orientation();
testCharacterPoolGuardsBrokenVrmaTracks();
testStaleSelectionCannotUpdateUi();
testPreviewLoadCommitsOnlyLatestGeneration();
testPrimaryPagesUseActiveCharacter();
testRuntimeLoadsActiveCharacterWithOneFallback();
testDemoRetriesDefaultModelOnce();
testPoseDemoLoadsActiveCharacterWithFallback();
testPoseDemoSupportsVrm1Runtime();
testTrainingPreviewUsesLoadAsAuthority();
testMotionCaptureChecksActiveThenDefault();
testCompareKeepsBothPanesOnOneModel();
console.log('PASS testCharacterActivationIsExplicit');
console.log('PASS testStaleSelectionCannotUpdateUi');
console.log('PASS testPreviewLoadCommitsOnlyLatestGeneration');
console.log('PASS testPrimaryPagesUseActiveCharacter');
console.log('PASS testRuntimeLoadsActiveCharacterWithOneFallback');
console.log('PASS testDemoRetriesDefaultModelOnce');
console.log('PASS testTrainingPreviewUsesLoadAsAuthority');
console.log('PASS testMotionCaptureChecksActiveThenDefault');
console.log('PASS testCompareKeepsBothPanesOnOneModel');
