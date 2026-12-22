# 灰階五人組 · Q 版重拍

從專案根目錄使用 PowerShell。需要 Node.js 20.9 以上、Chrome、FFmpeg（含 ffprobe）、Python 3.10 以上、NumPy 和 OpenCV。沿用動畫導演的 Playwright、Three.js 與專案建模工具使用的 esbuild。

```powershell
npm ci --prefix skills/vrm-animation-director/scripts --ignore-scripts --no-audit --no-fund
npm install --prefix output/tall-tools --ignore-scripts --no-save --no-package-lock --no-audit --no-fund esbuild@0.28.2
python -m pip install numpy opencv-python
node scripts/gray-five-q/shoot.cjs --out frames --width 1440 --height 776 --fps 30 --end 386
python -B scripts/gray-five-q/finish.py
python -B scripts/gray-five-q/validate_timing.py
```

輸出在 `output/gray-five-q-rebuild/`，重跑會更新同名檔案。快速試拍可單獨執行 `node scripts/gray-five-q/shoot.cjs --times "0,3.8,6.7,8,10,12"`，圖檔寫入 `checks/`。

- [角色清單](q-sources.json) 核對五組 Q 版 VRM 和 VRMA 的 SHA-256。[場景](scene.js) 按[分鏡資料](ref/cues.json) 合成橫移及特寫，[材質](material.js) 依角色網格座標繪製表情。
- [封裝與實播](finish.py) 從[已收錄的方形版](../../docs/comic-cast/GrayFiveQ/3WA-Gray-Five-Q.mp4) 複製 AAC。驗證兩版各 386 格、灰階、方形版上下各 332 像素黑邊、音訊封包與取樣，再以 Chrome 分段實播。結果在 `verified.json`。可用 `--verify-only` 檢查已有重拍影片。
- [時序驗收](validate_timing.py) 在 720 × 388 的有效畫面以五個臉部區域追蹤開場位移，檢查第 113 格硬切、四次疊化和兩版亮度差。格號自 0 開始。區域已採用 Q 版驗收值，結果在 `timing-verified.json`。
