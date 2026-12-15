# VRM Mascot 工作台導覽

主要入口：`http://127.0.0.1:8765/`（`index.html`）。舊的 `portal.html` 書籤仍可用，會將查詢參數和頁內定位帶到主入口。

## 平常怎麼用

1. [角色庫](../character_pool.html)：從本機匯入 VRM，預覽後明確啟用一個角色。
2. [動作庫](../data.html)：找已整理的姿勢與 VRMA。要找新片段才開 [Motion Mine](../motion_template_lab.html)；要從影片或骨架資料做新動作才開 [Motion Capture Lab](../motion_capture_lab.html)。
3. [演出預覽](../mascot_runtime.html)：用選定的角色驗收表情、待機與動作。要確認轉換差異，再用 [VRMA／Pose JSON 對照](../demo_vrma_vs_pose_json.html)。

## 頁面怎麼分工

| 區域 | 整理方式 |
| --- | --- |
| 角色、動作、演出 | 三頁同屬日常流程，頁首可直接互通；分別管理模型、動作資料與即時演出。有 Pose JSON 的資料列可按「用目前角色試播」，角色載入後按「播放動作庫片段」；不會自動播放或修改模型、動作檔和資料庫。 |
| 動作預覽 | 完整 VRMA／Pose JSON 的 VRMA 資料列，只留一個「對照動作」主入口；只有一種格式時原樣預覽。舊播放器網址照常保留。 |
| 動作製作 | Motion Mine 找片段，Motion Capture 做影片或骨架擷取，Image Pose 處理圖片，姿勢校正頁做修整。不把背景作業塞進即時播放器。 |
| 展示與研究 | Acting Bridge、場景展示和舊版校正保留原網址，不列入日常操作順序。 |

## 要改哪一層

| 項目 | 入口／來源 |
| --- | --- |
| 角色選擇 | `character_pool.html`、`js/CharacterPoolClient.js`；角色的預覽／啟用與造型編輯是兩回事 |
| 動作素材與資料庫 | `data.html`、`pose_db.py`、本機 `db.sqlite`；素材檔與資料庫不是同一份 |
| 演出控制 | `mascot_runtime.html`、`js/VrmMascot.js`、`js/MotionController.js`、`js/ExpressionController.js` |
| 深入驗證與研究 | `scratch/` 放測試與研究工具；`examples/` 放範例與報告；`docs/superpowers/` 與 `agent.md` 保存舊設計及經驗，不當成操作入口 |
| 本機素材與產物 | `models/`、`local_assets/`、`output/`、`dist/`（Git 忽略）；不要把素材、資料庫或封裝產物當成要整理掉的暫存檔 |

本機工作台與寫入操作用 `run_server.bat`；靜態展示不能取代本機 Flask／SQLite。素材授權不等於程式授權，第三方角色不要直接放進發行包。

## 快速驗證

在專案根目錄執行：

```powershell
node scratch/test_workbench_portal.mjs
node scratch/test_active_character_pages.mjs
node scratch/test_vrma_preview_guard.mjs
```

若角色的方向或手腳對不上，先對比中立姿勢和抬手，再查 VRM 0.x／1.x 的軸向差異；不要先用換骨頭名稱掩蓋。詳見 [角色流程筆記](superpowers/specs/2026-07-12-vrm-character-pipeline-skill-design.md)。
## 角色試鏡台
從首頁開啟「角色試鏡台」會沿用角色庫指定的角色。首段是 5 秒、3 公尺的站立 → 跑步 → 停下，用固定側拍或斜前全身查看，可減速、拖拉時間軸、重播。舞台是水平位移的唯一來源；VRMA 保留關節動作與骨盆上下起伏。這是本機試鏡，不是 E8 整合；目前沒有腳底鎖定、服裝拆件或布料模擬。