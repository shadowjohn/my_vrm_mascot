# 菲特 FIT｜準線吉祥物正式設定與生成提示詞

以 UI 團隊提供的[四視圖](official/fit-four-views.png)固定造型，再以本頁八張情境稿指定動作、表情與道具。**預設是白色連身服、藍色 FIT 領巾與透明綠色眼罩。**「菲特」是角色名，圖上印字用 **FIT**。專案沿用 `feite` 作為檔名和角色識別碼。

![菲特 FIT 正式四視圖，由左至右為正面、側面、背面、正面 45 度](official/fit-four-views.png)

> 工房提供[正式白色連身服 VRM](../../models/feite-white.vrm) 與[原深藍制服 VRM](../../models/feite.vrm)。重現跑酷短片的造型時請用[深藍制服設定稿](avatar_prompt-navy.md)。以下正式設計不混入深藍外套或西裝翻領。

## 快速使用

1. 附上四視圖和最接近目標動作的一張情境稿。製作新動作時可用「站著微笑」定臉。
2. 使用下方的中文或英文主提示，追加一個情境段落。主提示固定造型，情境段落決定表情、手勢、構圖及該張特有的配件。
3. 做建模設定時，改用四視圖或 3D 段落。先檢查頭身輪廓，再放大檢查眼罩、領巾文字、袖口、腳環及尾尖。

## 1. 2D 角色主提示

### 中文

```text
以附上的「菲特 FIT」正式四視圖為造型基準，畫準線吉祥物菲特。單隻全身入鏡的原創 Q 版橘色小狐狸，頭大身短，耳尖到下巴約占全高六成。頭頂一撮向上翹的橘毛，兩頰各有兩三撮外張的短尖毛。高立的三角狐耳略向外張，耳尖和上段外緣厚黑，耳根留一小段橘色，內耳白，耳背橘。短口鼻，兩塊白頰在小黑橢圓鼻下連成一整片圓下巴，鼻上留一點白光。
雙眼前覆蓋一整片無框、透明草綠色弧面眼罩，左右連到青色科技耳機。透過鏡片看得清兩道深青短圓眉和眼神，鏡片疊在白頰的區域呈淡青色。耳機外殼淺灰藍，內嵌亮青色面板，角色左側耳機伸出一根細灰天線，頂端一顆青綠圓燈。正面看天線在畫面右邊。
純白長袖連身服，圓肚、短腿，袖口素白。手掌和腳尖是圓鈍橘色小爪，只有雙腳踝各繞兩道細藍線，線間露白。鮮藍三角領巾在角色左頸側打小結，胸前倒三角布面印白色右斜大寫 FIT，字母由左至右。領巾下方偏一側露出短藍橫條。只有一條從腰後伸出的蓬鬆橘尾，白色尾尖與橘毛以三四個圓弧毛齒交接。
乾淨白底，輪廓黑而俐落，線端圓潤，五官線條較細。大色塊平塗，僅眼罩疊色和尾巴有少量明暗變化。完整保留耳尖、天線、腳尖和白尾尖，輪廓四周留白。
```

### English

```text
Use the attached official four-view FIT sheet as the identity reference. Draw one full-body orange fox mascot, 菲特 (FIT), with a broad round head, a short pear-shaped body and tiny limbs. From ear tips to chin, the head occupies about 60% of the total height. Give the fox one small upturned tuft, a few pointed cheek tufts, upright triangular ears with thick black tips, orange bases, white inner ears and orange backs. Join the white cheek patches into a rounded white chin beneath a tiny glossy black oval nose.
A single transparent green wraparound visor spans both eyes. Keep the short teal brows and eyes legible behind the tint. The visor turns pale aqua over the white cheek patches. Add compact cyan headset modules in pale blue-gray housings and one slim gray antenna with a bright turquoise tip on the character’s left, viewer’s right in front view.
Dress FIT in a plain white long-sleeved one-piece suit with plain white cuffs, rounded orange mitts and orange feet. Put exactly two fine blue bands around each ankle, separated by white. Tie a bright blue triangular neckerchief at the character’s left side. Print the three white italic capitals FIT left to right on the front triangle. A small blue tab peeks out below. Show one fluffy orange tail ending in a white tip with a scalloped border.
Crisp rounded black outlines, finer facial strokes, clean flat color, very subtle shading on the tail and visor only. Plain white background. Leave breathing room around the ears, antenna, paws and tail.
```

## 2. 八張正式情境稿

以下的左右指觀眾看到的畫面。單張重現可沿用情境稿的構圖。製作同一段動畫或一組轉面時，天線和領巾結以四視圖為準，讓角色轉身帶動配件。切換朝向後仍須能正向讀出 FIT、GIS MAP 和 +1。

### 2.1 站著微笑

![菲特站著微笑](official/fit-smile.jpg)

正面自然站立，雙臂向下斜伸，腳掌併近，蓬尾在畫面右下方輕輕翹起。深青直橢圓眼張開，兩眼朝畫面左的一側各留一個小圓缺口，淺青橢圓高光落在眼睛下半部。兩眉放鬆，鼻下畫一條短 U 形閉口微笑。

Stand facing forward with relaxed arms angled down and feet close together. The tail sweeps out low to screen right. Open deep teal oval eyes have a small notch on each screen-left edge and a pale aqua oval highlight low inside each eye. Relaxed brows and a short U-shaped closed smile.

### 2.2 瞇眼笑

![菲特瞇眼笑](official/fit-laugh.jpg)

身體微側，頭向一旁傾，一腳踏地、另一腳向後勾，兩臂一前一後，尾巴在畫面右側上翹。兩眼擠成相向的 > < 形，眉毛上提。嘴巴張大，紅色口腔、白色弧形上齒、珊瑚粉舌頭。

Lean playfully on one foot with the other heel kicked back and the tail curling up at screen right. Squeeze both eyes into inward-pointing chevrons, > <. Open laughing mouth with a white upper tooth arc and a coral tongue.

### 2.3 開心

![菲特開心](official/fit-joy.jpg)

正面站直，兩隻橘色小掌在下巴下方合攏，手肘向兩側彎。兩眼張大發亮，高光移到上半部，眉毛上揚，露齒張嘴大笑。尾巴向畫面右下伸展。

Stand front-on with both orange mitts clasped under the chin and elbows out. Large sparkling open eyes with high highlights, raised brows, wide toothy grin and pink tongue. The tail fans out low to screen right.

### 2.4 打瞌睡

![菲特打瞌睡](official/fit-doze.jpg)

坐在地面，兩腿向前伸，兩掌扶著一本攤開的綠色小書，尾巴在畫面右側高翹。頭微微低垂，雙眼各用兩條短橫線表達緊閉，嘴巴張成小小紅色 O 形，像正讀到一半睡著。

Sit with both feet forward, holding an open little green book in two paws. Tail raised on screen right. Head nodding, eyes closed as paired short horizontal strokes, mouth a tiny red O as the fox falls asleep mid-page.

### 2.5 吃飯糰

![菲特吃飯糰](official/fit-onigiri.jpg)

坐著向畫面左邊探頭，雙掌抱住一個幾乎和上半身一樣大的白色三角飯糰。飯糰頂部被咬掉一口，下方有深灰海苔與白色 FIT。眼睛張開望著食物，臉頰鼓鼓，嘴角捲起，留兩三顆小水滴。尾巴露在畫面右側。

Seated, lean left and hug a huge white triangular rice ball with a bite missing at the top. Its dark seaweed patch bears white FIT lettering. Look at the food with wide eyes, puffed cheeks and a curled smile. A couple of tiny droplets, tail visible to screen right.

### 2.6 拍照

![菲特拍照](official/fit-selfie.jpg)

單腳輕跳，另一腳向後彎。面向畫面右側，畫面左眼眨成折線，另一眼看著直立的黑色手機，笑著自拍。手機背面有白色小圖記與 FIT。白色連身服外加粉紅百褶短裙，白尾尖露在畫面左側。只有這張使用裙裝。

Hop on one foot, the other leg bent back. Face screen right, wink the eye on screen left and smile toward a black phone held upright for a selfie. A tiny white emblem and FIT on the phone back. Add a pink pleated skirt over the white suit for this pose only. White tail tip at screen left.

### 2.7 聽音樂

![菲特聽音樂](official/fit-music.jpg)

面向畫面右側，肩上扛一台藍色手提音響，兩顆黑色圓喇叭和藍色中心清楚可見。靠音響的橘掌扶著提把，另一掌向畫面右側比簡筆 V 手勢。單眼眨起、露齒笑，一腳抬起踏拍，尾巴從畫面左側露出。

Groove toward screen right with a blue portable stereo on one shoulder. Show two black speaker cones with blue centers. One paw holds the handle and the other makes a simple two-pronged V. Wink and grin, lift one foot to the beat, tail visible on screen left.

### 2.8 地圖 +1

![菲特地圖 +1](official/fit-map-plus-one.jpg)

面向畫面右側，單腳輕快跨步，畫面左眼眨起，張嘴笑。手臂夾著一卷斜放的米黃色地圖，紙面沿卷軸印藍色 GIS MAP。另一手在畫面右側舉起淡黃色黑框小牌，牌面只寫黑色 +1。兩個字樣各自清楚，尾巴從畫面左側露出。

Step toward screen right, wink the eye on screen left and smile with an open mouth. Tuck a diagonal rolled cream map marked GIS MAP in blue under one arm. Hold up a small pale yellow sign with a black border at screen right. The sign reads +1 in black. Keep the two inscriptions distinct. Tail at screen left.

## 3. 正交四視圖

保留主提示中的造型、線條和配色。將單隻入鏡與構圖敘述換成以下段落。

```text
製作一張橫式 16:9、白色或暖白底的角色建模設定稿，四隻是同一角色的四個視角。由左至右依序為正面、朝畫面左的標準側面、背面、臉朝畫面左的正面 45°。同一個水平視線高度、正交投影、同一個 T 姿勢，耳尖、肩線、腳底對齊。雙臂自然平舉，兩腳略分。側面雙臂沿視線重疊，只露出近側橘掌圓端。正面與斜前是張眼微笑，深青直橢圓眼有小圓缺口和下半部淺青高光，嘴是一道短 U 形弧線。背面只看見橘色後腦、黑邊橘耳背、耳機、藍色頸帶和小結，背部素白。天線、領巾結和尾巴保持在同一解剖側，正面在畫面右側，背面移到畫面左側。背面不印 FIT。除領巾字樣外不附排版、標題或情境道具。
```

```text
Create a single 16:9 character turnaround on warm white. Place four equally scaled orthographic views of the same fox in one row, left to right: front, exact profile facing screen left, back, and front three-quarter facing 45 degrees toward screen left. Use the same T-pose in every view, level arms, feet apart, ears, shoulders and soles aligned. In profile, the arms overlap and the nearest paw reads as an orange circle. Use open teal oval eyes with a small notch and a pale aqua highlight low inside each eye, plus a simple curved smile. From behind, show the orange back of the head and ears, thick black ear tips, headset, blue neck band and knot, and a plain white back. Keep antenna, knot and tail on the same anatomical side, screen right in front and screen left in back. No back logo, labels, props or title graphics.
```

### 尺寸與方向核對

下列比例按 1672 × 941 四視圖的正面輪廓估讀，供對形使用。圖中沒有實際公分尺寸。

| 項目 | 正稿觀察 |
| --- | --- |
| 頭身 | 耳尖到腳底約 477 px，耳尖到下巴約 286 px。包含耳朵約占全高 60%，不含耳朵從圓額到下巴約占全高 47%。 |
| 頭寬與臂展 | 兩頰最外毛尖相距約 320 px，略寬於平舉雙掌外緣約 310 px。肩膀和軀幹收在大頭下。 |
| 正面 | 站姿雙臂自然垂下，設定稿雙臂平舉。天線、領巾小結及尾巴在畫面右側。 |
| 側面 | 鼻尖朝左，口鼻只微凸，近側耳機和圓掌外端可見。頭後圓，尾巴從後腰向右伸。 |
| 背面 | 只見橘色耳背和後腦，黑色耳尖保留。天線、小結與尾尖移到畫面左側，藍色頸帶繞到後頸，背部無字。 |
| 正面 45° | 鼻尖朝左，遠側臉頰略窄，近側耳機和天線清楚。兩眼仍可辨認，眼罩沿頭部轉折。 |

## 4. 3D 建模參考提示

以下為從正式平面設計延伸的材質、攝影和分件建議。使用主提示的前三段描述造型，移除 2D 平塗要求，再追加這一段。

```text
將附圖中的菲特做成一隻可供 VRM 建模參考的 Q 版 3D 公仔。保留四視圖中的矮身比例、略凸的白口鼻、兩頰毛尖、橘色耳背與白尾尖分色。白色連身服是連續的柔和圓面，袖口乾淨，腳踝各有兩道藍環。領巾是獨立薄片，有清楚的側結和正面白色 FIT。眼罩是薄的半透明綠色曲面，和臉保留微小間隙，眼睛、眉毛與高光置於鏡片後方。小面積柔光，消光材質，平滑色階，只在耳機和鼻頭加弱高光。正面站立微笑，鏡頭與眼睛同高，柔白棚景、輕微接地影、單隻全身。
```

```text
Make a full-body stylized 3D modeling reference for a VRM of FIT. Preserve the four-view silhouette, white short muzzle, cheek tufts, orange ear backs and scalloped white tail tip. Sculpt a soft continuous white suit with plain cuffs and two blue bands around each ankle. Model the blue neckerchief separately with its side knot and readable white FIT. Float the thin transparent green visor just off the face, with the eyes, brows and their painted highlights behind it. Use matte surfaces, restrained cel shading and small glints on the nose and headset. Front-facing standing smile, eye-level camera, white studio sweep and soft contact shadow.
```

### 後續 VRM 實作建議

- 保留四指併掌的圓形剪影，拇指在握物時才從側面分開。V 手勢可另做表情形變或替換掌形。設定稿中的手是橘色圓端。
- 張眼、單眼眨、雙眼擠笑、睏倦短橫線要能獨立切換。開心時高光上移，閉眼時一起隱藏。笑眼用兩個內收折角。
- 領巾前片、側結與耳機天線各自定位。做動作時避免白字翻面，讓手持道具跟隨手腕。粉紅裙只在自拍變體載入。
- 尾巴由根部帶動中段和白尾尖。保持白色毛齒分界，即使轉身也能分辨尾尖。白色手臂和軀幹相疊時用細輪廓或接觸陰影分出前後。

## 5. 色彩參考

從四視圖正面取樣的近似螢幕色，供跨圖比對。UI 稿未指定品牌標準色值。眼罩覆蓋不同底色後會呈現不同色彩，應保留透色關係。

| 區域 | 取樣色 | 使用方式 |
| --- | --- | --- |
| 額頭橘毛 | `#FE8222` | 手腳與橘尾沿用相近色相 |
| 白頰、連身服 | `#FDFDFD` | 以黑色輪廓和白底分離 |
| 眉眼深青 | `#0A7063` | 眼罩下仍需保留對比 |
| 眼內高光 | `#A7FAF2` | 直橢圓，大小和位置依表情 |
| 綠罩疊在橘毛上 | `#8BAC75` | 畫面合成後的色彩 |
| 綠罩疊在白頰上 | `#B6FDFF` | 鼻子兩側的淺青弧面 |
| 藍領巾、腳踝線 | `#0189FF` | 領巾正面 FIT 用白字 |
| 天線頂燈 | `#03F4E3` | 小圓燈，與耳機青色呼應 |

## 6. 負面提示

```text
排除多尾、耳背白心、犬科長吻、寫實長毛、人類五指、尖爪、黑墨鏡、雙框眼鏡、雙天線、遮住眼睛的高反光、海軍藍西裝、翻領、鈕扣、拉鍊、袖口條紋、三道腳環、額外文字、水印、鏡像或拼錯的 FIT。只保留本情境指定的服飾、道具和字樣。
```

```text
Avoid extra tails, white inner patches on the backs of the ears, a long muzzle, realistic fur, human fingers, sharp claws, opaque sunglasses, separate lenses, twin antennas, glare across the eyes, navy jackets, lapels, buttons, zippers, striped sleeves, three ankle bands, watermarks and reversed or misspelled FIT lettering. Include only the specified props, clothing variants and text.
```

## 7. 出圖驗收

- [ ] 黑耳尖、白內耳、橘耳背、額毛、白頰和單條白尖尾均與對應視角相符。
- [ ] 一體式綠色透明眼罩後的表情清楚。只有一根天線，正面在畫面右側。
- [ ] 白色連身服、素白袖口，左右腳踝各兩道藍環。沒有多畫手指或多長一條尾巴。
- [ ] 領巾是有側結的藍色布巾，FIT 正向、白色、斜體。道具遮住領巾時不補印第二處胸標。
- [ ] 情境道具和表情彼此吻合。飯糰海苔與手機上的 FIT、地圖上的 GIS MAP、黃牌上的 +1 分別核字。
