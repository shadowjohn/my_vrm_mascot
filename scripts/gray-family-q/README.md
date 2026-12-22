# 灰階五人組 · 大閔一家＋阿寶重拍

[兩版成片與分鏡](../../docs/comic-cast/GrayFamilyQ/README.md) · [模型及站姿清單](q-sources.json)

從專案根目錄執行。依照[前作的安裝說明](../gray-five-q/README.md)準備 Node.js、Chrome、FFmpeg、Python、NumPy、OpenCV、Playwright、Three.js 與 esbuild。這版與前作共用[分鏡時序](../gray-five-q/ref/cues.json)，從[前作方形版](../../docs/comic-cast/GrayFiveQ/3WA-Gray-Five-Q.mp4)複製音軌。

```powershell
node scripts/gray-family-q/shoot.cjs --out frames --width 1440 --height 776 --fps 30 --end 386
python -B scripts/gray-family-q/finish.py
python -B scripts/gray-family-q/validate_timing.py
```

輸出位於 `output/gray-family-q-rebuild/`。快速檢視各鏡可執行 `node scripts/gray-family-q/shoot.cjs --times 0,1.8,3.7,4.6,6.7,8.6,10.6,12.55`。截圖寫入 `checks/`。

[場景腳本](scene.js)依蒙皮後的眼位對齊鏡頭。阿寶放下地圖和鉛筆，瀏海和銀髮使用她自己的材質分區。[臉部材質](material.js)保留大閔的露齒笑，重新設計二世、二世之一和阿寶的眉眼與嘴角。原模型不會被改寫。
