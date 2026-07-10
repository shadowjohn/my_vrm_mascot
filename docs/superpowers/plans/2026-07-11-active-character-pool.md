# Active Character Pool Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Promote the existing Character Pool into the shared active-character source for five primary pages, with Alicia fallback and local-only licensed VRM imports.

**Architecture:** `GET /api/characters` merges a virtual built-in Alicia record with ignored local character records. A small synchronous `CharacterPoolClient` stores only the active character snapshot in `localStorage`; consuming pages resolve that model URL without adding API calls and retry Alicia once when loading fails.

**Tech Stack:** Python 3, Flask, JavaScript ES modules, browser `localStorage`, Three.js/three-vrm already present in the project, Node assert-based tests.

---

## File Map

**Create:**

- `js/CharacterPoolClient.js` — active-character snapshot validation and localStorage access only.
- `scratch/test_character_pool_client.mjs` — deterministic client behavior test with an in-memory storage stub.
- `scratch/test_active_character_pages.mjs` — Character Pool UI and five-page static integration contract.

**Modify:**

- `server.py` — virtual Alicia record, reserved ID, and required external-license metadata.
- `scratch/test_character_pool_api.py` — API regression coverage.
- `character_pool.html` — explicit active-character command and badge.
- `mascot_runtime.html` — active model initialization with Alicia fallback.
- `demo.php` — active showcase model with Alicia fallback.
- `pose_training_lab.html` — active preview model with Alicia fallback.
- `motion_capture_lab.html` — active optional preview model with Alicia fallback.
- `demo_vrma_vs_pose_json.html` — one active model shared by both comparison panes.
- `README.md` — active-character usage and local-only asset policy.
- `history.md` — completed milestone and Unity accessory-pool follow-up.

**Local-only outputs, never staged:**

- `local_assets/characters/sayo/`
- `local_assets/characters/maid_melonzzam/`
- `local_assets/characters/green_simple/`

---

### Task 1: Add Built-in Alicia And External Metadata Validation

**Files:**

- Modify: `server.py:50,236-279,2025-2092`
- Modify: `scratch/test_character_pool_api.py`

- [ ] **Step 1: Extend the API test first**

Add a fixture helper and assertions to `scratch/test_character_pool_api.py`:

```python
def prepare_pool(module, tmp_base):
    module.BASE_DIR = tmp_base
    module.CHARACTER_POOL_DIR = tmp_base / "local_assets" / "characters"
    models_dir = tmp_base / "models"
    models_dir.mkdir(parents=True)
    (models_dir / "mascot.vrm").write_bytes(b"builtin-alicia")
    return module.app.test_client()
```

Update the valid multipart payload so external metadata is explicit:

```python
"sourceUrl": "https://example.test/sample",
"license": "Local test only; redistribution prohibited",
```

The existing `author: tester` field remains. Add these checks:

```python
list_body = client.get("/api/characters").get_json()
assert [item["id"] for item in list_body["characters"]] == ["alicia"]
assert list_body["characters"][0]["modelUrl"] == "models/mascot.vrm"
assert list_body["characters"][0]["readOnly"] is True

reserved = client.post(
    "/api/characters/import",
    data={
        "id": "alicia",
        "name": "Duplicate Alicia",
        "author": "tester",
        "sourceUrl": "https://example.test/alicia",
        "license": "test",
        "model": (BytesIO(b"fake-vrm"), "alicia.vrm"),
    },
    content_type="multipart/form-data",
)
assert reserved.status_code == 409

for missing_field in ("author", "sourceUrl", "license"):
    payload = {
        "id": f"missing_{missing_field.lower()}",
        "name": "Invalid Character",
        "author": "tester",
        "sourceUrl": "https://example.test/invalid",
        "license": "test",
        "model": (BytesIO(b"fake-vrm"), "invalid.vrm"),
    }
    payload.pop(missing_field)
    response = client.post(
        "/api/characters/import",
        data=payload,
        content_type="multipart/form-data",
    )
    assert response.status_code == 400

read_only = client.patch("/api/characters/alicia", json={"name": "Changed"})
assert read_only.status_code == 409
```

After the valid local import, expect both records in stable order:

```python
characters = client.get("/api/characters").get_json()["characters"]
assert [item["id"] for item in characters] == ["alicia", "sample_001"]
assert characters[1]["sourceType"] == "local"
```

- [ ] **Step 2: Run the test and verify RED**

Run:

```powershell
python scratch\test_character_pool_api.py
```

Expected: FAIL because Alicia is absent and missing metadata is still accepted.

- [ ] **Step 3: Implement the minimal API changes**

Near `CHARACTER_POOL_DIR`, add:

```python
BUILTIN_CHARACTER_ID = "alicia"
```

Add the virtual record helper before `_list_characters()`:

```python
def _builtin_character():
    model_path = BASE_DIR / "models" / "mascot.vrm"
    if not model_path.is_file():
        return None
    return {
        "id": BUILTIN_CHARACTER_ID,
        "name": "Alicia",
        "model": "models/mascot.vrm",
        "modelUrl": "models/mascot.vrm",
        "sourceType": "builtin",
        "status": "approved",
        "readOnly": True,
    }
```

Start `_list_characters()` with the built-in record:

```python
characters = []
builtin = _builtin_character()
if builtin:
    characters.append(builtin)
if not CHARACTER_POOL_DIR.is_dir():
    return characters
```

In `characters_import()`, immediately after deriving `character_id`, reject the reserved ID and validate the existing fields:

```python
if character_id == BUILTIN_CHARACTER_ID:
    return jsonify({"ok": False, "error": "角色 ID alicia 為內建保留值"}), 409

required_metadata = {
    "author": request.form.get("author"),
    "sourceUrl": request.form.get("sourceUrl"),
    "license": request.form.get("license"),
}
missing = [name for name, value in required_metadata.items() if not str(value or "").strip()]
if missing:
    return jsonify({"ok": False, "error": f"缺少角色來源欄位: {', '.join(missing)}"}), 400
```

Add `"sourceType": "local"` to the persisted character object. At the start of `characters_update()`, reject the built-in record:

```python
if _safe_character_id(character_id) == BUILTIN_CHARACTER_ID:
    return jsonify({"ok": False, "error": "內建角色不可修改"}), 409
```

- [ ] **Step 4: Run the API test and verify GREEN**

Run:

```powershell
python scratch\test_character_pool_api.py
```

Expected: `test_character_pool_api: ok`.

- [ ] **Step 5: Commit the API contract**

```powershell
git add -- server.py scratch\test_character_pool_api.py
git commit -m "feat: expose Alicia in character pool"
```

---

### Task 2: Add The LocalStorage Character Client

**Files:**

- Create: `js/CharacterPoolClient.js`
- Create: `scratch/test_character_pool_client.mjs`

- [ ] **Step 1: Write the failing Node test**

Create `scratch/test_character_pool_client.mjs`:

```javascript
import assert from 'node:assert/strict';
import {
  ACTIVE_CHARACTER_STORAGE_KEY,
  DEFAULT_CHARACTER,
  getActiveCharacter,
  getActiveModelUrl,
  setActiveCharacter,
} from '../js/CharacterPoolClient.js';

function createStorage(initial = {}) {
  const values = new Map(Object.entries(initial));
  return {
    getItem: (key) => values.has(key) ? values.get(key) : null,
    setItem: (key, value) => values.set(key, String(value)),
    removeItem: (key) => values.delete(key),
    value: (key) => values.get(key),
  };
}

const empty = createStorage();
assert.deepEqual(getActiveCharacter(empty), DEFAULT_CHARACTER);
assert.equal(getActiveModelUrl(empty), 'models/mascot.vrm');

const storage = createStorage();
setActiveCharacter({
  id: 'sayo',
  name: 'Sayo',
  modelUrl: 'local_assets/characters/sayo/model.vrm',
  license: 'must not be persisted here',
}, storage);
assert.deepEqual(getActiveCharacter(storage), {
  id: 'sayo',
  name: 'Sayo',
  modelUrl: 'local_assets/characters/sayo/model.vrm',
});
assert.deepEqual(JSON.parse(storage.value(ACTIVE_CHARACTER_STORAGE_KEY)), getActiveCharacter(storage));

for (const value of ['{broken', '{}', '{"id":"x","name":"","modelUrl":"x.vrm"}']) {
  const invalid = createStorage({ [ACTIVE_CHARACTER_STORAGE_KEY]: value });
  assert.deepEqual(getActiveCharacter(invalid), DEFAULT_CHARACTER);
  assert.equal(invalid.value(ACTIVE_CHARACTER_STORAGE_KEY), undefined);
}

assert.throws(() => setActiveCharacter({ id: '', name: 'X', modelUrl: 'x.vrm' }, storage), TypeError);
console.log('PASS test_character_pool_client');
```

- [ ] **Step 2: Run the test and verify RED**

Run:

```powershell
node scratch\test_character_pool_client.mjs
```

Expected: FAIL with `ERR_MODULE_NOT_FOUND` for `CharacterPoolClient.js`.

- [ ] **Step 3: Implement the client**

Create `js/CharacterPoolClient.js`:

```javascript
export const ACTIVE_CHARACTER_STORAGE_KEY = 'vrmMascot.activeCharacter.v1';

export const DEFAULT_CHARACTER = Object.freeze({
  id: 'alicia',
  name: 'Alicia',
  modelUrl: 'models/mascot.vrm',
});

function normalizeCharacter(value) {
  if (!value || typeof value !== 'object') return null;
  const character = {
    id: String(value.id || '').trim(),
    name: String(value.name || '').trim(),
    modelUrl: String(value.modelUrl || '').trim(),
  };
  return character.id && character.name && character.modelUrl ? character : null;
}

function resolveStorage(storage) {
  return storage || globalThis.localStorage;
}

export function getActiveCharacter(storage) {
  const target = resolveStorage(storage);
  try {
    const raw = target?.getItem(ACTIVE_CHARACTER_STORAGE_KEY);
    if (!raw) return DEFAULT_CHARACTER;
    const character = normalizeCharacter(JSON.parse(raw));
    if (character) return character;
  } catch (error) {
    console.warn('Invalid active character storage', error);
  }
  target?.removeItem(ACTIVE_CHARACTER_STORAGE_KEY);
  return DEFAULT_CHARACTER;
}

export function setActiveCharacter(character, storage) {
  const normalized = normalizeCharacter(character);
  if (!normalized) throw new TypeError('character requires id, name, and modelUrl');
  resolveStorage(storage).setItem(ACTIVE_CHARACTER_STORAGE_KEY, JSON.stringify(normalized));
  return normalized;
}

export function getActiveModelUrl(storage) {
  return getActiveCharacter(storage).modelUrl;
}
```

- [ ] **Step 4: Run the test and verify GREEN**

Run:

```powershell
node scratch\test_character_pool_client.mjs
```

Expected: `PASS test_character_pool_client`.

- [ ] **Step 5: Commit the client**

```powershell
git add -- js\CharacterPoolClient.js scratch\test_character_pool_client.mjs
git commit -m "feat: persist active character selection"
```

---

### Task 3: Separate Character Preview From Activation

**Files:**

- Modify: `character_pool.html`
- Create: `scratch/test_active_character_pages.mjs`

- [ ] **Step 1: Write the failing Character Pool UI contract**

Create `scratch/test_active_character_pages.mjs`:

```javascript
import assert from 'node:assert/strict';
import fs from 'node:fs';

const pool = fs.readFileSync(new URL('../character_pool.html', import.meta.url), 'utf8');
assert.match(pool, /CharacterPoolClient\.js/);
assert.match(pool, /id="activateCharacterButton"/);
assert.match(pool, /setActiveCharacter\(currentCharacter\)/);
assert.match(pool, /active-character-badge/);
assert.match(pool, /activeCharacter\?\.id === item\.id/);
console.log('PASS character pool active UI contract');
```

- [ ] **Step 2: Run the test and verify RED**

Run:

```powershell
node scratch\test_active_character_pages.mjs
```

Expected: FAIL because the activation control is absent.

- [ ] **Step 3: Add the explicit activation UI**

Add an Active badge style without changing the existing preview-card selection style:

```css
.active-character-badge {
  color: #07110d;
  background: var(--gold);
  border-radius: 4px;
  padding: 2px 5px;
  font-size: 11px;
  justify-self: start;
}
```

Add this command above the checklist:

```html
<button id="activateCharacterButton" class="secondary" type="button" disabled>設為目前角色</button>
```

Import and initialize the client inside the existing module:

```javascript
import { getActiveCharacter, setActiveCharacter } from './js/CharacterPoolClient.js';

let activeCharacter = getActiveCharacter();
```

Inside each character card template, add:

```javascript
${activeCharacter?.id === item.id ? '<span class="active-character-badge">Active</span>' : ''}
```

At the end of `selectCharacter()`, enable the command:

```javascript
$('activateCharacterButton').disabled = false;
```

Add and bind the command:

```javascript
function activateCurrentCharacter() {
  if (!currentCharacter) throw new Error('請先選擇角色');
  activeCharacter = setActiveCharacter(currentCharacter);
  renderCharacters();
  setStatus(`目前角色：${activeCharacter.name}`);
}

$('activateCharacterButton').addEventListener('click', () => {
  try {
    activateCurrentCharacter();
  } catch (error) {
    showError(error);
  }
});
```

Replace the final `loadCharacters().then(() => setStatus('Ready'))` initialization with a stale-selection check:

```javascript
loadCharacters().then(() => {
  const activeExists = characters.some((item) => item.id === activeCharacter.id);
  setStatus(activeExists
    ? `目前角色：${activeCharacter.name}`
    : '目前角色已移除，請重新選擇');
}).catch(showError);
```

Do not call `setActiveCharacter()` from the card click or `selectCharacter()` path.

- [ ] **Step 4: Run the UI contract and existing API test**

Run:

```powershell
node scratch\test_active_character_pages.mjs
python scratch\test_character_pool_api.py
```

Expected: both commands pass.

- [ ] **Step 5: Commit the Character Pool UI**

```powershell
git add -- character_pool.html scratch\test_active_character_pages.mjs
git commit -m "feat: activate characters from pool"
```

---

### Task 4: Connect The Five Primary Pages

**Files:**

- Modify: `scratch/test_active_character_pages.mjs`
- Modify: `mascot_runtime.html`
- Modify: `demo.php`
- Modify: `pose_training_lab.html`
- Modify: `motion_capture_lab.html`
- Modify: `demo_vrma_vs_pose_json.html`

- [ ] **Step 1: Expand the static contract first**

Append to `scratch/test_active_character_pages.mjs`:

```javascript
const primaryPages = [
  'mascot_runtime.html',
  'demo.php',
  'pose_training_lab.html',
  'motion_capture_lab.html',
  'demo_vrma_vs_pose_json.html',
];

for (const name of primaryPages) {
  const html = fs.readFileSync(new URL(`../${name}`, import.meta.url), 'utf8');
  assert.match(html, /CharacterPoolClient\.js/, `${name} must import the active-character client`);
  assert.match(html, /getActiveModelUrl\(\)/, `${name} must resolve the active model`);
  assert.match(html, /DEFAULT_CHARACTER\.modelUrl/, `${name} must keep Alicia fallback`);
}

const compare = fs.readFileSync(new URL('../demo_vrma_vs_pose_json.html', import.meta.url), 'utf8');
assert.match(compare, /loadComparisonModel\(ACTIVE_VRM_MODEL_URL\)/);
console.log('PASS primary active character page contracts');
```

- [ ] **Step 2: Run the test and verify RED**

Run:

```powershell
node scratch\test_active_character_pages.mjs
```

Expected: FAIL first on `mascot_runtime.html`.

- [ ] **Step 3: Update `mascot_runtime.html`**

Add the import:

```javascript
import { DEFAULT_CHARACTER, getActiveCharacter, getActiveModelUrl } from './js/CharacterPoolClient.js';
```

Replace the existing `const selector = document.getElementById('modelSelector');` initialization block before the first `mascot.load`; do not add a second `selector` declaration. Use this block and one-retry loader:

```javascript
const activeCharacter = getActiveCharacter();
const selector = document.getElementById('modelSelector');
selector.options[0].value = getActiveModelUrl();
selector.options[0].textContent = activeCharacter.name;

async function loadRuntimeModel(url) {
  try {
    await mascot.load(url);
    return url;
  } catch (error) {
    if (url === DEFAULT_CHARACTER.modelUrl) throw error;
    console.warn(`Active character failed, falling back to Alicia: ${url}`, error);
    selector.options[0].value = DEFAULT_CHARACTER.modelUrl;
    selector.options[0].textContent = DEFAULT_CHARACTER.name;
    await mascot.load(DEFAULT_CHARACTER.modelUrl);
    return DEFAULT_CHARACTER.modelUrl;
  }
}

loadRuntimeModel(selector.value).catch((error) => mascot.onLoadError?.(error));
```

Change the selector event to call `loadRuntimeModel(selector.value)` instead of `mascot.load(selector.value)`.

- [ ] **Step 4: Update `demo.php`**

Add the import beside the other module imports:

```javascript
import { DEFAULT_CHARACTER, getActiveModelUrl } from './js/CharacterPoolClient.js';
```

Resolve the model in the existing `urls` object:

```javascript
const activeModelUrl = getActiveModelUrl();
const urls = {
  model: new URL(activeModelUrl, baseUrl).href,
  semanticMotionLibrary: new URL('manifests/semantic_motion_library.json', baseUrl).href,
  showcaseEvents: new URL('manifests/showcase_events.json', baseUrl).href,
};
```

Replace the direct load with:

```javascript
try {
  await mascot.load(urls.model);
} catch (error) {
  if (activeModelUrl === DEFAULT_CHARACTER.modelUrl) throw error;
  appendLog(`active model failed; fallback Alicia: ${error?.message || error}`);
  urls.model = new URL(DEFAULT_CHARACTER.modelUrl, baseUrl).href;
  await mascot.load(urls.model);
}
appendLog(`${urls.model} loaded`);
```

Remove the obsolete hardcoded `appendLog('models/mascot.vrm loaded')` call.

- [ ] **Step 5: Update `pose_training_lab.html`**

Add:

```javascript
import { DEFAULT_CHARACTER, getActiveModelUrl } from './js/CharacterPoolClient.js';
const ACTIVE_VRM_MODEL_URL = getActiveModelUrl();
```

In `bootAliciaPreview()`, replace the direct HEAD/load sequence with a local one-retry helper:

```javascript
async function loadTrainingModel() {
  try {
    await state.mascot.load(ACTIVE_VRM_MODEL_URL);
    return ACTIVE_VRM_MODEL_URL;
  } catch (error) {
    if (ACTIVE_VRM_MODEL_URL === DEFAULT_CHARACTER.modelUrl) throw error;
    console.warn('Active training model failed; fallback Alicia', error);
    await state.mascot.load(DEFAULT_CHARACTER.modelUrl);
    return DEFAULT_CHARACTER.modelUrl;
  }
}
```

Use `await loadTrainingModel()` after creating `state.mascot`. Delete only the active-model HEAD request; `VrmMascot.load()` remains the authoritative availability/parse check.

- [ ] **Step 6: Update `motion_capture_lab.html`**

Add:

```javascript
import { DEFAULT_CHARACTER, getActiveModelUrl } from './js/CharacterPoolClient.js';
const ACTIVE_VRM_MODEL_URL = getActiveModelUrl();
```

In `bootAliciaPreview()`, use this availability and load sequence:

```javascript
let previewModelUrl = ACTIVE_VRM_MODEL_URL;
if (!await checkModelAvailable(previewModelUrl) && previewModelUrl !== DEFAULT_CHARACTER.modelUrl) {
  previewModelUrl = DEFAULT_CHARACTER.modelUrl;
}
if (!await checkModelAvailable(previewModelUrl)) {
  state.mascot = null;
  state.previewAdapter = new AliciaMotionPreviewAdapter();
  state.traceOverlay.setMascot(null);
  setStatus(`Preview unavailable: ${previewModelUrl} not found. Skeleton JSON export remains usable.`, 'error');
  return;
}
```

Load `previewModelUrl` instead of the old constant. Preserve the existing catch block and optional Skeleton JSON behavior.

- [ ] **Step 7: Update `demo_vrma_vs_pose_json.html`**

Add:

```javascript
import { DEFAULT_CHARACTER, getActiveModelUrl } from './js/CharacterPoolClient.js';
const ACTIVE_VRM_MODEL_URL = getActiveModelUrl();
```

Replace the direct model `Promise.all` in `init()` with:

```javascript
async function loadComparisonModel(modelUrl) {
  try {
    await Promise.all([
      state.vrmaPreview.loadModel(modelUrl),
      state.poseMascot.load(modelUrl),
    ]);
    return modelUrl;
  } catch (error) {
    if (modelUrl === DEFAULT_CHARACTER.modelUrl) throw error;
    console.warn('Active comparison model failed; fallback Alicia', error);
    await Promise.all([
      state.vrmaPreview.loadModel(DEFAULT_CHARACTER.modelUrl),
      state.poseMascot.load(DEFAULT_CHARACTER.modelUrl),
    ]);
    return DEFAULT_CHARACTER.modelUrl;
  }
}

await Promise.all([
  loadComparisonModel(ACTIVE_VRM_MODEL_URL),
  loadRows(),
]);
```

Both panes must always receive the same URL.

- [ ] **Step 8: Run page contracts and existing regressions**

Run:

```powershell
node scratch\test_active_character_pages.mjs
node scratch\test_character_inspector_ui.mjs
node scratch\test_showcase_pack.mjs
node scratch\test_pose_training_lab.mjs
node scratch\test_motion_capture_lab.mjs
node scratch\test_demo_vrma_compare_page.mjs
```

Expected: all six commands exit `0` and print their existing PASS messages.

- [ ] **Step 9: Commit the five-page integration**

```powershell
git add -- scratch\test_active_character_pages.mjs mascot_runtime.html demo.php pose_training_lab.html motion_capture_lab.html demo_vrma_vs_pose_json.html
git commit -m "feat: use active character in primary pages"
```

---

### Task 5: Import The First Licensed Local Characters

**Files:**

- Local-only: `local_assets/characters/sayo/`
- Local-only: `local_assets/characters/maid_melonzzam/`
- Local-only: `local_assets/characters/green_simple/`
- Local-only: `local_assets/characters/maid-tianye/`
- Local-only: `local_assets/characters/practice-07/`

- [ ] **Step 1: Start the local server**

Run:

```powershell
.\run_server.bat
```

Expected: `http://127.0.0.1:8765/character_pool.html` responds.

- [ ] **Step 2: Acquire each model through its normal download flow**

Open and re-check:

- `https://booth.pm/en/items/7185501`
- `https://booth.pm/en/items/4645887`
- `https://booth.pm/en/items/4454689`
- `https://hub.vroid.com/en/characters/5785172947945818920/models/3567585654559619816`
- `https://hub.vroid.com/en/characters/9064953823652069028/models/6650520238696563313`

Download only when the current page and included license match the design spec. Complete BOOTH login or confirmation in the normal user-visible flow. Do not automate around login, CAPTCHA, purchase, or disabled downloads.

Normalize the downloaded VRM files to these local staging paths before upload:

```text
D:\Downloads\character_pool\sayo.vrm
D:\Downloads\character_pool\maid_melonzzam.vrm
D:\Downloads\character_pool\green_simple.vrm
```

The two approved VRoid Hub files were acquired on 2026-07-11 through the normal terms-confirmation flow and staged directly under their ignored local directories:

```text
local_assets/characters/maid-tianye/maid-tianye.vrm
local_assets/characters/practice-07/practice-07.vrm
```

- [ ] **Step 3: Import through the Character Pool UI**

Use `http://127.0.0.1:8765/character_pool.html` and enter these records:

```text
ID: sayo
Name: さよ
Author: atelierYOZORA
Source URL: https://booth.pm/en/items/7185501
License: Commercial and modification allowed; redistribution prohibited; credit optional. Rechecked on import date.
Commercial: true
Redistribution: false
Modification: true
```

```text
ID: maid_tianye
Name: 田野／女僕裝
Author: Location
Source URL: https://hub.vroid.com/en/characters/5785172947945818920/models/3567585654559619816
License: Avatar use allowed; corporate and individual commercial use, redistribution, and alterations prohibited; attribution not required. Rechecked 2026-07-11.
Commercial: false
Redistribution: false
Modification: false
```

```text
ID: practice_07
Name: 練習07
Author: 藪貓の星爆年糕
Source URL: https://hub.vroid.com/en/characters/9064953823652069028/models/6650520238696563313
License: Avatar use allowed; corporate and individual commercial use, redistribution, and alterations prohibited; attribution required. Rechecked 2026-07-11.
Commercial: false
Redistribution: false
Modification: false
```

```text
ID: maid_melonzzam
Name: Maid
Author: melonzzam
Source URL: https://booth.pm/en/items/4645887
License: Modification allowed; redistribution prohibited; broadcast attribution required; commercial use not confirmed. Rechecked on import date.
Commercial: false
Redistribution: false
Modification: true
```

```text
ID: green_simple
Name: Green Simple Avatar
Author: Daisies and Mushrooms
Source URL: https://booth.pm/en/items/4454689
License: Modification allowed; resale and redistribution prohibited; video use requires credit; commercial use not confirmed. Rechecked on import date.
Commercial: false
Redistribution: false
Modification: true
```

If a current or bundled license conflicts, do not import that record; record the exact skipped reason in the phase report instead of weakening the metadata.

- [ ] **Step 4: Verify the local pool and Git boundary**

Run:

```powershell
$characters = Invoke-RestMethod 'http://127.0.0.1:8765/api/characters'
$characters.characters | Select-Object id,name,sourceType,status | Format-Table
git status --short
```

Expected: Alicia plus every legally imported local character appear. `git status --short` does not list any VRM, archive, texture, thumbnail, or `local_assets/characters` path.

No commit is created for this task.

---

### Task 6: Browser Smoke Test, Documentation, And Full Verification

**Files:**

- Modify: `README.md`
- Modify: `history.md`

- [ ] **Step 1: Run the browser workflow**

At `http://127.0.0.1:8765/character_pool.html`:

1. Select an external character card and verify only the center preview changes.
2. Open `mascot_runtime.html` in another tab and verify it still shows Alicia.
3. Return to Character Pool and press `設為目前角色`.
4. Reload each primary page and verify the selected character loads.
5. Replace the active snapshot in DevTools with malformed JSON, reload one page, and verify Alicia loads and the key is cleared.
6. Restore the external character as active.

Use this localStorage key throughout:

```text
vrmMascot.activeCharacter.v1
```

- [ ] **Step 2: Update README**

Add a short `Active Character Pool` section containing:

```markdown
## Active Character Pool

`character_pool.html` 可預覽 local-only VRM，並以「設為目前角色」將 active character 保存到 `localStorage`。主 Runtime、Showcase、Pose Training、Motion Capture 與 VRMA/Pose JSON 比較頁會共用該角色；模型失效時回退 Alicia。

第三方 VRM 固定存放於 ignored `local_assets/characters/`，不得加入 Git 或 release。每筆角色必須保存來源、作者與授權條件。
```

- [ ] **Step 3: Update history and accessory follow-up**

Prepend these bullets under `## 2026-07-11` in `history.md`:

```markdown
- 完成 Active Character Pool：Alicia 作為 built-in record，外部角色留在 ignored local assets；目前角色以 `localStorage` 在五個主流程頁面共用，模型失效時回退 Alicia。
- 角色池分離 preview 與 activate，保存來源、作者、授權與 compatibility checklist；受限制的 VRoid Hub 模型不下載、不匯入。
- 下一階段保留 Unity 配件素材池：管理帽子、外套等可合法使用的 3D asset、來源、授權與角色掛載點。
```

- [ ] **Step 4: Run the complete focused verification**

Run:

```powershell
python scratch\test_character_pool_api.py
node scratch\test_character_pool_client.mjs
node scratch\test_active_character_pages.mjs
node scratch\test_character_inspector_ui.mjs
node scratch\test_showcase_pack.mjs
node scratch\test_pose_training_lab.mjs
node scratch\test_motion_capture_lab.mjs
node scratch\test_demo_vrma_compare_page.mjs
python -m py_compile server.py
git diff --check
```

Expected: every test exits `0`, Python compilation is silent, and `git diff --check` prints nothing.

- [ ] **Step 5: Confirm no third-party binaries are staged**

Run:

```powershell
git diff --cached --name-only
git status --short
```

Expected: only source, tests, README, and history are visible. Existing `db.sqlite-shm` / `db.sqlite-wal` may remain untracked; no `local_assets/characters` or downloaded asset is listed.

- [ ] **Step 6: Commit documentation**

```powershell
git add -- README.md history.md
git commit -m "docs: record active character pool"
```

---

## Final Review Gate

After all tasks:

1. Request a final code review across the full implementation range.
2. Fix all Critical and Important findings, then rerun focused verification.
3. Confirm the only accepted residual scope is legacy/special pages and the deferred Unity accessory pool.
4. Use `superpowers:finishing-a-development-branch` to choose merge, PR, keep, or discard.
