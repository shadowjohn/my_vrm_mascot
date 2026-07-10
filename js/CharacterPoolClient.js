export const ACTIVE_CHARACTER_STORAGE_KEY = 'vrmMascot.activeCharacter.v1';

export const DEFAULT_CHARACTER = Object.freeze({
  id: 'alicia',
  name: 'Alicia',
  modelUrl: 'models/mascot.vrm',
});

const REQUIRED_FIELDS = ['id', 'name', 'modelUrl'];

function normalizeCharacter(character) {
  const normalized = {};

  for (const field of REQUIRED_FIELDS) {
    if (typeof character?.[field] !== 'string' || !character[field].trim()) {
      throw new TypeError(`Character ${field} must be a non-empty string`);
    }
    normalized[field] = character[field].trim();
  }

  return normalized;
}

export function getActiveCharacter(storage = globalThis.localStorage) {
  const stored = storage.getItem(ACTIVE_CHARACTER_STORAGE_KEY);
  if (stored === null) return DEFAULT_CHARACTER;

  try {
    return normalizeCharacter(JSON.parse(stored));
  } catch {
    storage.removeItem(ACTIVE_CHARACTER_STORAGE_KEY);
    return DEFAULT_CHARACTER;
  }
}

export function setActiveCharacter(character, storage = globalThis.localStorage) {
  const normalized = normalizeCharacter(character);
  storage.setItem(ACTIVE_CHARACTER_STORAGE_KEY, JSON.stringify(normalized));
  return normalized;
}

export function getActiveModelUrl(storage = globalThis.localStorage) {
  return getActiveCharacter(storage).modelUrl;
}
