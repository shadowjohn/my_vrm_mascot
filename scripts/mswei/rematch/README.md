# 魏小姐 1v9 · 天台再戰

本片使用 [cast.json](cast.json) 列出的十位長身版模型與站姿。拍攝前會逐檔核對 SHA-256。輸出集中在專案根目錄下的 `output/rebuild-wei-rematch/`，可直接從原始碼和已收錄的素材重建。

## 重拍

從專案根目錄使用 PowerShell，需 Node.js 20.9 以上、Chrome、FFmpeg 與 ffprobe。完整重拍另需 Python 3、NumPy 和 SciPy。中文字型採 Microsoft JhengHei。先安裝依賴，再用四張圖確認構圖與字型。

```powershell
npm ci --prefix skills/vrm-animation-director/scripts --ignore-scripts --no-audit --no-fund
npm install --prefix output/tall-tools --ignore-scripts --no-save --no-package-lock --no-audit --no-fund esbuild@0.28.2
./scripts/mswei/rematch/render.ps1 -Preview
```

四個試拍鏡頭分別是片頭、兄弟夾擊、大閔格擋與片尾合照，圖片在 `checks/`。以下指令重跑接觸量測、[配樂及音效](audio/README.md)、逐格拍攝、壓片和播放檢查，會覆寫同目錄的舊輸出。

```powershell
./scripts/mswei/rematch/render.ps1
```

輸出為 `3WA-MsWei-1v9-Rematch.mp4`，60 秒、1920×1080、30 fps、立體聲。完整逐格圖、混音、量測和拍攝紀錄仍在時，可使用 `-EncodeOnly` 重新封裝並驗收。Chrome、字型、顯示卡與編碼器版本可能影響影像及影音檔雜湊。

## 調整與檢查

- [rounds.json](rounds.json) 定義出場與攻防時序。[battle.js](battle.js) 編排招式及兄弟夾擊。[tallfight.js](tallfight.js) 依專案 `vrm-action-choreography` 的 `fight.js` 調整長身版步距與握拳方向。
- [camera.js](camera.js) 編排對打鏡頭。[scene.js](scene.js) 處理進場、群演、片尾和組合。[graphics.js](graphics.js) 控制字幕與火花。[events.json](events.json) 對應 99 個音效事件。
- `marks/report.json` 收錄接觸位置。`scanned/report.json` 針對 34 個事件各量測前 4 格、當格和後 7 格的蒙皮投影間距，單位為毫米。負值表示沿攻防軸重疊。這項檢查未涵蓋全片所有衣物和自身碰撞。
- `frames/shoot.json` 記錄使用的資產和渲染環境。[check.cjs](check.cjs) 核對 31 次碰撞、3 次閃避和音效時差，並以 FFmpeg 全片解碼、Chrome 分段播放與片尾檢查，將結果寫入 `verified.json`。
