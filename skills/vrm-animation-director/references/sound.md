# 依分鏡配樂與對音

在專案根目錄執行。腳本只用 Python 3 標準庫合成原創旋律、鼓點和音效，輸出 48 kHz、16 位元立體聲 PCM WAV。會建立父目錄，重跑請換新檔名。

```powershell
python skills/vrm-animation-director/scripts/score.py --duration 4 --cue 1.5:jump --cue 2.5:land --output output/demo.wav
python skills/vrm-animation-director/scripts/score.py --duration 4 --style action --bpm 120 --cue 1.5:hit --cue 3:hit --cue 3.1:finish --output output/duel.wav
```

## 把動作換成秒數

- 用成片幀率換算。片長為總幀數除以 fps，音效時間為 `(接觸幀 − 起始幀) / fps`。若 Blender 從第 1 幀開始，24 fps 的第 37 幀即 1.5 秒。剪過慢動作或停格後，用剪輯後的幀號重算。
- 每個 `--cue 秒數:音效` 用全片時間，從零起算，須早於片尾。取樣位置為 `round(秒數 × 48000)`，不會吸附到節拍。預設 120 BPM，可調 30 至 300 BPM。
- 跑酷用預設 `parkour` 的明亮鈴音。`jump` 對腳尖離地，`land` 對鞋底首次接地。多人同跳時選畫面主角，避免重複堆疊。
- 攻防用 `--style action` 的小調撥弦與切分鼓點。`hit` 對格擋或命中第一幀，揮空留白。衝線或壓軸定格用 `finish`，預留約 0.9 秒讓四音琶音收完。所有尾音都在指定片長內淡出。

## 驗收

預設 `--track mix` 輸出混音。沿用相同參數並換檔名，加 `--track music` 只出配樂，加 `--track sfx` 只出音效。用音效分軌逐幀對照，再聽混音，確認起跳、落地與接招可分辨，片尾無爆音。

第一例應有每聲道 192000 個取樣。將 `--cue 2.5:land` 改為 `--cue 4:land` 並指定新檔名，應回傳非零狀態且不產生檔案。

```powershell
@'
import wave
with wave.open('output/demo.wav') as w:
    assert (w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()) == (48000, 2, 2, 192000)
'@ | python -
```
