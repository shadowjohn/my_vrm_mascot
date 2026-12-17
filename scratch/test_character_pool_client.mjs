import assert from 'node:assert/strict';
import {
  ACTIVE_CHARACTER_STORAGE_KEY,
  DEFAULT_CHARACTER,
  getActiveCharacter,
  getActiveModelUrl,
  setActiveCharacter,
} from '../js/CharacterPoolClient.js';

function createStorage(entries = []) {
  const data = new Map(entries);

  return {
    getItem(key) {
      return data.has(key) ? data.get(key) : null;
    },
    setItem(key, value) {
      data.set(key, String(value));
    },
    removeItem(key) {
      data.delete(key);
    },
    has(key) {
      return data.has(key);
    },
  };
}

function createStoredCharacter(value) {
  return createStorage([[ACTIVE_CHARACTER_STORAGE_KEY, value]]);
}

function withGlobalLocalStorage(descriptor, callback) {
  const originalDescriptor = Object.getOwnPropertyDescriptor(globalThis, 'localStorage');

  try {
    if (descriptor) Object.defineProperty(globalThis, 'localStorage', descriptor);
    else delete globalThis.localStorage;
    callback();
  } finally {
    if (originalDescriptor) {
      Object.defineProperty(globalThis, 'localStorage', originalDescriptor);
    } else {
      delete globalThis.localStorage;
    }
  }
}

function testEmptyStorageReturnsFrozenDefault() {
  const storage = createStorage();

  assert.equal(ACTIVE_CHARACTER_STORAGE_KEY, 'vrmMascot.activeCharacter.v1');
  assert.equal(Object.isFrozen(DEFAULT_CHARACTER), true);
  assert.deepEqual(DEFAULT_CHARACTER, {
    id: 'alicia',
    name: 'Alicia',
    modelUrl: 'models/mascot.vrm',
  });
  assert.equal(getActiveCharacter(storage), DEFAULT_CHARACTER);
  assert.equal(getActiveModelUrl(storage), 'models/mascot.vrm');
}

function testValidCharacterIsReturned() {
  const character = {
    id: 'mira',
    name: 'Mira',
    modelUrl: 'models/mira.vrm',
  };
  const storage = createStoredCharacter(JSON.stringify(character));

  assert.deepEqual(getActiveCharacter(storage), character);
  assert.equal(getActiveModelUrl(storage), 'models/mira.vrm');
}

function testUsesGlobalLocalStorageWhenStorageIsOmitted() {
  const storage = createStorage();
  const character = { id: 'mira', name: 'Mira', modelUrl: 'models/mira.vrm' };

  withGlobalLocalStorage({ configurable: true, value: storage }, () => {
    assert.deepEqual(setActiveCharacter(character), character);
    assert.deepEqual(getActiveCharacter(), character);
    assert.equal(getActiveModelUrl(), character.modelUrl);
  });
}

function testGetReturnsDefaultWithoutGlobalLocalStorage() {
  withGlobalLocalStorage(null, () => {
    assert.equal(getActiveCharacter(), DEFAULT_CHARACTER);
  });
}

function testGetReturnsDefaultWhenGlobalStorageGetterThrows() {
  withGlobalLocalStorage({
    configurable: true,
    get() {
      throw new DOMException('denied', 'SecurityError');
    },
  }, () => {
    assert.equal(getActiveCharacter(), DEFAULT_CHARACTER);
  });
}

function testGetReturnsDefaultWhenGetItemThrows() {
  const storage = {
    getItem() {
      throw new Error('read failed');
    },
  };

  assert.equal(getActiveCharacter(storage), DEFAULT_CHARACTER);
}

function testGetReturnsDefaultWhenRemoveItemThrows() {
  const storage = {
    getItem() {
      return '{broken';
    },
    removeItem() {
      throw new Error('cleanup failed');
    },
  };

  assert.equal(getActiveCharacter(storage), DEFAULT_CHARACTER);
}

function testSetWithoutStorageThrowsClearTypeError() {
  const character = { id: 'mira', name: 'Mira', modelUrl: 'models/mira.vrm' };

  withGlobalLocalStorage(null, () => {
    assert.throws(
      () => setActiveCharacter(character),
      { name: 'TypeError', message: 'Storage is unavailable' }
    );
  });
}

function testSetItemErrorIsPreserved() {
  const storageError = new Error('quota exceeded');
  const storage = {
    setItem() {
      throw storageError;
    },
  };

  assert.throws(
    () => setActiveCharacter({ id: 'mira', name: 'Mira', modelUrl: 'models/mira.vrm' }, storage),
    (error) => error === storageError
  );
}

function testSetNormalizesAndDoesNotPersistMetadata() {
  const storage = createStorage();
  const normalized = setActiveCharacter({
    id: '  mira  ',
    name: '  Mira  ',
    modelUrl: '  models/mira.vrm  ',
    license: 'CC-BY',
  }, storage);

  assert.deepEqual(normalized, {
    id: 'mira',
    name: 'Mira',
    modelUrl: 'models/mira.vrm',
  });
  assert.deepEqual(
    JSON.parse(storage.getItem(ACTIVE_CHARACTER_STORAGE_KEY)),
    normalized
  );
}

function testBrokenJsonIsRemovedAndReturnsDefault() {
  const storage = createStoredCharacter('{broken');

  assert.equal(getActiveCharacter(storage), DEFAULT_CHARACTER);
  assert.equal(storage.has(ACTIVE_CHARACTER_STORAGE_KEY), false);
}

function testInvalidRequiredFieldsAreRemovedAndReturnDefault() {
  const valid = { id: 'mira', name: 'Mira', modelUrl: 'models/mira.vrm' };
  const cases = [
    ['id', 'missing'],
    ['id', 'blank'],
    ['name', 'missing'],
    ['name', 'blank'],
    ['modelUrl', 'missing'],
    ['modelUrl', 'blank'],
  ];

  for (const [field, state] of cases) {
    const character = { ...valid };
    if (state === 'missing') delete character[field];
    else character[field] = '   ';
    const storage = createStoredCharacter(JSON.stringify(character));

    assert.equal(getActiveCharacter(storage), DEFAULT_CHARACTER, `${state} ${field}`);
    assert.equal(storage.has(ACTIVE_CHARACTER_STORAGE_KEY), false, `${state} ${field}`);
  }
}

function testInvalidSetThrows() {
  const storage = createStorage();

  assert.throws(
    () => setActiveCharacter({ id: 'mira', name: 'Mira' }, storage),
    TypeError
  );
  assert.throws(
    () => setActiveCharacter({ id: 'mira', name: ' ', modelUrl: 'models/mira.vrm' }, storage),
    TypeError
  );
  assert.equal(storage.has(ACTIVE_CHARACTER_STORAGE_KEY), false);
}

const tests = [
  testEmptyStorageReturnsFrozenDefault,
  testValidCharacterIsReturned,
  testUsesGlobalLocalStorageWhenStorageIsOmitted,
  testGetReturnsDefaultWithoutGlobalLocalStorage,
  testGetReturnsDefaultWhenGlobalStorageGetterThrows,
  testGetReturnsDefaultWhenGetItemThrows,
  testGetReturnsDefaultWhenRemoveItemThrows,
  testSetWithoutStorageThrowsClearTypeError,
  testSetItemErrorIsPreserved,
  testSetNormalizesAndDoesNotPersistMetadata,
  testBrokenJsonIsRemovedAndReturnsDefault,
  testInvalidRequiredFieldsAreRemovedAndReturnDefault,
  testInvalidSetThrows,
];

for (const test of tests) {
  test();
  console.log(`PASS ${test.name}`);
}
