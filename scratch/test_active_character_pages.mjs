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

testCharacterActivationIsExplicit();
console.log('PASS testCharacterActivationIsExplicit');
