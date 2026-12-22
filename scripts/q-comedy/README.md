# Q 版家庭喜劇雙短片

沿用專案 `0b17566` 的 `comic-q-v1` 角色。以 `js/ComicCharacterRecipe.js` 選角，由 `loadComicModel` 讀取本機 `models/*.vrm`。本片的動作由 `stage.mjs`、`bed.mjs` 和 `rage.mjs` 依時間直接驅動骨架、表情與手指，連續播放時每秒更新 48 次，輸出每秒 24 格。道具只存在於片場，未回寫角色檔。

| 片名 | 演員 | 秒數與鏡頭 |
| --- | --- | --- |
| 誰還沒睡？ | mswei、damin、second、second-one | 3.30 關燈，4.22 牙光亮起，6.75 裝睡，9.10 再關燈，14.23 點額頭轉暖光，17.77 二世說話，22.61 剩一顆門牙 |
| 魏小姐的殺氣 | hayama、xiaohei、zhengwei、damin、mswei | 2.35 電視反打，5.21 魏小姐登場，6.62 戰力下降，11.80 爆表，13.00 掃地，15.40 洗碗，17.90 擦窗，22.45 怒瞪，24.11 轉椅，29.70 急停 |

## 重拍

在專案根目錄用 PowerShell 7 執行。需要本機 Chrome、繁體中文語音、Python 的 NumPy 和 SciPy、FFmpeg 和 FFprobe，以及導演技能的 Node 相依套件。首次建置可執行 `npm ci --prefix skills/vrm-animation-director/scripts`。拍攝時瀏覽器採離線模式，由 Playwright 供應本機素材。

```powershell
pwsh -NoProfile -File scripts/q-comedy/voices.ps1
python -B scripts/q-comedy/dialogue.py
python -B scripts/q-comedy/score.py
foreach ($film in 'bed','rage') {
    node scripts/q-comedy/shoot.mjs --film $film
    if ($LASTEXITCODE) { throw "render failed $film" }
    python -B scripts/q-comedy/finish.py $film
    if ($LASTEXITCODE) { throw "encode failed $film" }
}
python -B scripts/q-comedy/share.py
```

`voices.ps1` 以 Windows zh-TW 語音讀出兩句台詞，`dialogue.py` 處理音高並依音量產生嘴型。此次使用 Microsoft Hanhan。音樂、遊戲聲、家事音效及笑聲由 `score.py` 合成。第二支無口白。

只看構圖可用 `node scripts/q-comedy/shoot.mjs --film rage --width 960 --at 3.85,5.9,9.54,17.2,18.1,29.75`。抽格會重置物理，連續動作以正式渲染為準。預覽寫入 `check`，與編碼所用的 `frames` 分開。

## 驗收

實測 Windows、Node 26.14、Chrome 159、Python 3.12.10、NumPy 1.26.4、SciPy 1.13、FFmpeg N-124026。結果在 `output/q-comedy/`，同名檔重跑時會更新。

* `Who-Is-Still-Awake-Q.mp4` 共 600 格，25 秒。
* `MsWei-Power-Q.mp4` 共 720 格，30 秒。
* `finish.py` 檢查 1920×1080、24 fps、H.264 與 48 kHz 雙聲道 AAC，完整解碼，從成片擷取 `*-story.jpg`，將 SHA-256、大小、時間點和串流資料寫入 `*-check.json`。
* `share.py` 從兩支已驗證的原片建立 `*-720p.mp4`、封面和分鏡，完整解碼四個檔案並核對各片音訊封包。結果寫入 `verified.json`。已收錄版本見[短片目錄](../../docs/comic-cast/QComedy/README.md)。

以抽格和切鏡前後畫面檢查開關、點額頭、門牙亮度、電視反打、家事握持、戰鬥力與轉椅。聲音分段試聽。手部接觸採動畫定位，未做通用碰撞模擬。
