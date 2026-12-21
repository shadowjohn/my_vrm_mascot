# 拍攝指令與自訂場景

以專案根目錄為工作目錄。安裝見 [SKILL.md](../SKILL.md)。以下兩個內建範例都是四秒。每次執行請給新的輸出檔名。

```powershell
$d = 'skills/vrm-animation-director/scripts'
python "$d/score.py" --duration 4 --cue 1.5:jump --cue 2.5:land --output output/run.wav
node "$d/render.mjs" --scene motion --audio output/run.wav --out output/run.mp4
python "$d/score.py" --duration 4 --style action --cue 1.5:hit --cue 3:hit --output output/block.wav
node "$d/render.mjs" --scene action --duration 4 --audio output/block.wav --out output/block.mp4
```

`motion` 在第 45 幀起跳、第 60 幀越過欄架、第 75 幀落下，計數從 0 開始。`action` 在第 45 幀出拳碰到格擋，接著大閔在第 90 幀反踢。換演員要重新量間距。魏小姐左腕有手錶，改右手格擋可讓鞋底先碰到手。

## 命令選項

| 用途 | 參數與規則 |
|---|---|
| 量測 | `--verify motion`、`--verify action` 或 `--verify all`，不寫成片。 |
| 指定場景 | `--scene motion`、`--scene action` 或可信任的本機 `.mjs`、`.js`。 |
| 取單格 | `--at 1.5 --out output/preview.png` 以秒為單位，可單獨跳到任一時刻。 |
| 輸出影片 | `--out output/take.mp4` 預設四秒、30 fps、無聲。`--duration 60 --fps 24` 會拍 1440 幀，片長乘幀率須為整數。延長範例不會自動編排新動作。 |
| 配樂 | `--audio output/take.wav` 讀取第一條聲軌，長音檔依片長裁切，短音檔可能無法通過時長檢查。 |
| 畫幅 | `--width 1280 --height 720` 是預設值。使用偶數，豎幅請重新取景。 |
| 瀏覽器 | 預設 `--browser chrome`，可改為已安裝的 `msedge`，或用 `--browser chromium` 搭配已安裝的 Playwright Chromium。 |

## 新場景

把以下內容另存為 `output/take.mjs`。`setup` 只執行一次，回傳接受絕對秒數的取景函式。切鏡時這裡僅移動相機，讓動作延續。模型全身預覽可先移除第二鏡。

```js
import { loadActor } from '@3wa/actor'
import { stage, ease } from '@3wa/stage'

export async function setup(width, height) {
  const { add, camera, draw } = stage(width, height)
  const actor = await loadActor('Xiaomi')
  add(actor)
  return t => {
    const wave = ease(1.65, 2.15, t) * (1 - ease(3.4, 4, t))
    actor.update(t, { lift: 0.45, dance: 0.5, wave })
    if (t < 2) {
      camera.position.set(0.75 - 0.3 * t, 1.1, 3.5)
      camera.lookAt(0, 0.74, 0)
    } else {
      camera.position.set(-0.2, 1, 2.6 - 0.25 * ease(0, 2, t - 2))
      camera.lookAt(0, 0.93, 0)
    }
    return draw()
  }
}
```

```powershell
node skills/vrm-animation-director/scripts/render.mjs --scene output/take.mjs --at 2 --out output/close.png
node skills/vrm-animation-director/scripts/render.mjs --scene output/take.mjs --out output/take.mp4
```

- 腳本支援 `three`、`three/addons/`、`@pixiv/three-vrm`、`@pixiv/three-vrm-animation` 及 `@3wa/actor`、`@3wa/fight`、`@3wa/contact`、`@3wa/stage`。自訂模組可用相對路徑匯入同目錄及子目錄的 JS。若自行建 WebGLRenderer，保留繪圖緩衝區，回傳精確寬高的 HTMLCanvasElement。
- 瀏覽器只取用已允許的本機路徑。模型和站姿從工作目錄的 `/models/` 與 `/motions/` 載入。場景旁的配對檔可用 `/take/demo.vrm` 和 `/take/demo.vrma`。請只使用自己信任的程式與素材。
- 影片以 `幀號 / fps` 逐格取樣，先在系統暫存目錄寫 JPEG 再合成 H.264、YUV 4:2:0 及選配 AAC。長片預留暫存空間。若顏色或細線敏感，另存 PNG 單格檢查。
