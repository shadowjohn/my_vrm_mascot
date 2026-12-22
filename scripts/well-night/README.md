# 午夜轉椅

一台深夜還亮著的電視，先把阿寶送進客廳，又連人帶椅收走大閔。32 秒 Q 版原創喜劇。成片為 1920 × 1080、24 fps、H.264 和 48 kHz AAC 立體聲。

## 拍攝表

| 片段 | 畫面與聲音 |
| --- | --- |
| 0–4 秒 | 從窗外夜色推向電視。反打大閔、魏小姐互看，撥弦聲停在訊號切換。 |
| 4–8 秒 | 推入月夜井景，井口發光。阿寶先探頭再縮回去，雙手攀住井沿，抬膝翻上石圈。 |
| 8–10.5 秒 | 切兩張受驚的臉，舉手、瞪眼和椅上後縮依次發生。 |
| 10.5–15.55 秒 | 玻璃起波紋。正面看雙手越過螢幕，再切側面看抬腿和跳落地。 |
| 15.55–20.04 秒 | 兩人踢腳發抖。鏡頭推近大閔，再反打阿寶，手上亮起星光。 |
| 20.04–22.5 秒 | 轉椅升空，繞人物和椅子共用的支點翻轉，沿弧線縮進畫面。 |
| 22.5–32 秒 | 大閔倒掛，每 0.8 秒連椅子轉一圈。鏡頭拉出電視，兩人從 25.2 秒起交錯大笑，最後再把三人框在一起。 |

## 重拍

使用主線 `de3745e` 的 `models/damin.vrm`、`models/mswei.vrm` 和 `models/abao.vrm`。阿寶的月白服裝與兩人的笑眼只在本片使用。依照相機、姿勢與角色手指函式直接驅動 VRM。井景與客廳各自渲染，電視顯示另一台攝影機的即時畫面。配樂、音效、呼喊及笑聲由本機合成。

從專案根目錄執行，需要 Node.js、Chrome、Python、NumPy、SciPy、FFmpeg 及 FFprobe。首次安裝依賴可執行 `npm ci --prefix skills/vrm-animation-director/scripts --ignore-scripts --no-audit --no-fund`。

```powershell
python -B scripts/well-night/score.py
node scripts/well-night/shoot.mjs --width 960 --at 2.6,6.95,11.75,13.5,16,19.6,21.1,23.1,27,31.96
node scripts/well-night/shoot.mjs
python -B scripts/well-night/finish.py
ffmpeg -nostdin -v error -xerror -y -i output/well-night/Midnight-Swivel-Q.mp4 -vf "scale=1280:720:flags=lanczos" -c:v libx264 -preset fast -crf 20 -pix_fmt yuv420p -c:a copy -movflags +faststart output/well-night/Midnight-Swivel-Q-720p.mp4
```

`--at` 供快速抽查構圖，跳格時重設髮束慣性。正式版依序算完 768 格，每格更新兩次物理。中斷後可用 `--start` 和 `--end` 指定補拍格次，重拍含髮束的連續動作時應從上一個切鏡以前開始。

輸出在 `output/well-night/`。播放 `Midnight-Swivel-Q.mp4`，或用 `story.jpg` 看主要動作。收尾程式檢查總格數、音畫時長並完整解碼，另存 `cuts.jpg` 做切鏡檢查，`check.json` 記錄來源模型和成片的 SHA-256。
