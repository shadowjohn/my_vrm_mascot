# 小咪（Xiaomi）Avatar Prompt

九人眾「最佳第十人」小咪：可愛妹子，159 cm，全團最嬌小的成人。
定位：出點子的人、3wa 夥伴、智力+1。原設定圖 `xiaomi-design-sheet.webp` 未隨角色分支入庫。現有模型依下列文字與色票製作，另加寬外套，貓耳以順頭型的弧形髮箍固定。

[實際模型對照圖](vrm-preview.png) · [Q 版 VRM](../../models/xiaomi.vrm) · [六頭身 VRM](../../models/xiaomi-tall.vrm)

本檔提供 2D 與 3D 兩套可直接複製使用的產圖 prompt，中英各一份，以及 VRM 製作備註，給專業建模者接手正式版使用。

> 註：小咪自製的試作 VRM（Blender 幾何拼裝）品質未達正式版標準，**不入庫**，僅作比例與錨點參考。正式版請依本檔規格重新建模。

---

## 1. 角色規格（身份錨點，每次產圖／建模都要保留）

| 項目 | 規格 |
|---|---|
| 身高 | **159 cm**（比魏小姐 166 矮 7 cm，只比二世 145／二世之一 142 高；站位比例照此） |
| 比例 | 長身版約 6 頭身；Q 版大頭小身（與九人眾 Q 版同風格） |
| 髮型 | 棕色高馬尾，髮量蓬鬆，側邊垂髮 |
| 招牌配件 1 | 黑色貓耳造型髮夾（白內耳、銀色貓掌吊飾鏈） |
| 招牌配件 2 | 眉框眼鏡：上緣黑框、下緣透明，智力+1，鏡片偶爾閃光 |
| 臉 | 大棕眼、腮紅、開口笑，活潑俏皮 |
| 服裝 | 白色連帽外套（袖子有黑色「3wa」臂章）、黑色內搭、黑色短褲、腰帶 |
| 鞋 | 厚底球鞋，白身黑鞋頭、橘色鞋底點綴 |
| 招牌配件 3 | 腰間奶油色小熊玩偶吊飾（致敬「披風下是熊熊」梗，不可拿掉） |
| 道具 | 平板電腦（靈感滿滿；建模時可作可拆配件） |
| 個性 | 反應快、愛想點子、元氣，負責在大家無聊時把劇情接下去 |

不可變動：棕色高馬尾＋貓耳髮夾、眉框眼鏡、白外套 3wa 臂章、小熊吊飾、159 嬌小比例。少了任何一項就不是小咪。

---

## 2. 2D Avatar Prompt

### 2.1 主視覺（中文）

```
可愛妹子角色「小咪」，159cm嬌小身材，棕色高馬尾、黑色貓耳造型髮夾，
上緣黑框下緣透明的眉框眼鏡微微閃光，大棕眼、腮紅、開口笑，
白色連帽外套、袖子上有黑色3wa臂章，黑色內搭與黑色短褲，
腰間掛奶油色小熊玩偶吊飾，手拿平板電腦，厚底球鞋橘色鞋底，
手繪厚塗插畫風格，街頭時尚，華麗熱鬧，乾淨淺色背景，
全身站姿，置中構圖，角色設計圖，高品質
```

### 2.2 Main visual (English)

```
Cute girl character named Xiaomi, petite 159cm build, brown high ponytail
with a black cat-ear hair clip, browline glasses with black upper frame
and transparent lower frame catching a glint of light, big brown eyes,
blush, open-mouth smile, white hoodie jacket with a black "3wa" sleeve patch,
black top and black shorts, cream-colored teddy bear plush charm at her waist,
holding a tablet, chunky sneakers with orange soles,
hand-painted thick-paint illustration style, street fashion, lively and gorgeous,
clean light background, full body standing pose, centered composition,
character design sheet, high quality
```

### 2.3 Q 版（中文）

```
Q版可愛妹子「小咪」，大頭小身體，棕色高馬尾、貓耳髮夾，
眉框眼鏡智力+1閃光，大棕眼腮紅開口笑，
白色連帽外套加3wa臂章，黑短褲，腰間奶油小熊吊飾，
抱著平板電腦，厚底球鞋，手繪厚塗，華麗熱鬧，乾淨淺色背景
```

### 2.4 常用變化（在主 prompt 後加一句）

- 大頭貼：`只畫頭部特寫，圓形構圖，眼鏡閃光，眨眼比Ya`
- 貼圖組：`同一角色六種表情貼圖：開心、驚訝、思考出點子、加油、打瞌睡、比讚，白邊貼紙風格`
- 工作中：`坐在工作室桌前用平板畫漫畫分鏡，專注又興奮`
- 量身高梗：`站在身高尺旁邊叉腰不服氣，標示159cm，對白「嬌小，但智力+1！」`
- 入團慶祝：`舉著螺絲勳章開心比Ya，彩帶飛舞`

### 2.5 Negative prompt（2D）

```
寫實照片、恐怖、陰暗、灰暗色調、多餘肢體、髮型變色、
沒有眼鏡、眼鏡變墨鏡、沒有貓耳髮夾、沒有小熊吊飾、
服裝變色、水印、文字錯誤
```

---

## 3. 3D Avatar Prompt

### 3.1 3D 渲染主視覺（中文）

```
Q版可愛妹子「小咪」的3D渲染，大頭小身體，棕色高馬尾、黑色貓耳髮夾，
眉框眼鏡（黑上框、透明下框），大棕眼、腮紅、開口笑，
白色連帽外套、左袖黑色3wa臂章，黑色內搭與黑短褲，
腰間奶油色小熊玩偶吊飾，厚底球鞋橘色鞋底，
動畫風格3D渲染，柔和棚拍光影，淺色純淨背景，
全身站姿，置中構圖，高品質
```

### 3.2 3D render (English)

```
3D render of a chibi cute girl named Xiaomi, big head and small body,
brown high ponytail with black cat-ear hair clip,
browline glasses with black upper frame and transparent lower frame,
big brown eyes, blush, open-mouth smile,
white hoodie jacket with black "3wa" patch on the left sleeve,
black top and black shorts, cream teddy bear plush charm at her waist,
chunky sneakers with orange soles, anime-style 3D render,
soft studio lighting, clean light background, full body standing pose,
centered composition, high quality
```

### 3.3 建模用三視圖（給建模師／VRM 製作）

```
Q版可愛妹子角色設定三視圖，正面、側面、背面並排，T-pose站姿，比例一致，
棕色高馬尾、貓耳髮夾、眉框眼鏡，白色連帽外套加3wa臂章，
黑短褲，腰間小熊吊飾，厚底球鞋，
3D模型參考圖，扁平均勻光照，純白背景，無陰影，無透視變形
```

英文版：

```
Character turnaround sheet of a chibi cute girl, front view, side view and
back view side by side, T-pose, consistent proportions, brown high ponytail,
cat-ear hair clip, browline glasses, white hoodie jacket with "3wa" sleeve patch,
black shorts, teddy bear charm at the waist, chunky sneakers,
3D model reference sheet, flat even lighting, pure white background,
no shadows, no perspective distortion
```

### 3.4 Negative prompt（3D）

```
寫實真人、恐怖谷、陰暗打光、變形肢體、多餘手指、
沒有眼鏡、髮型變色、服裝破損、水印、文字、雜亂背景
```

### 3.5 VRM／即時 3D 製作備註（給專業建模者）

- 版本：Q 版與長身版各一，與九人眾同規格（VRM 1.0、MToon 材質、描邊）。
- 比例：長身版以 159 cm 為準排站位（魏小姐 166、阿寶 170）；Q 版頭身比與九人眾 Q 版一致。
- 骨架：標準 humanoid；高馬尾與小熊吊飾建議加 spring bone 搖晃。
- 眼鏡：眉框造型要做實體框（黑上框＋透明下框），鏡片可半透明，眼睛在鏡片下層；表情 blendshape 至少含笑眼、張嘴、驚訝、眨眼。
- 臂章：「3wa」文字請做進貼圖，不要只有色塊。
- 平板：可拆配件，預設不拿（T-pose 乾淨），需要時再掛手上。
- 體積：參考九人眾 Q 版約 2–3.5 MB；菲特 12.1 MB 是反面教材，請控制貼圖解析度。

---

## 4. 色票（依設計圖取樣，估計值）

| 用途 | 色碼 |
|---|---|
| 髮色棕 | `#A9713F` |
| 外套白 | `#F5F2EC` |
| 內搭／短褲黑 | `#1F2937` |
| 臂章黑底 | `#111827` |
| 小熊奶油 | `#F3E5CF` |
| 鞋底橘 | `#F97316` |
| 眼睛棕 | `#7C4A21` |
| 腮紅粉 | `#F9A8B8` |

---

## 5. 使用方式

1. 產圖時附上 `xiaomi-design-sheet.webp` 當參考圖，身份錨點最穩。
2. 先用 2.1／3.1 定版，再用變化句產系列圖。
3. 若眼鏡被畫成全黑框或墨鏡，加重「上緣黑框、下緣透明的眉框眼鏡」。
4. 建模走 3.3 三視圖 → VRM 流程，規格看 3.5；正式版完成後放 `models/xiaomi.vrm`（Q 版）與 `models/xiaomi-tall.vrm`（長身版），並接進 comic studio。
