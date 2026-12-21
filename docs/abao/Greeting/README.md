# 阿寶 · 長身版 V2.1

[互動展示台](Abao-Multiview.html) · [8 秒招手影片](Abao-Greeting.mp4) · [VRM 1.0](../../../models/abao-tall-v2.1.vrm) · [Blender 母檔](Abao-Multiview.blend)

![阿寶收細頸部、合嘴眨眼與開口笑](Abao-Expressions.png)

下載 HTML 後用 Chrome 離線開啟。選「臉部」再選「微笑」，可單獨切換兩種嘴型與四種眼神，或選「自然」讓阿寶間歇眨眼。左右以角色本人為準。「招手」時可切換側辮物理或拖曳看側面。

- 從三視展臂稿與 Hunyuan3D-2mv 白模製作。重做左肩辮子、耳朵和右髖腰包，雙手沿用小咪 V9 的掌型。V2 收細頸部及重排鎖骨陰影，V2.1 再[微調合嘴微笑](Abao-Smile.png)。同一張 760 × 854 特寫中，唇線中段下移 8 像素，未變更開口笑與臉部輪廓。
- 這版為空手展臂母檔。含鞋至髮頂約 170 公分。衣褲按外露表面分件，後腦與捲袖近看仍有局部貼圖拉伸。[Q 版持圖阿寶](../README.md) 獨立保留。
- [放鬆站姿](../../../motions/poses/standing/abao-tall-relax.vrma)、[張掌](../../../motions/poses/standing/abao-tall-palms.vrma) 和 [招手](../../../motions/gestures/abao-tall-wave.vrma) 存骨架軌。VRM 的表情使用二值材質位移，外部播放器需支援 `textureTransformBinds`。影片在招手中段切換微笑與眨眼，[表情時序](qa/film.json) 由錄影腳本控制。
- [Blender 5.3.1 重匯](qa/readback.json) 確認 52 根人形骨含 30 根指骨、8 個側辮節點與 5 顆碰撞球。[Chrome 離線驗收](qa/player.json) 測試八種組合及自然眨眼。[招手相交檢查](qa/contacts.json) 以 60 Hz 取樣 241 次，八組指定部位未測到穿插。辮根與頭髮的接合處不在測區內。

## 重建

在專案根目錄執行。使用 Node.js 20.9 以上、Python 3.10 以上和 Chrome。影片需 FFmpeg 及 ffprobe。最後一行可選，用 Blender 背景程序重測接觸。輸出在 `output/rebuild-abao-v2.1/`，保留上方收錄的原片。

```powershell
npm ci --prefix skills/vrm-animation-director/scripts --ignore-scripts --no-audit --no-fund
npm install --prefix output/tall-tools --ignore-scripts --no-save --no-package-lock --no-audit --no-fund esbuild@0.28.2 sharp@0.35.5
node scripts/abao/greeting/build.cjs
node scripts/abao/greeting/film.cjs
blender --background --factory-startup --python-exit-code 1 --python scripts/abao/greeting/contacts.py
```

[原始碼](../../../scripts/abao/greeting/) · [長身版製作技能](../../../skills/tall-vrm-from-art/SKILL.md)
