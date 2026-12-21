# 魏小姐 1v9 再戰 · 天台組曲

使用 120 BPM，長 60 秒，48 kHz 雙聲道 PCM 16-bit，左右聲道各 2,880,000 個取樣。所有樂器及擬音都由本目錄的程式生成。

- `mix.wav` 是交付混音，可以直接與影片封裝。
- `music.wav` 是撥弦、笛聲、銅管和電鋼琴、鼓、貝斯與過場的合奏。五條配樂分軌為 `drums.wav`、`bass.wav`、`harmony.wav`、`lead.wav` 和 `swells.wav`。
- `foley.wav` 是打擊、腳步、衣袖、鈴、快門和珍奶音效。`wind.wav` 為屋頂風聲。
- 分軌共用限幅包絡。重混可將配樂、擬音與風聲三軌相加。如改用五條樂器分軌，請關閉合奏軌。每條軌道的還原倍率、電平和檔案雜湊在 `mix.json`。

## 節奏

0–4 秒以鑼和笛聲開場。4–40 秒的八位對手各有九拍，八拍攻防加一拍鼓花換人。20.55 秒兄弟碰拳前留白，40 秒改為低音銅管和大鼓迎接大閔。45.5 與 47.8 秒兩次停頓，49.5 秒開始反擊，55 秒重落點，56 秒轉大調。58.3 秒氣泡聲和片尾快門分別對應飲料與合照。

## 重跑

從專案根目錄執行，使用 Python 3、NumPy、SciPy。預設重建 output/rebuild-wei-rematch/audio/ 的混音、分軌及核對資料。換版可加 `--dest` 指定其他資料夾。

```powershell
python -B scripts/mswei/rematch/audio/rematch.py
ffmpeg -nostats -hide_banner -i output/rebuild-wei-rematch/audio/mix.wav -af ebur128=peak=true -f null -
```

事件時間以成片秒數為準，直接換算為 `round(t * 48000)`。位置由 `pan` 控制，負數偏左。事件名稱和取樣位置都記錄在 `mix.json`。改動腳本或剪接點後，請重新產生全部分軌，讓接觸拍前後的音量避讓同步。
