# 四格 Q 版頭髮驗收

從專案根目錄執行。來源在 `q_hair.py`、`abao.py` 和 `mswei.py`。工房和試鏡讀取 `models/abao.vrm`、`models/mswei.vrm` 裡的彈簧設定。各角色共用一組頭部和胸部碰撞球，重力設為零。

- 阿寶的側辮有三個節點，從 `HairBraid` 經 `HairTassel` 到 `HairTasselTip`。兩段 stiffness 為 1.05、1.4，dragForce 為 0.22、0.26，hitRadius 均為 0.012 m。辮身以胸骨為基準，靠近頭皮的三股髮束逐步轉移權重，轉頭時髮圈會留在肩前。
- 魏小姐的髮根固定在頭骨上，沿髮束把權重分給瀏海、側分髮流、右鮑伯、左鮑伯及後腦髮尾。對應的 stiffness 為 2.2、2.5、1.4、1.5、1.9。髮殼的內襯減少擺幅，保留原來的輪廓。

## 重建與量測

需有專案 Python 套件、Node.js 和動畫導演工具的相依套件。首次使用可執行 `npm ci --prefix skills/vrm-animation-director/scripts --ignore-scripts --no-audit --no-fund`。以下兩條 build 會更新正式模型，試調時可各加 `--output output/q-springs/candidate/角色名.vrm` 搭配量測的 `--dir output/q-springs/candidate`。

```powershell
python -B scripts/hayama/build.py --actor abao --style q
python -B scripts/hayama/build.py --actor mswei --style q
python -B -m unittest scratch.test_comic_cast scratch.test_comic_tall
node scratch/test_hayama_hair.mjs
node scripts/hayama/test_q_spring_motion.mjs
```

量測和影片共用 `q_spring_action.mjs`。依序做左右 60° 轉頭、跳躍落地和快速甩頭，各 3.6 秒。查看 `output/q-springs/motion/report.json` 時，分開看三種結果。

- `smooth` 每秒解算 60 次。以同一父骨骼下完全固定的髮尾為基準，`peakMm` 是偏移峰值，`travelLagMs` 是軌跡時間差的估計值。動作結束後，持續保持在該段峰值 10% 以內所需的時間記在 `settle10pctMs`。落地緩衝結束時已收穩的髮束會記為零。
- `twos` 每四個模擬點取一張，在 30 fps 影片連續顯示兩格，以抽樣後的峰值重新計算。兩種播放方式都檢查 200 ms 內收穩。另查停止後抖動、碰撞球間距，以及採樣範圍內新增的臉部、眼睛和外套交疊。魏小姐髮殼內襯在初始姿勢有 14 個內嵌頂點，單獨記於 `embeddedAtBind`。
- `stress` 把輸入姿勢也改成每秒只更新 15 次，供診斷跳格用。影片持續以 60 Hz 解算，再抽格輸出。

## 預覽及 Blender 重開

使用 Chrome、FFmpeg 和已安裝 VRM Add-on 的 Blender 5.3.1。以下範例假設 `blender` 可從命令列呼叫。

```powershell
node scripts/hayama/preview_q_springs.mjs
node scripts/hayama/preview_q_springs.mjs --rear
ffmpeg -v error -y -i output/q-springs/front/Q-Springs.mp4 -vf "select='not(mod(n,2))',setpts=N/(15*TB),fps=30" -c:v libx264 -crf 15 -preset fast -movflags +faststart output/q-springs/Q-Springs-Twos.mp4
blender --background --factory-startup --disable-autoexec --offline-mode --threads 4 --python-exit-code 1 --python scripts/hayama/verify_q_springs.py -- abao mswei
```

預覽輸出至 `output/q-springs/` 的 `front` 和 `rear`。Blender 在獨立程序中匯入正式 VRM，檢查骨架、權重和碰撞體，再存檔重開。可編輯副本和 JSON 報告位於 `blender/`。重建 VRM 仍以 Python 產生器為準。
