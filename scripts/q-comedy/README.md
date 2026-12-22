# 大閔家的日常

## EP05、EP08、EP03 三集連播

以下三集沿用 Q 版演員與客廳。每集有獨立的 1080p 影片，另有一支 720p 合集，依下表順序播放。章節從 0、40、70 秒開始。

| 集數與片名 | 單集檔名 | 主要鏡頭（單集秒數） |
| --- | --- | --- |
| EP05 最後一顆貢丸 | `EP05-Last-Meatball-Q.mp4` | 3.81 轉灰階，11.35 阿寶展圖，13.35 起交鋒八次，19.75 貢丸飛起，24.05 魏小姐接住，28.28 落碗，32.92 吞下，34.72 噴火 |
| EP08 阿寶的 AI 修圖 | `EP08-Family-Retouch-Q.mp4` | 4.50 快門，12.40、14.50、16.80 三次清除，22.95 阻止復原，27.50 大閔哭喊 |
| EP03 爸爸，簽個名 | `EP03-Autograph-Q.mp4` | 1.43 應援，8.54 墨鏡落下，10.79 簽名，17.10、18.80、20.50 揭曉考卷，26.60 墨鏡裂開 |

在下方列出的 Windows 環境中，從專案根目錄執行以下命令。這些命令只重建本機影片。

```powershell
pwsh -NoProfile -File scripts/q-comedy/voices.ps1 -Series
python -B scripts/q-comedy/series_lines.py
python -B scripts/q-comedy/series_score.py
foreach ($film in 'hotpot','retouch','sign') {
    node scripts/q-comedy/shoot.mjs --film $film
    if ($LASTEXITCODE) { throw "render failed $film" }
    python -B scripts/q-comedy/finish.py $film
    if ($LASTEXITCODE) { throw "encode failed $film" }
}
python -B scripts/q-comedy/series_reel.py
python -B scripts/q-comedy/series_share.py
```

在 `output/q-comedy/` 查看單集、`*-story.jpg` 及 `*-check.json`。合集為 `3WA-Family-05-08-03-720p.mp4`。重建合集會先比對單集雜湊，輸出後核對 2,400 格、雙聲道、時長、章節位置並完整解碼。

`series_share.py` 以兩次編碼將原版壓到 20 MB 以內，輸出 `3WA-Family-05-08-03-720p-share.mp4` 與 `series-share-check.json`。它會驗證原片雜湊，完整解碼分享版，再比對音訊封包、章節和影片規格。已收錄的影片見[系列目錄](../../docs/comic-cast/QComedy/README.md)。

- `hotpot.mjs` 和 `supper.mjs` 控制火鍋、地圖、角色與轉椅。筷尖依交鋒時點靠攏，貢丸沿拋物線落到手上。採編排動畫，沒有物理碰撞求解。
- `retouch.mjs` 以同一台相機拍四張全家福。消除效果由 3D 場景切換物件製作，無須連接修圖服務。
- `sign.mjs` 以大閔的 3D 頭像製作應援牌。簽名是逐段顯示的字樣，沒有模擬每一筆筆跡。
- `series_score.py` 合成三集配樂及音效。`series_lines.py` 為 EP08 和 EP03 處理台灣華語合成台詞、兩個孩子的音高差和嘴型。EP05 使用動作與音效敘事。

## EP01、EP02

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
