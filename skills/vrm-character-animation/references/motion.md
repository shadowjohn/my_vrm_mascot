# 角色載入與逐格表演

## 模型與站姿

[cast.js](../scripts/cast.js) 在瀏覽器載入 VRM 及對應 VRMA。沿用導演腳本的 import map，共用同一份 Three.js、GLTFLoader 與 Pixiv VRM 模組。資產來自專案根目錄的 `/models/<檔名>.vrm` 及 `/motions/poses/standing/<檔名>.vrma`。不要直接以 `file://` 開啟。

| `loadActor` 名稱 | 檔名 | 持物手 |
|---|---|---|
| Hayama | hayama-q-show | 空手 |
| Abao | abao-map-v8 | 雙手 |
| MsWei | mswei-q-show | 左 |
| Damin | damin-q-show | 右 |
| Xiaomin | xiaomin-q-show | 右 |
| Xiaohei | xiaohei-q-show | 空手 |
| Zhengwei | zhengwei-q-show | 右 |
| Second | second-q-show | 右 |
| SecondOne | second-one-q-show | 右 |
| Xiaomi | xiaomi-idea | 左 |

自訂角色同時給兩個本機資產網址。既有名稱可單獨覆寫其中一個。以長身版羽山為例，在場景模組頂層匯入函式，在非同步初始化階段載入演員。

```js
import { loadActor } from '@3wa/actor'

async function addRunner(scene) {
  const runner = await loadActor('Runner', {
    vrm: '/models/hayama-tall-show.vrm',
    vrma: '/motions/poses/standing/hayama-tall-show.vrma'
  })
  scene.add(runner.root)
  return runner
}
```

- 使用公尺尺度、Y 軸向上、靜立時鞋底最低、雙腿對稱的 VRM 1.0。必須有正規化骨骼 `hips`、`spine`、`chest`、`neck`、`head`，以及 `left`、`right` 各自的 `Shoulder`、`UpperArm`、`LowerArm`、`Hand`、`UpperLeg`、`LowerLeg`、`Foot`。上下臂、腿段長度需大於零。肩膀或大腿的軸向不同時，先用定格檢查肘、膝彎曲方向。
- 站姿使用第一個 VRMA 動作中間時刻的姿勢。將長動畫當站姿傳入只會取樣一格。手指骨、眨眼與嘴形依模型已有的通道生效。額髮、側辮、衣襬採 [pose.js](../scripts/pose.js) 的骨名規則與週期函數模擬擺動。避免同一骨鏈再跑一次彈簧解算。
- 新角色預設依空手編排。自訂持物先核對道具確實跟隨手骨，調整 `cast.js` 的 `prop` 名稱規則，再於 `pose.js` 的 `carried` 及 `add` 登記左右手與相對抬手方向。只讓道具顯示無法建立握姿。

## 時間與控制權

`actor.root` 由場景控制，決定位置、朝向和等比縮放。`actor.stage` 由控制器校正鞋底高度。`actor.height` 是站姿外框高度。`joints` 是正規化骨節點，`rest` 是套站姿前的原始姿勢，`props` 是辨識出的道具網格。每次 `update(t, options)` 都先回到已套用的站姿。以絕對時間計算完整參數，避免依賴前一幀。

| 參數 | 單位與作用 |
|---|---|
| `run`, `speed` | 跑姿權重 0–1。移速為角色局部公尺／秒，預設 `1.85 * actor.height`。需自行同步根節點位移。 |
| `air`, `bounce` | 各為 0–1，分別控制騰空姿勢與屈膝下沉。 |
| `dance`, `balance` | 各為 0–1，控制換重心舞步與張臂平衡。 |
| `lift`, `wave`, `noProps` | 抬物和揮手權重 0–1。布林值 `noProps` 預設關閉，開啟時隱藏已辨識的道具並允許空手動作。站姿手指仍以原握姿為基準。 |
| `bow`, `lean`, `nod`, `turn`, `tilt` | 以度數附加前傾、側傾、點頭、轉頭和歪頭。 |
| `blink`, `aa` | 眨眼和張嘴權重 0–1。未給 `aa` 時保留站姿口形。 |

## 編排範例

在導演場景的逐幀函式內選用一種控制方式。下例在第 1 秒離地，第 1.5 秒落地。根節點沿角色正向 Z 等速跑動，`t` 為秒，地面高度為零。角色若另有等比縮放或轉向，需同步縮放及旋轉整條位移路徑。

```js
function ramp(a, b, t) {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)))
  return x * x * (3 - 2 * x)
}

function jump(actor, t) {
  const speed = 1.85 * actor.height
  const u = Math.min(1, Math.max(0, (t - 1) / 0.5))
  const air = ramp(1, 1.1, t) - ramp(1.4, 1.5, t)
  const push = ramp(0.82, 0.94, t) - ramp(0.94, 1, t)
  const land = ramp(1.5, 1.57, t) - ramp(1.57, 1.72, t)
  actor.root.position.set(0, 4 * 0.31 * u * (1 - u), speed * t)
  actor.update(t, { run: 1, speed, air, bounce: 0.45 * (push + land), noProps: true })
}
```

換成小咪持平板舞蹈，固定根節點。以 120 BPM 的半秒重拍為基準，改速度時一起換算姿勢時間。第二拍抬平板，後半段由空手揮手收尾。

```js
function tabletDance(actor, t, bpm = 120) {
  const s = t * bpm / 120
  const beat = s * 2
  const dance = ramp(0, 1, beat) - ramp(6, 8, beat)
  const lift = ramp(1, 2, beat) - ramp(5, 7, beat)
  const wave = ramp(4, 5, beat) - ramp(7, 8, beat)
  actor.root.position.set(0, 0, 0)
  actor.update(s, { dance, lift: 0.75 * lift, wave, nod: 5 * dance * Math.sin(beat * Math.PI * 2) })
}
```

## 定位異常

- **腳底打滑**　以每秒 120 次取樣半秒循環。每隻腳的支撐期約 0.1375 秒。看支撐踝關節在世界座標的前後位移，並用 `footSamples` 頂點量測最低點。先對齊局部速度、根節點和播放時間，再調 [stride](../scripts/pose.js) 的步幅、腳掌角與觸地段。過快時步幅有上限，改以較高步頻補足。
- **落地穿模**　確認地面與根節點等高，落地時 `air` 已降為零。控制器只用站姿鞋底附近的取樣點校正高度，不處理斜坡、台階或障礙物碰撞。
- **握物漂移**　將道具頂點換算到手腕局部座標，比較站姿和動態時的偏差。偏差很小仍可能發生手指穿插，需從斜側與掌心近拍確認。換手需在兩掌同時貼合時更新綁定並維持物件世界姿勢。
- **回放不一致**　比較同一秒正播和跳播的骨骼矩陣。清除逐幀累加的位移或隨機相位，確認每幀只有一套控制器最後寫入同一骨鏈。
