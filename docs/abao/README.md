# 阿寶與地圖 · v8

長身版另見[阿寶 V2.1 互動展示與招手影片](Greeting/README.md)。下方是 Q 版持圖造型。

下載或在本機開啟 [互動預覽](Abao-Map-v8.html)。單檔已內嵌原稿、VRM、VRMA 和播放器，可用 Chrome 離線開啟。拖曳轉動，滾輪縮放，雙擊回正。按「腰包」看右前方向和褲子的明線，按「手部」看握筆與拿圖。GitHub 網頁只顯示原始檔。

[原畫對照](Abao-comparison.png) · [正面與兩個斜角](Abao-angles.png) · [v7、v8 細節](Abao-details.png) · [四角度腰包](Abao-pouch.png) · [6 秒環繞](Abao-Map-v8.mp4)

![原設計與持圖站姿](Abao-comparison.png)

## 檔案

| 用途 | 選用檔案 |
|---|---|
| 直接檢視站姿 | [固定 GLB](Abao-Map-v8.glb)，219,252 個三角面，含道具和表情 |
| 編輯骨架或表情 | [Blender 5.3.1 場景](Abao-Map-v8.blend)，打開即為持圖姿勢，貼圖內嵌 |
| 用 VRM 播放器重現站姿 | 載入 [VRM 1.0](../../models/abao-map-v8.vrm)，再套 [VRMA 1.0](../../motions/poses/standing/abao-map-v8.vrma)。單開 VRM 為帶道具的 T-pose。VRMA 以 30 fps、31 個樣本保持一秒，包含全部指骨和張嘴笑。支援 blink，站姿保持睜眼 |

角色由 3WA / Abao 製作，保留 VRM 內的作者與使用限制。這是獨立的持圖造型。四格工房的空手 Q 版及長身版保持原樣，執行原工房的角色生成器不會重建本版。換其他動作時要配合握法或移除道具。

## 製作依據

[原彩稿](../art/comic-cast-v1/references/abao-original.png) 決定個性、衣著及站姿。[灰階展臂稿](abao-tone.png) 用於 Hunyuan3D 2.1 Shape 的單張幾何生成，參數為 30 步、八叉樹解析度 256、種子 42。[彩色展臂稿](abao-color.png) 協助分色。這組測試選灰階稿，因為辮尾離肩、袖口有厚度，指縫和臉部也適合後續編修。

從空手模型依次重畫材質、建立眼口表情、分指、配置髮束與外套彈簧骨，再還原原稿重心。左手握摺圖，右手捏鉛筆。v8 收細拇指約三成，改掉頸部鋸齒色塊，將腰包往角色右前方塑出厚度，褲子改為直中縫和 J 形明線。辮尾往身後調整，避免中性姿碰肩。通用步驟、條件和替代方案見 [chibi-vrm-from-art](../../skills/chibi-vrm-from-art/SKILL.md)。

## 重跑檢查

從專案根目錄執行。第二項以已安裝且能從 PATH 啟動的 Blender 5.3.1 為例。兩項都只讀取檔案。

```powershell
python skills/chibi-vrm-from-art/scripts/check_pair.py models/abao-map-v8.vrm motions/poses/standing/abao-map-v8.vrma --require-fingers --expression blink --expression aa --min-springs 10
blender --background --factory-startup --disable-autoexec --python-exit-code 1 docs/abao/Abao-Map-v8.blend --python scripts/abao/verify_pose.py
```

- Blender MCP 在獨立副本處理模型。另以背景程序重匯 VRM 並重開 .blend，六個網格與 GLB 的三角數相同，雙向頂點位置差小於 0.001 mm。靜態主網格在展臂、持圖兩姿的非共點三角自交皆為零。持圖姿與兩件道具交叉為零，最近手部頂點至地圖約 0.074 mm、至筆約 0.520 mm。
- Three.js 實播 51 根人形骨旋轉、髖部平移及兩個表情，共 54 軌。角色含 30 根指骨與 10 條彈簧鏈。Chrome 斷網測試桌面及行動尺寸，未測實體手機。MP4 是鏡頭環繞，非角色舞蹈。
- 3wa_3dviewer MCP 已核對 GLB 雜湊與遠近視角。預設遠景的眼口可見少量色點，近景與離線預覽未見同樣現象。穿插檢查限於上述姿勢。
