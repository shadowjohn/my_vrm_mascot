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

function resolveStorage(storage) {
  if (storage !== undefined) return storage;

  try {
    return globalThis.localStorage;
  } catch {
    return undefined;
  }
}

export function getActiveCharacter(storage) {
  const resolvedStorage = resolveStorage(storage);

  try {
    const stored = resolvedStorage?.getItem(ACTIVE_CHARACTER_STORAGE_KEY);
    if (stored == null) return DEFAULT_CHARACTER;
    return normalizeCharacter(JSON.parse(stored));
  } catch {
    try {
      resolvedStorage?.removeItem?.(ACTIVE_CHARACTER_STORAGE_KEY);
    } catch {
      // localStorage 清理失敗不應阻止預設角色載入。
    }
    return DEFAULT_CHARACTER;
  }
}

export function setActiveCharacter(character, storage) {
  const resolvedStorage = resolveStorage(storage);
  if (typeof resolvedStorage?.setItem !== 'function') {
    throw new TypeError('Storage is unavailable');
  }

  const normalized = normalizeCharacter(character);
  resolvedStorage.setItem(ACTIVE_CHARACTER_STORAGE_KEY, JSON.stringify(normalized));
  return normalized;
}

export function getActiveModelUrl(storage) {
  return getActiveCharacter(storage).modelUrl;
}
