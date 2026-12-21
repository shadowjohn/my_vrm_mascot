# 魏小姐 · 長身版 V1

[互動展示台](MsWei-Multiview.html) · [9 秒致意短片](MsWei-Greeting.mp4) · [VRM 1.0](../../../models/mswei-tall-v1.vrm) · [Blender 母檔](MsWei-Multiview.blend)

![魏小姐站姿、揮手、微笑、眨眼與正經表情](MsWei.png)

用 Chrome 開啟下載的 HTML 即可離線操作。選「致意」看揮手，選「臉部」搭配表情和眼神，可讓她正經時眨眼或笑著單眨。左右以角色本人為準。

- 三視展臂稿經 Hunyuan3D-2mv 建模，鞋底至髮頂約 166 公分。兩耳、金色耳圈與三角髮夾是獨立物件。雙手沿用小咪 V9 掌型。衣褲沿外露表面分件，沒有完整內層。髮根、衣領和鞋側近看仍有局部接縫。
- 母檔為空手展臂姿勢。[站姿](../../../motions/poses/standing/mswei-tall-relax.vrma)、[攤掌](../../../motions/poses/standing/mswei-tall-palms.vrma)、[揮手](../../../motions/gestures/mswei-tall-wave.vrma) 各含 52 根人形骨，含 30 根指骨。展示台以二態貼圖位移切換表情，外部播放器需支援 `textureTransformBinds`。短片的[表情時序](qa/film.json) 由錄影腳本控制。
- [Blender 5.3.1 重匯](qa/readback.json) 核對 5 條髮鏈、20 個節點和 4 顆碰撞球。[Chrome 離線驗收](qa/player.json) 測過 12 種表情組合和自動眨眼。[動作檢查](qa/contacts.json) 在 241 個樣本中檢查髮尾與衣領、手及袖口與衣褲共 17 組，排除共點、共邊和相切。影片 540 格均可解碼，原驗收 Chrome 實播回報掉 8 格。

## 重建

從專案根目錄執行。需 Node.js 20.9 以上、Chrome、FFmpeg 和 ffprobe。最後一行用 Blender 背景程序重測接觸。輸出在 `output/rebuild-mswei-v1/`。

```powershell
npm ci --prefix skills/vrm-animation-director/scripts --ignore-scripts --no-audit --no-fund
npm install --prefix output/tall-tools --ignore-scripts --no-save --no-package-lock --no-audit --no-fund esbuild@0.28.2 sharp@0.35.5
node scripts/mswei/greeting/build.cjs
node scripts/mswei/greeting/film.cjs
blender --background --factory-startup --python-exit-code 1 --python scripts/mswei/greeting/contacts.py
```

[重建腳本](../../../scripts/mswei/greeting/) · [長身版製作技能](../../../skills/tall-vrm-from-art/SKILL.md)
