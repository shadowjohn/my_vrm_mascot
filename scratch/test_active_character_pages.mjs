import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const html = readFileSync(new URL('../character_pool.html', import.meta.url), 'utf8');

function getFunctionBody(source, name) {
  const signature = new RegExp(`(?:async\\s+)?function\\s+${name}\\s*\\([^)]*\\)\\s*\\{`);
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

function testStaleSelectionCannotUpdateUi() {
  const selectBody = getFunctionBody(html, 'selectCharacter');
  const guard = 'if (selectionToken !== selectionVersion) return;';

  assert.match(html, /let selectionVersion = 0/);
  assert.match(selectBody, /const selectionToken = \+\+selectionVersion/);

  const disable = selectBody.indexOf("$('activateCharacterButton').disabled = true");
  const loadModel = selectBody.indexOf('await preview.loadModel');
  const loadGuard = selectBody.indexOf(guard, loadModel);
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

testCharacterActivationIsExplicit();
testStaleSelectionCannotUpdateUi();
console.log('PASS testCharacterActivationIsExplicit');
console.log('PASS testStaleSelectionCannotUpdateUi');
