# 小咪的貓步 · 長身版 V10

[互動舞台](Xiaomi-Pawstep.html) · [16 秒配樂影片](Xiaomi-Pawstep.mp4) · [VRM 1.0](../../../../models/xiaomi-tall-v10.vrm) · [Blender 母檔](Xiaomi-Multiview.blend)

![小咪開口笑、眨左眼、驚呼和閉眼微笑](Xiaomi-Expressions.png)

下載 HTML 後用 Chrome 離線開啟，選「特寫」再按播放。開口笑、合嘴微笑與驚呼可搭配張眼、眨左眼、眨右眼及閉眼，共 12 種固定組合。自動眨眼跟著配樂時間移動，拖曳或暫停可檢查特定一格。左右以角色本人為準。

- 保留 [V9](../README.md) 的 16 個蒙皮網格、五條髮鏈、23 個髮骨節點與 17 顆碰撞球。眼部與瀏海使用獨立材質，避免眨眼重複位移。表情使用 VRM 1.0 二值貼圖變換，需播放器支援 `textureTransformBinds`。肩領與馬尾交界仍保留原版的投影稜角。
- 沿用[配樂](../Dance.wav)、[編舞](../../../../scripts/xiaomi/pawstep/)、[站姿](../../../../motions/poses/standing/xiaomi-tall-relax.vrma) 和[張掌](../../../../motions/poses/standing/xiaomi-tall-palms.vrma)。既有[舞蹈 VRMA](../../../../motions/dances/xiaomi-pawstep.vrma) 只含骨架動作。影片從舞台錄製，在 4 至 6 秒及 14 秒後切到特寫，跳起時切換驚呼。[影片時序](qa/film.json) 使用 60 fps，從第零格起算。
- [Blender 5.3.1 重匯](qa/readback.json) 核對骨架、蒙皮、五組表情及七張內嵌貼圖。[Chrome 離線驗收](qa/player.json) 涵蓋 12 種組合、眨眼回復、跳舞中切換、髮絲物理與十種視窗尺寸。觸控使用瀏覽器模擬，未測實體手機。

## 重建

在專案根目錄執行。使用 Node.js 20.9 以上和 Chrome。重錄影片需要 FFmpeg 及 ffprobe。輸出在 `output/rebuild-xiaomi-v10/`，保留上方收錄的原片。兩個角色共用同一組 npm 相依套件。

```powershell
npm ci --prefix skills/vrm-animation-director/scripts --ignore-scripts --no-audit --no-fund
npm install --prefix output/tall-tools --ignore-scripts --no-save --no-package-lock --no-audit --no-fund esbuild@0.28.2 sharp@0.35.5
node scripts/xiaomi/expressions/pack.cjs
node scripts/xiaomi/expressions/check.cjs
node scripts/xiaomi/expressions/film.cjs
```

[舞台與驗收原始碼](../../../../scripts/xiaomi/expressions/) · [長身版製作技能](../../../../skills/tall-vrm-from-art/SKILL.md)
