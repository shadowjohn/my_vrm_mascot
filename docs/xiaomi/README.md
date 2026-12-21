# 小咪與靈感平板 · Pocket Spark

長身版另見[小咪的貓步 · V10 表情版](Pawstep/V10/README.md)與 [V9 原版](Pawstep/README.md)。下方保留 Q 版小咪與平板的演出。

[看 16 秒配樂舞蹈](Xiaomi-Dance.mp4) · [離線互動舞台](Xiaomi-Dance.html) · [持平板站姿與原稿對照](Xiaomi-Idea.html)

小咪左手拿著平板，踏步、抬膝、轉一圈，最後跳起來比 YA。原創配樂《Pocket Spark》為 120 BPM，32 拍循環。兩個 HTML 都能單檔下載，用 Chrome 離線開啟。互動舞台預設靜音，按「音樂」開聲。拖曳可轉動視角，也能暫停並拉動時間軸。

![小咪從踏步到跳躍的八格舞蹈預覽](Xiaomi-Dance-Scenes.jpg)

## 模型與動作

| 用途 | VRM 1.0 | VRMA 1.0 | Blender 5.3.1 |
|---|---|---|---|
| 空手展臂，製作新動作 | [空手母檔](../../models/xiaomi-base.vrm) | — | [空手場景](Xiaomi-Base.blend) |
| 左手持平板，右手比 YA | [持平板版](../../models/xiaomi-idea.vrm) | [固定站姿](../../motions/poses/standing/xiaomi-idea.vrma) 或 [4 秒招呼](../../motions/gestures/xiaomi-hello.vrma) | [站姿場景](Xiaomi-Idea.blend) |
| 持平板跳舞 | [舞蹈版](../../models/xiaomi-dance.vrm) | [16 秒舞步](../../motions/dances/xiaomi-dance.vrma) | [含配樂的舞蹈場景](Xiaomi-Dance.blend) |

單開 VRM 會呈現展臂姿勢。請在支援 VRMA 的播放器套用同列動作。平板跟著左手骨移動，換動作時須保留握法。舞蹈版縮小馬尾、鬢髮與衣襬的擺幅。四格工房仍用原有的空手 Q 版與長身版，這組獨立展示模型尚未校準同台身高。

- 一般 3D 檢視器可開 [固定站姿 GLB](Xiaomi-Idea.glb) 或 [動畫 GLB](Xiaomi-Dance.glb)。動畫已烘焙手指、表情與彈簧，沒有音軌。
- Blender 場景已內嵌貼圖。舞蹈場景另含配樂，身體和表情可在 NLA 編輯。每秒 30 格，播放範圍為第 1 至 480 格，第 481 格接回開頭。彈簧已烘焙，避免再次模擬。
- [6 秒環繞](Xiaomi-Idea.mp4) · [4 秒招呼](Xiaomi-Hello.mp4) · [站姿大圖](Xiaomi-Idea.png) · [舞蹈大圖](Xiaomi-Dance.png)

## 從展臂稿到持物

依 [角色設定](avatar_prompt.md) 與 [Q 版比例圖](q-proportions.png) 右側造型重畫 [灰階展臂稿](Xiaomi-Tone.png) 和 [配色稿](Xiaomi-Color.png)。在 3wa 用 Hunyuan3D 2.1 Shape 單圖生成白模，30 步、解析度 256。在 Blender 修整臉頰、髮尾、袖口與手指，另建貓耳髮箍、眼鏡、小熊和平板。製作步驟見 [Q 版 VRM 製作技能](../../skills/chibi-vrm-from-art/SKILL.md)。

[色稿和成品](Xiaomi-comparison.png) · [正面及左右 45°](Xiaomi-angles.png) · [眨眼與嘴型](Xiaomi-Expressions.png)

## 重跑檢查

在專案根目錄執行下列命令，核對 51 根人形骨、其中的 30 根指骨、眨眼與嘴型、7 組彈簧和動作軌。實際握法和舞步可在離線頁面轉到側面檢視。

```powershell
python -B skills/chibi-vrm-from-art/scripts/check_pair.py models/xiaomi-base.vrm --require-fingers --expression blink --expression aa --min-springs 7
python -B skills/chibi-vrm-from-art/scripts/check_pair.py models/xiaomi-idea.vrm motions/poses/standing/xiaomi-idea.vrma --require-fingers --expression blink --expression aa --min-springs 7
python -B skills/chibi-vrm-from-art/scripts/check_pair.py models/xiaomi-idea.vrm motions/gestures/xiaomi-hello.vrma --require-fingers --expression blink --expression aa --min-springs 7
python -B skills/chibi-vrm-from-art/scripts/check_pair.py models/xiaomi-dance.vrm motions/dances/xiaomi-dance.vrma --require-fingers --expression blink --expression aa --min-springs 7
```

製作時按每秒 30 格取樣，含循環接點共 481 個姿勢。人形骨蒙皮檢查未發現手穿平板、平板碰臉或鞋底穿地。彈簧另以實播比對。離線頁面已測桌面 Chrome 及手機尺寸模擬，尚未用手機實機驗證。
