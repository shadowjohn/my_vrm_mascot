# 小咪的貓步 · 長身版 V9

[16 秒配樂舞蹈](Xiaomi-Pawstep.mp4) · [離線 3D 舞台](Xiaomi-Pawstep.html) · [髮絲物理對照](Hair-Swing.png)

![小咪踏步、轉身和小跳的六個鏡頭](Xiaomi-V9-Views.jpg)

下載 HTML 後可直接用 Chrome 離線開啟。6–8 秒的背面跟拍可以看馬尾和帽兜的間距。試著暫停在 8.4 秒，切到背面視角，開關髮絲物理，比較轉身時甩出的髮尾。11.1 秒可看小跳，最後揮手收勢。

## 角色與動作

- [VRM 1.0](../../../models/xiaomi-tall-v9.vrm) 和 [Blender 原檔](Xiaomi-Multiview.blend) 保存角色、骨架、貼圖與彈簧設定。這是獨立演出版，工房選角及 [Q 版小咪](../README.md) 沿用既有模型。
- [舞蹈 VRMA](../../../motions/dances/xiaomi-pawstep.vrma) 保存 52 根人形骨的旋轉與骨盆位移，包含 30 根手指骨。另有 [放鬆站姿](../../../motions/poses/standing/xiaomi-tall-relax.vrma) 和 [攤掌姿勢](../../../motions/poses/standing/xiaomi-tall-palms.vrma)。配樂另存為 [120 BPM 立體聲 WAV](Dance.wav)。
- 馬尾一組、左右耳邊各兩組，合計 23 個髮骨節點、18 段彈簧與 17 顆碰撞球。離線舞台按 60 Hz 計算並快取旋轉。其他播放器需支援 VRM 彈簧骨，擺幅會受播放端步長影響。

## 驗收與重跑

Blender 5.3.1 重匯 VRM 確認 52 根人形骨映射，另開啟原檔確認四張貼圖均已內嵌。Chrome 離線測過拖曳、半速、四種鏡位、髮絲物理開關及重播。成片為 1080 × 1350、60 fps、H.264 與 AAC，共 960 格。

舞蹈以 60 Hz 檢查 961 個時間點，含結尾。馬尾末端相對頭部靜止位置的最大位移為 33.15 公分。取樣時，馬尾對外套、耳側髮束對耳朵、鏡框、耳環與外套均未檢出相交。這項檢查只涵蓋本舞的取樣時刻。

從專案根目錄執行，需 Python、Node.js、Chrome 及 FFmpeg。安裝一次[動畫導演工具](../../../skills/vrm-animation-director/SKILL.md)的相依套件後，可用下列命令驗證動作、重算單格或輸出影片。輸出路徑請使用尚未存在的檔名。

```powershell
npm ci --prefix skills/vrm-animation-director/scripts --ignore-scripts --no-audit --no-fund
python -B skills/chibi-vrm-from-art/scripts/check_pair.py models/xiaomi-tall-v9.vrm motions/dances/xiaomi-pawstep.vrma --require-fingers --min-springs 5
node skills/vrm-animation-director/scripts/render.mjs --scene scripts/xiaomi/pawstep/dance.mjs --at 8.4 --width 640 --height 800 --out output/xiaomi-v9-preview.png
node skills/vrm-animation-director/scripts/render.mjs --scene scripts/xiaomi/pawstep/dance.mjs --duration 16 --fps 60 --width 1080 --height 1350 --audio docs/xiaomi/Pawstep/Dance.wav --out output/xiaomi-v9-pawstep.mp4
```

重算時從放鬆站姿套用[編舞](../../../scripts/xiaomi/pawstep/dance-motion.mjs)，再用[髮絲解算](../../../scripts/xiaomi/pawstep/step.mjs)和[舞台運鏡](../../../scripts/xiaomi/pawstep/dance.mjs)繪製畫面。獨立 VRMA 供外部播放器使用。[配樂產生器](../../../scripts/xiaomi/pawstep/pawstep.py) 需要 NumPy 和 SciPy，會在腳本旁輸出 Dance.wav。
