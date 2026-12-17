# Active Character Pool 設計規格

## 目標

將既有 M21.1 Character Pool Collector 升級為五個主流程頁面的共用角色來源。使用者可在 `character_pool.html` 預覽角色，再明確設為目前角色；選擇保存於瀏覽器 `localStorage`，不新增 server-side active state。

本階段同時建立可稽核的本機角色素材規則：Alicia 作為 built-in 預設角色，外部 VRM 僅保存於 ignored `local_assets/characters/`，不得進 Git 或 release。

## 既有基礎

專案已有：

- `character_pool.html`：VRM 匯入、角色列表、3D 預覽、VRMA 動作測試與 checklist。
- `GET /api/characters`：列出 `local_assets/characters/*/character.json`。
- `POST /api/characters/import`：匯入 `.vrm` 與來源、作者、授權 metadata。
- `PATCH /api/characters/<id>`：更新角色 metadata 與測試結果。
- `scratch/test_character_pool_api.py`：匯入與列表基本驗證。
- Workbench 已有 Character Pool 入口。

目前角色池登錄數為 0；`models/mascot.vrm` 存在，但尚未作為角色池項目回傳。

## 範圍

### 本階段包含

1. 將 Alicia 以 virtual built-in record 加入 `GET /api/characters`，不複製 `models/mascot.vrm`。
2. 在 Character Pool 中分離「預覽」與「設為目前角色」。
3. 將 active character snapshot 寫入 `localStorage`。
4. 讓下列五個主流程頁面使用 active model：
   - `mascot_runtime.html`
   - `demo.php`
   - `pose_training_lab.html`
   - `motion_capture_lab.html`
   - `demo_vrma_vs_pose_json.html`
5. active record 無效、模型不存在或 VRM 載入失敗時，回退 `models/mascot.vrm`。
6. 匯入授權清楚、允許下載的免費外部 VRM，素材只保存在 local assets。
7. 在 `history.md` 記錄完成狀態，並將 Unity 帽子、外套等配件素材池列為下一個 TODO。

### 本階段不包含

- Legacy demo、Combat Lab、OpenMVS 或其他特殊實驗頁。
- Server-side 全域 active character。
- URL `?character=` 覆寫。
- 角色刪除、批次匯入、搜尋、標籤、縮圖生成或角色商城。
- 自動爬取 BOOTH、VRoid Hub，或繞過登入與下載限制。
- Unity 配件掛載、換裝或骨架綁定。
- 將第三方 VRM、貼圖或縮圖加入 Git/release。

## 架構

### Built-in Alicia

`GET /api/characters` 在 `models/mascot.vrm` 存在時，於 local characters 前加入 Alicia record：

```json
{
  "id": "alicia",
  "name": "Alicia",
  "model": "models/mascot.vrm",
  "modelUrl": "models/mascot.vrm",
  "sourceType": "builtin",
  "status": "approved",
  "readOnly": true
}
```

Built-in record 不寫入 `local_assets/characters/`，也不可透過現有 PATCH API 修改。local character 若使用保留 ID `alicia`，import 必須回 `409`。

### Active Character Snapshot

新增 `js/CharacterPoolClient.js`，只負責同步讀寫 active selection，不負責模型載入或 API 存取。

固定 localStorage key：

```text
vrmMascot.activeCharacter.v1
```

內容只保留執行期需要的最小 snapshot：

```json
{
  "id": "sayo",
  "name": "Sayo",
  "modelUrl": "local_assets/characters/sayo/model.vrm"
}
```

Client 提供三個函式：

- `getActiveCharacter()`：解析並驗證 snapshot；格式錯誤時清除並回傳 Alicia。
- `setActiveCharacter(character)`：只接受非空 `id`、`name`、`modelUrl`，寫入最小 snapshot。
- `getActiveModelUrl()`：回傳 active `modelUrl`，沒有有效資料時回傳 `models/mascot.vrm`。

消費頁面不再為了載入角色呼叫 `/api/characters`。這避免每個頁面重複 API client，也讓選角在相同 origin 的頁面間立即共用。

## Character Pool UI

角色卡點擊仍只更新 `currentCharacter`、3D preview 與 compatibility checklist，不改全站 active selection。

右側新增一個明確的「設為目前角色」按鈕。成功寫入 localStorage 後：

- 目前角色卡顯示 `Active` 標記。
- Header status 顯示 active character name。
- 預覽與 active 可以是不同角色。
- 切換角色卡不會意外改變其他頁面。

頁面初始化時先讀 active snapshot；若 active ID 存在於 API list，顯示 Active。若 snapshot 指向已移除角色，保留 fallback 行為並提示重新選角。

## 主流程整合

五個主流程頁面只替換「預設 VRM URL 的決定方式」，不改各自的動畫、姿勢、相機或 UI 邏輯。

每頁在第一次載入 VRM 前呼叫 `getActiveModelUrl()`：

```javascript
const modelUrl = getActiveModelUrl();
```

若載入 active model 失敗，該頁只重試一次 Alicia；Alicia 也失敗時沿用原本 error UI。不得無限 retry。

`demo_vrma_vs_pose_json.html` 的左右比較區必須使用同一 active model URL，避免 VRMA 與 Pose JSON 用不同角色造成假差異。

`motion_capture_lab.html` 缺模型時仍須保留 Skeleton JSON export，維持既有 optional preview 行為。

## 外部角色素材政策

外部角色必須符合以下條件才可匯入：

1. 來源頁明確允許下載或提供 VRM 檔。
2. `sourceUrl`、`author`、`license` 不得留空。
3. `allowCommercialUse`、`allowRedistribution`、`allowModification` 依來源條款逐項記錄，不做推測。
4. 禁止再散布的角色只可本機使用，不進 Git、release 或公開部署。
5. VRoid Hub 顯示 `Can you use this model? No` 的模型不得下載、匯入或以其他方式擷取。

第一批候選為 Alicia 加下列三個 BOOTH 免費 VRM，以及兩個已確認可使用的 VRoid Hub VRM：

| ID | 顯示名稱 | 來源 | 初步授權判讀 |
| --- | --- | --- | --- |
| `sayo` | さよ | [BOOTH item 7185501](https://booth.pm/en/items/7185501) | 可商用、可修改、禁止再散布；credit 非必要。 |
| `maid_melonzzam` | Maid | [BOOTH item 4645887](https://booth.pm/en/items/4645887) | 可修改、禁止再散布；broadcast 需標註來源；商用未明示，先記 `false`。 |
| `green_simple` | Green Simple Avatar | [BOOTH item 4454689](https://booth.pm/en/items/4454689) | 可修改、禁止轉售與再散布；影片使用需 credit；商用未明示，先記 `false`。 |
| `maid_tianye` | 田野／女僕裝 | [VRoid Hub model 3567585654559619816](https://hub.vroid.com/en/characters/5785172947945818920/models/3567585654559619816) | 允許 avatar、暴力及性表現；禁止公司及個人商用、再散布與修改；credit 非必要。 |
| `practice_07` | 練習07 | [VRoid Hub model 6650520238696563313](https://hub.vroid.com/en/characters/9064953823652069028/models/6650520238696563313) | 允許 avatar、暴力及性表現；禁止公司及個人商用、再散布與修改；必須標註作者。 |

每筆在實際下載前必須重新核對商品頁與壓縮包內授權。若條款與上表衝突，以較嚴格條件記錄；若仍不清楚則跳過，不以「免費」代替授權。BOOTH 或 VRoid Hub 若要求登入或使用者確認，由使用者在正常網站流程完成，不做自動爬取或繞過。上述兩個 VRoid Hub 模型已於 2026-07-11 依網站正常流程確認條款並下載，本機檔案仍不得進 Git、release 或公開部署。

## 錯誤處理

- localStorage JSON 損毀：清除該 key，回退 Alicia。
- active snapshot 缺欄位：視為無效並回退 Alicia。
- `/api/characters` 中單筆 local metadata 損毀：維持既有 skip 行為，不影響其他角色。
- 匯入保留 ID `alicia`：回 `409`。
- 外部模型 404 或 VRM parse failure：頁面顯示一次警告並重試 Alicia。
- Alicia 也載入失敗：使用頁面原本錯誤狀態，不隱藏錯誤。

## 測試

### Python API Test

擴充 `scratch/test_character_pool_api.py`：

- `models/mascot.vrm` 存在時 list 第一筆為 read-only Alicia。
- local character 與 Alicia 合併且 ID 不重複。
- import `alicia` 回 `409`。
- 外部角色缺 `sourceUrl`、`author` 或 `license` 時回 `400`。
- 原有 import/list/PATCH 行為不退化。

### JavaScript Test

新增一支小型 Node test 驗證 `CharacterPoolClient`：

- 無 localStorage 時回 Alicia。
- set/get round trip。
- 只保存最小 snapshot。
- malformed JSON、缺欄位與空值回退 Alicia。

### Static Integration Test

新增或擴充單一 static contract test，確認五個主流程頁面：

- 引入 `CharacterPoolClient.js`。
- 預設載入路徑由 `getActiveModelUrl()` 決定。
- active load failure 有 Alicia fallback。
- `demo_vrma_vs_pose_json.html` 左右使用同一 model URL。

## 驗收條件

1. Character Pool 顯示 Alicia 與所有合法 local characters。
2. 預覽角色不會改變 active selection。
3. 按「設為目前角色」後，重新開啟五個主流程頁面會載入該角色。
4. active localStorage 損毀、角色被移除或模型載入失敗時，頁面可回退 Alicia。
5. 既有角色動作測試與 compatibility checklist 可繼續使用。
6. 第三方 VRM 與 metadata 只存在 ignored local assets；Git diff 不包含外部 binary。

## 後續 TODO

1. 建立 Unity 配件素材池，管理帽子、外套等可合法使用的 3D asset、來源、授權與角色掛載點。
2. 角色級 pose preset、`boneOffsets`、`manualCorrections` 與 motion compatibility profile。
3. Legacy / Combat / OpenMVS 頁面接入 active character。
4. 搜尋、標籤、縮圖、刪除與批次匯入。
