# VRM Mascot — 可互動 3D 吉祥物

Phase 1 MVP：載入 VRM 模型，實現 idle / blink / mouse look / wave / dance 等互動。

## 平常從哪裡開始

先到角色庫選角色，再從 Pose Library 挑動作，最後用 Runtime 看演出。找新動作才需要開 Motion Mine 或 Motion Capture Lab。完整入口、資料位置與驗證方式見 [工作台導覽](docs/workbench-guide.md)。

## 快速開始

```bash
cd /d D:\mytools\my_vrm_mascot
run_server.bat

# 開啟瀏覽器
# http://127.0.0.1:8765/
```

如果是第一次在新環境啟動，先安裝本專案自己的最小後端相依：

```bash
python -m pip install -r requirements.txt
```

> **注意**：ES Module 需要 HTTP server，不支援 `file://` 協定。

正式首頁是 Workbench / Portal：

```text
http://127.0.0.1:8765/
```

### 十人雙版圖鑑

[角色圖鑑與模型下載](docs/comic-cast/README.md) 收錄十人的 Q 版與長身版。完整取回專案後可直接開啟 [離線圖鑑](docs/comic-cast/index.html)，切換並排比較，點人物查看 3D 站姿。工房預設角色維持原樣。

### 角色動畫與短片製作技能

從原畫建模可選 [Q 版角色](skills/chibi-vrm-from-art/SKILL.md) 或 [長身版角色](skills/tall-vrm-from-art/SKILL.md)。長身版沿用小咪 V9 與阿寶的三視展臂稿、Hunyuan3D-2mv、分件上色與掌型接合流程，附三視稿和彈簧骨檢查工具。已有 VRM 和站姿可直接從下列動作技能開始。

| 想做的事 | 技能 | 可重跑的範例 |
|---|---|---|
| 跑跳、跳舞、揮手與握持道具 | [vrm-character-animation](skills/vrm-character-animation/SKILL.md) | 羽山跨欄、小咪平板握姿量測 |
| 多人攻防、接招、閃避與壓軸 | [vrm-action-choreography](skills/vrm-action-choreography/SKILL.md) | 魏小姐出拳、大閔格擋反踢 |
| 分鏡、運鏡、配樂與成片驗收 | [vrm-animation-director](skills/vrm-animation-director/SKILL.md) | [拍攝指令與自訂場景](skills/vrm-animation-director/references/render.md) |

可在提示中指定專案內的 `SKILL.md`。如需用 `$vrm-animation-director` 等名稱觸發，將三個技能資料夾一起放進 Codex 使用者的 `skills` 目錄，保留同層結構，略過 `node_modules`。以下命令以專案根目錄為準，使用已安裝的 Chrome 與 Node.js 20 以上。

```powershell
npm ci --prefix skills/vrm-animation-director/scripts --ignore-scripts --no-audit --no-fund
node skills/vrm-animation-director/scripts/render.mjs --verify all
node skills/vrm-animation-director/scripts/render.mjs --scene motion --at 2 --out output/hurdle.png
```

[《大閔家的日常》](docs/comic-cast/QComedy/README.md) 收錄五集 Q 版家庭喜劇。[三集連播](docs/comic-cast/QComedy/3WA-Family-05-08-03-720p-share.mp4) 從《最後一顆貢丸》開場，接著是《阿寶的 AI 修圖》和《爸爸，簽個名》。

[《午夜轉椅 · Q 版》](docs/comic-cast/MidnightSwivelQ/README.md) 是一支 32 秒的深夜喜劇。大閔和魏小姐看著電視裡的井，阿寶也在井裡看著他們。

[《灰階五人組 · 大閔一家＋阿寶》](docs/comic-cast/GrayFamilyQ/README.md) 把二世、二世之一和阿寶帶進鏡頭。這回大閔還是笑得最開心。

[《灰階五人組 · Q 版》](docs/comic-cast/GrayFiveQ/README.md) 有寬版與方形版。五人依序對鏡頭擺出表情，大閔負責露齒笑。

### 長身版表情舞台

[十人站姿與 Q 版對照](docs/tall-cast-v1/index.html) · [七人表情表](docs/tall-cast-v1/Faces.html) · [羽山等七位長身版 V1 模型、動作與母檔](docs/tall-cast-v1/README.md)

[《魏小姐 1v9・天台再戰》](docs/mswei/Rematch/README.md) 是全員長身版的一分鐘對打短片，附 1080p、720p 與重拍腳本。大閔於第 40 秒登場。

| 角色 | 離線舞台 | 影片 | 模型與重建 |
|---|---|---|---|
| 阿寶 V2.1 | [微笑、眨眼與側辮物理](docs/abao/Greeting/Abao-Multiview.html) | [環繞招手 · 8 秒](docs/abao/Greeting/Abao-Greeting.mp4) | [VRM、Blender 與三個動作](docs/abao/Greeting/README.md) |
| 小咪 V10 | [特寫、驚呼與自動眨眼](docs/xiaomi/Pawstep/V10/Xiaomi-Pawstep.html) | [小咪的貓步 · 16 秒](docs/xiaomi/Pawstep/V10/Xiaomi-Pawstep.mp4) | [VRM、Blender 與舞台腳本](docs/xiaomi/Pawstep/V10/README.md) |
| 魏小姐 V1 | [開懷、正經與髮尾物理](docs/mswei/Greeting/MsWei-Multiview.html) | [揮手致意 · 9 秒](docs/mswei/Greeting/MsWei-Greeting.mp4) | [VRM、Blender 與三個動作](docs/mswei/Greeting/README.md) |

將單檔 HTML 下載到本機即可離線操作。演出版獨立保存，工房與原圖鑑維持原本的選角。

### 阿寶持圖版

[阿寶與地圖 v8](docs/abao/README.md) 由灰階展臂稿製作，側辮、頭髮和外套有彈簧骨，雙手分別握著地圖和鉛筆。下載 [單檔預覽](docs/abao/Abao-Map-v8.html) 後直接開啟，可離線轉動、比對原稿並近看手勢和腰包。此演出版本與工房的空手角色分開保存。

[製作技能](skills/chibi-vrm-from-art/SKILL.md) 收錄從設計圖到 VRM 與 VRMA 的做法。將 `skills/chibi-vrm-from-art` 整個資料夾放入 Codex 使用者的 `skills` 目錄，即可用 `$chibi-vrm-from-art` 指定這套流程。

### 小咪與靈感平板

[小咪的模型與動作](docs/xiaomi/README.md) 收錄空手母檔、持平板站姿、招呼和 16 秒配樂舞蹈《Pocket Spark》。可直接看 [舞蹈影片](docs/xiaomi/Xiaomi-Dance.mp4)，或下載 [互動舞台](docs/xiaomi/Xiaomi-Dance.html) 離線開啟，按「音樂」聽配樂。這組模型獨立保存，工房仍使用原有的兩種身形。

### 小咪的貓步 · 長身版 V9

[小咪 V9](docs/xiaomi/Pawstep/README.md) 收錄長身版 VRM、Blender 原檔和三組動作。打開 [16 秒配樂舞蹈](docs/xiaomi/Pawstep/Xiaomi-Pawstep.mp4) 看轉身和小跳，或下載 [離線舞台](docs/xiaomi/Pawstep/Xiaomi-Pawstep.html)，在背面視角切換馬尾與耳側捲髮的物理擺動。

### 四格角色工房

小咪的[3.1 頭身 Q 版](http://127.0.0.1:8765/comic_studio.html?actor=xiaomi)和[六頭身版](http://127.0.0.1:8765/comic_studio.html?actor=xiaomi&style=tall)都戴著順著頭型的貓耳髮箍，搭配寬鬆落肩外套。高馬尾和腰間小熊會隨動作搖擺。兩版都以正偉的 170 公分為基準，場景身高為 159/170。工房選「動作」→「拿平板」可預覽左手持平板，切回「站立」即卸下。平板只在工房顯示，下載的 VRM 和試鏡都保留空手。

[實際模型對照圖](docs/xiaomi/vrm-preview.png) · [角色設定](docs/xiaomi/avatar_prompt.md) · [Q 版 VRM](models/xiaomi.vrm) · [六頭身 VRM](models/xiaomi-tall.vrm)

準線吉祥物「菲特 FIT」在同一個角色選單下有兩套獨立 VRM。點上方的「白色連身服」或「深藍制服」切換。右上「下載 VRM」會下載目前這一套。可旋轉、切換表情、揮手及暫停，選左右手握柄後可用「握柄特寫」檢查握力。

- [白色連身服工房](http://127.0.0.1:8765/comic_studio.html?actor=feite&outfit=white) · [VRM](models/feite-white.vrm) · [正式四視圖與提示詞](docs/feite/avatar_prompt.md)
- [深藍制服工房](http://127.0.0.1:8765/comic_studio.html?actor=feite) · [VRM](models/feite.vrm) · [深藍版設定](docs/feite/avatar_prompt-navy.md)
- [兩版重建與握柄檢查](scripts/feite/README.md)

開啟[角色工房](http://127.0.0.1:8765/comic_studio.html)，調整造型後按「儲存並試鏡」。[羽山試鏡台](http://127.0.0.1:8765/audition.html?actor=hayama) 會載入同一瀏覽器、同一網站來源最後儲存的造型，播放站立、跑步、停下。未指定角色的[一般試鏡台](http://127.0.0.1:8765/audition.html) 仍使用角色池。

頁首可切換十位人類角色和菲特 FIT，預設仍為羽山。每位角色各自儲存造型，切換時會保留臉部特寫或回到全身。小黑和正偉可換帽色，其餘角色可調髮色。共用眼眉、五母音、待機、手型和跑步試鏡。新樣角以[原彩稿與建模包](docs/art/comic-cast-v1/README.md)為準，沿用羽山的骨骼階層和表情底模。Q 版的魏小姐與阿寶分別為 2.65、2.68 頭身。二世和二世之一等高，鞋底至頭皮均為羽山的 81%，採 2.45 頭身，胯高與膝高分別為各自身高的 30% 和 14%。阿寶的側辮由頭和胸部共同帶動。正偉的設定為 170 公分、74 公斤，採 2.70 頭身，和羽山使用相同的場景身高基準。相機可在工房切換站立手持、掛胸或卸下。選「站立手持」搭配自然手型時會握住相機。Q 版和[七頭身正偉](http://127.0.0.1:8765/comic_studio.html?actor=zhengwei&style=tall)都可按「試拍」預覽雙手取景與按快門，播完回到站姿。試拍動作由工房播放，未寫入 VRM。切換其他動作、手型或跑步時改由斜背帶掛在胸前。卸下狀態會隨造型儲存，兩種比例各自獨立。

頁首的「Q 版」和「長身版」可切換同一角色的兩套 VRM。預設仍為 Q 版。兩版各自儲存造型，進入試鏡或返回工房都會保留所選比例。長身版的羽山、小黑、小閔、大閔、阿寶和正偉為 7 頭身，魏小姐和小咪為 6 頭身，兩個孩子為 5.5 頭身。以鞋底至頭皮為身高、下巴至頭皮為頭高，不計髮尖或帽子。兩版保留原本的相對身高差。

開啟[長身版羽山的臉部特寫](http://127.0.0.1:8765/comic_studio.html?actor=hayama&style=tall&view=face)，拖曳旋轉可看鼻樑、鼻尖及鼻翼。從左上方換角可比較小閔和大閔的眼鏡，以及孩子較短的鼻樑。[長身版跑步試鏡](http://127.0.0.1:8765/audition.html?actor=hayama&style=tall) 會依腿長調整步速、接地時機及跟拍鏡位。

[魏小姐](http://127.0.0.1:8765/comic_studio.html?actor=mswei&style=tall&view=face)與[阿寶](http://127.0.0.1:8765/comic_studio.html?actor=abao&style=tall&view=face)的長身版採用 C 版圓下巴和淡唇微笑。魏小姐的酒紅短髮內層包臉，外層髮尾往外翹。阿寶的銀灰瀏海長短不對稱，左肩三股辮由頭骨和胸骨共同帶動。切換「眨眼」、「大笑」或「共用試音」時，眼摺與唇緣會跟著表情改變。兩人的臉部和髮束貼圖已內嵌在 VRM，可直接在工房調整髮色。更新舊模型可用下方的長身版建置迴圈，不影響 Q 版。

在兩人的長身版工房選「自然待機」，等約兩秒看側望，再按「轉頭」、「站立」和「揮手」。瀏海、髮尾和辮子會先跟著頭肩移動，停下後各自回穩。選「靜止」可檢查站姿。切到「只看呼吸」後拖成斜側面，可看到吸氣時胸廓微微向外展開。按「揮手」時右側衣襟隨手臂斜向上提，放下時回穩。翻領、襯衫、釦子、口袋和縫線一起變形。

兩份長身版 VRM 內含 `torsoBreath`、`torsoReach`、`torsoRise` 和 `torsoFall` 四個自訂變形。跑步試鏡依接地後的胸骨高度變化計算回彈，暫停和倒拖可比較同一幀。舊模型仍可顯示原有動作，重建兩份長身模型後才有衣料變形。外部播放器需自行驅動這四個權重。

| 角色工房 | 識別造型 | 跑步試鏡 |
|---|---|---|
| [羽山](http://127.0.0.1:8765/comic_studio.html?actor=hayama) | 高刺頭、藍工作服與扳手 | [羽山試鏡](http://127.0.0.1:8765/audition.html?actor=hayama) |
| [小黑](http://127.0.0.1:8765/comic_studio.html?actor=xiaohei) | 半瞇眼、短鬍、深灰針織帽和橘色斜背包 | [小黑試鏡](http://127.0.0.1:8765/audition.html?actor=xiaohei) |
| [小閔](http://127.0.0.1:8765/comic_studio.html?actor=xiaomin) | 短寸、圓框眼鏡、薄荷綠帽 T 和白鞋 | [小閔試鏡](http://127.0.0.1:8765/audition.html?actor=xiaomin) |
| [大閔](http://127.0.0.1:8765/comic_studio.html?actor=damin) | 外掃短髮、紅棕方框眼鏡、芥黃外衫和腕錶 | [大閔試鏡](http://127.0.0.1:8765/audition.html?actor=damin) |
| [魏小姐](http://127.0.0.1:8765/comic_studio.html?actor=mswei) | 酒紅偏分鮑伯、金三角髮夾、梅紫西裝和低跟鞋 | [魏小姐試鏡](http://127.0.0.1:8765/audition.html?actor=mswei) |
| [阿寶](http://127.0.0.1:8765/comic_studio.html?actor=abao) | 銀灰瀏海、左肩側辮、深藍工作外套與右髖橘色工具包 | [阿寶試鏡](http://127.0.0.1:8765/audition.html?actor=abao) |
| [二世](http://127.0.0.1:8765/comic_studio.html?actor=second) | 高低眉、藍綠拉鍊帽 T、橘色口袋與卡其反摺褲 | [二世試鏡](http://127.0.0.1:8765/audition.html?actor=second) |
| [二世之一](http://127.0.0.1:8765/comic_studio.html?actor=second-one) | 圓眼上揚眉、金黃上衣、深紫插肩袖與深灰反摺褲 | [二世之一試鏡](http://127.0.0.1:8765/audition.html?actor=second-one) |
| [正偉](http://127.0.0.1:8765/comic_studio.html?actor=zhengwei) | 綠色棒球帽、磚紅雙袋襯衫、橄欖直筒褲、米白球鞋與斜背相機 | [正偉試鏡](http://127.0.0.1:8765/audition.html?actor=zhengwei) |
| [小咪](http://127.0.0.1:8765/comic_studio.html?actor=xiaomi) | 棕色高馬尾、貓耳髮箍、眉框眼鏡、白色 3wa 外套和奶油色小熊 | [小咪試鏡](http://127.0.0.1:8765/audition.html?actor=xiaomi) |

羽山母模 1.3 新增[臉部特寫](http://127.0.0.1:8765/comic_studio.html?view=face)。移動游標或輕觸角色，瞳孔和高光會跟著移動。「自動環顧」依序看向左右上下，「看前方」固定視線。挑眉左右以羽山本人為準，眉形、表情和五個母音可分開試。按「自然」讓眉毛跟著表情和台詞變化。

選羽山時可按「播放台詞」試聽「嗨，我是羽山。準備好了嗎？一起跑步吧！」，可暫停或直接拖曳時間軸。離開臉部特寫即停止。試音檔 `data/hayama/greeting.wav` 以 Windows 本機 Microsoft Zhiwei 台灣華語男聲合成。`js/HayamaSpeech.js` 的字音、眨眼與點頭時間只對應這段試音。VRM 內含視線、眉形和嘴型，台詞與互動由網頁驅動。

**即時對嘴** 在臉部特寫內按「共用試音」，所有角色都能用同一段台灣華語合成音檔 `data/comic/cast-test.wav` 試演，不需要麥克風。也可按「開啟麥克風」，允許本機收音，或按「選擇音檔」試播瀏覽器能解碼的本機語音。下方音量條和五個母音按鈕會同步顯示分析結果。麥克風只在本機分析，不回放、不錄製、不上傳。使用本機 127.0.0.1、localhost 或 HTTPS。按停止、改選手動嘴型、播放或拖曳台詞、離開臉部特寫或切到背景，都會停止即時音源並釋放收音。拒絕授權後仍可選音檔。

即時模式從音量與頻譜估算五個嘴型的混合權重，沒有辨識文字。清晰的單人語音效果較好，音樂、環境聲與不同音色都可能影響判斷。想比較同一句話，可用「選擇音檔」開啟 `data/hayama/greeting.wav`，再按「播放台詞」看人工編排的版本。

**待機動作** 可從頁首切換「自然待機」、「只看呼吸」或「靜止」。自然待機會眨眼、偏頭、抬腕和點頭，呼吸帶動胸口與肩膀。瀏覽器偏好減少動態效果時，初始為靜止。即時對嘴可疊加待機動作，手部特寫、測試姿勢與固定台詞試演會暫停待機，方便停格。這些預覽選項不會改寫造型或 VRM。

雙手保有 30 根指骨。按「右手特寫」後可拖曳旋轉，從掌紋轉到手背看指甲，並切換自然、張掌、握拳、指向。按其他鏡位或動作回到全身。「自然」會在揮手時張開右手。表情、手型及測試姿勢只供預覽。

[魏小姐長身版試鏡](http://127.0.0.1:8765/audition.html?actor=mswei&style=tall)和[阿寶長身版試鏡](http://127.0.0.1:8765/audition.html?actor=abao&style=tall)使用 VRM 彈性骨。魏小姐髮夾附近的髮束固定，瀏海、短髮外層和後頸分開回彈。阿寶的辮身帶動髮圈，髮圈下方的短尾再跟著擺動，肩前和左衣襟有兩段膠囊碰撞體，可減少辮尾穿入工裝口袋。試鏡台每秒取樣 60 次，暫停或倒拖可重看同一幀。若僅換了程式，請用下方指令重建 `mswei` 和 `abao` 的長身版 VRM。

試鏡時羽山隨跑步漸握雙手，並限制過大的髖、膝彎曲角度。袖子、腰側與褲管的立體皺褶跟著骨架彎曲，沒有即時布料碰撞。髮尖由七組 VRM 彈性骨帶動，工房保持靜態髮型。試鏡台載入時會先按固定步長計算這段跑步的回彈，拖曳時間軸也能停格比較。起跑前會挑眉，跑動時收眉，停下會回看鏡頭並笑。舊版母模缺少視線、表情或髮束彈性骨時請先重建。

四格角色的預設母模可從原始碼重建，外部動作檔另備。新工作目錄可從專案根目錄重建預設母模，建置指令會更新 `models/` 下對應的 VRM。如有手修版本，可用 `--output` 另指定檔名。

```powershell
.\conda_vm\server\env\python.exe scripts\hayama\build.py
.\conda_vm\server\env\python.exe scripts\hayama\build.py --actor xiaohei
.\conda_vm\server\env\python.exe scripts\hayama\build.py --actor xiaomin
.\conda_vm\server\env\python.exe scripts\hayama\build.py --actor damin
.\conda_vm\server\env\python.exe scripts\hayama\build.py --actor mswei
.\conda_vm\server\env\python.exe scripts\hayama\build.py --actor abao
.\conda_vm\server\env\python.exe scripts\hayama\build.py --actor second
.\conda_vm\server\env\python.exe scripts\hayama\build.py --actor second-one
.\conda_vm\server\env\python.exe scripts\hayama\build.py --actor zhengwei
.\conda_vm\server\env\python.exe scripts\hayama\build.py --actor xiaomi
# 另建十位長身版，輸出至 models/<角色識別碼>-tall.vrm
foreach ($actor in @('hayama','xiaohei','xiaomin','damin','mswei','abao','second','second-one','zhengwei','xiaomi')) {
    .\conda_vm\server\env\python.exe scripts\hayama\build.py --style tall --actor $actor
    if ($LASTEXITCODE) { throw $actor }
}
.\conda_vm\server\env\python.exe scratch\test_comic_tall.py
.\conda_vm\server\env\python.exe scratch\test_comic_cast.py
.\conda_vm\server\env\python.exe scratch\test_hayama_vrm.py
.\conda_vm\server\env\python.exe scratch\test_hayama_clothing.py
.\conda_vm\server\env\python.exe scratch\test_hayama_palms.py
.\conda_vm\server\env\python.exe scratch\test_hayama_eyes.py
.\conda_vm\server\env\python.exe scratch\test_hayama_mouth.py
node scratch/test_hayama_face.mjs
node scratch/test_hayama_lip_sync.mjs
node scratch/test_hayama_voice.mjs
node scratch/test_hayama_idle.mjs
node scratch/test_hayama_hands.mjs
node scratch/test_hayama_hair.mjs
node scratch/test_hayama_torso.mjs
node scratch/test_hayama_recipe.mjs
node scratch/test_comic_character_recipe.mjs
node scratch/test_audition_motion.mjs
```

產製使用 Python 3.10 和 NumPy。兩頁沿用 jsDelivr 的 Three.js 與 three-vrm。試鏡另需本機 `davinci3_standardRun.vrma`，現有來源在 `local_assets/vrma/external/davinci_3dchat_batch3/`。工房造型記在 `formi.comic-q-v1.<角色 id>`，保留原有羽山的 `formi.comic-q-v1.hayama`，不會寫回母模、SQLite 或角色池。

原本 Agent Runtime 主展示：

```text
http://127.0.0.1:8765/mascot_runtime.html
```

開啟 Alicia Motion Mine：

```text
http://127.0.0.1:8765/motion_template_lab.html
```

開啟 Pose Library DB：

```text
http://127.0.0.1:8765/data.html
```

## 目錄結構

```
./
  index.html                  # Workbench 正式入口 / Alicia Motion Studio
  data.html                   # Pose Library DB 素材管理台
  pose_demo.html              # pose_demo.html?id=xxx DB 姿勢展示入口
  db.sqlite                   # 本機 SQLite 姿勢素材庫，首次使用自動建立
  mascot_runtime.html         # 原 Agent Runtime + VRM 主展示頁
  portal.html                 # Workbench 相容入口
  run_server.bat              # 啟動本機 server.py
  open_portal.bat             # 開啟正式 Workbench 首頁
  stop_server.bat             # 停止 8765 本機服務
  js/
    VrmMascot.js              # 主控制器（Three.js + VRM）
    MotionController.js       # 動作控制器（natural pose / idle / semantic motions / clip playback）
    MotionClips.js            # 短動作 clip 定義（wave/victory/warning_nod/shake_head/dance_short/punch_short）
    ExpressionProfiles.js     # 語意表情 profile 定義（neutral/happy/thinking/surprised/sad/angry）
    ActingBridge.js           # Conversation / runtime event -> mascot.act(state) bridge
    ActingPolicy.js           # Semantic acting state -> expression + clip + gaze 的演出策略
    ExpressionController.js   # 眨眼 + 表情控制
    MascotStateMachine.js     # 狀態機（dispatch / do / say / emote）
    LookAtController.js       # 滑鼠注視（EMA 平滑）
  css/
    mascot.css                # 深色主題 + glassmorphism
  vendor/                     # Three.js r149 + three-vrm 0.6.7（離線化）
  models/                     # VRM 模型
  motions/                    # Phase 2 用：VRMA / FBX 動畫檔
```

## Pose Library DB (M20.7)

`data.html` 是本機姿勢素材庫管理台，集中管理 GVHMR baked motion、VRMA、圖片、影片與 pose JSON。

主要入口：

```text
http://127.0.0.1:8765/data.html
```

單筆展示：

```text
http://127.0.0.1:8765/pose_demo.html?id=1
```

`db.sqlite` 使用 SQLite，自動建立於專案根目錄。大型影片、VRMA、縮圖與 motion JSON 仍保留為檔案，DB 只保存 metadata 與路徑。

狀態碼：

```text
status      0 待處理 / 1 轉檔中 / 2 已轉檔 / 3 轉檔失敗
status_vrma 0 不處理 / 1 待轉 / 2 轉檔中 / 3 完成 / 4 失敗
```

目前 M20.7 worker 只自動驗證既有 `pose_json` / `vrma` 登錄；GVHMR、圖片轉姿勢與手型偵測仍透過既有 Lab 頁面生成，再匯入 Pose Library。

## Rotational BVH Control Path (UniVRM PoC)

`scripts/pose_json_to_rotational_bvh_blender.py` 使用 Blender 4.5 原生 BVH importer/exporter，把 Pose JSON local quaternion 與 hips translation 輸出成 T-pose rotational BVH。Root 保留 6 channels，child bone 僅保留 3 個 rotation channels。

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe' `
  --background `
  --python scripts\pose_json_to_rotational_bvh_blender.py `
  -- `
  --reference-bvh local_assets\univrm_poc\univrm_reference.bvh `
  --pose-json local_assets\pose_db\corrected\20260629_015250_be281857_pose_191_corrected_pose.json `
  --output-bvh local_assets\univrm_poc\pose_191_rotational.bvh `
  --report-json local_assets\univrm_poc\pose_191_report.json
```

目前控制組與 item `#191` 驗證結果：官方 UniVRM reference 為 4007 frames；`#191` 輸出 20 bones / 732 frames；抽樣 frames 1、366、732 的 BVH channel-space 最大角度誤差為 `0.0` degrees，root translation 最大誤差為 `1.6789656483866224e-09` Blender units。

```powershell
python scratch\test_pose_json_to_rotational_bvh.py
```

`local_assets/univrm_poc/` 維持 ignored。這條管線是後續轉檔的 golden reference，尚不代表 VRMA 視覺品質已通過。下一階段先用 Unity 2022.3 LTS + UniVRM BVH Converter、Importer、Viewer 產生官方 VRMA，再於 `demo_vrma_vs_pose_json.html` 與目前 Python converter 比較。

## Active Character Pool

`character_pool.html` 可預覽 local-only VRM，並以「設為目前角色」將 `id`、`name`、`modelUrl` 保存到 `localStorage`。`mascot_runtime.html`、`demo.php`、Pose Training、Motion Capture 與 VRMA/Pose JSON 比較頁會共用該角色；模型失效時只重試 Alicia 一次。

第三方 VRM 固定存放於 ignored `local_assets/characters/`，不得加入 Git 或 release。每筆角色必須保存來源、作者與授權條件。目前本機池含 `maid_tianye`、`practice_07` 與 `cunning_fox`；三者皆禁止商用與再散布，實際修改及署名條件以各筆 metadata 為準。

Nanachi 轉檔 PoC 的來源為 [DimitriyArts / Nanachi | Made in abyss](https://sketchfab.com/3d-models/nanachi-made-in-abyss-081b710e909f4172af5b47ff7cba33e3)，模型頁標示可下載並採 CC Attribution（CC BY），使用時必須標註作者。此授權只涵蓋模型作者的作品；公開或商業發布前仍需另行確認《Made in Abyss》角色權利。

### Nanachi Blender VRM Add-on 轉檔 PoC

使用 Blender 4.5 LTS 與官方 Blender VRM Add-on，可由修復貼圖後的 immutable source 一次重建 T-Pose、VRM 1.0 humanoid、`happy`、Look At 與 Spring Bone。Blender 必須帶 `--python-exit-code 1`，否則 Python exception 仍可能回傳 process exit code 0。

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe' `
  --python-exit-code 1 `
  --background local_assets\characters\nanachi-source\nanachi_relinked.blend `
  --python scripts\build_nanachi_vrm.py -- `
  --output-blend local_assets\characters\nanachi-source\nanachi_vrm_source.blend `
  --output-vrm local_assets\characters\nanachi-source\nanachi_dimitriyarts.vrm `
  --report local_assets\characters\nanachi-source\conversion_report.json
```

輸入 `.blend`、輸出 `.blend/.vrm`、報告、VRoid Hub reference 與 QA screenshots 都保存在 ignored `local_assets/characters/`，不得加入 Git 或 release。來源模型採 CC BY 4.0，必須標註 `DimitriyArts`；此授權不授予《Made in Abyss》角色 IP 權利。

目前 `character_pool.html` 的 three-vrm 3.x viewer 已通過 VRM 1.0 neutral、walk、attack、`happy`、Look At、Spring Bone 與缺檔 fallback QA。legacy `VrmMascot` 仍使用 three-vrm 0.6.7，只能解析 VRM 0.x；VRM 1.0 active runtime 支援留待後續 three-vrm 3.x migration，不包含在本 PoC 的 `approved` 範圍。

## GVHMR to Reusable VRM Character Pipeline

已驗證的可重用角色管線：

```text
video -> GVHMR world-grounded motion -> Alicia pose JSON
-> normalized humanoid retarget -> VRM0/VRM1 basis conversion
-> target VRM character -> pose JSON/VRMA visual comparison
```

- 角色匯入與動作相容性是兩道獨立 gate。
- 套用動作前，先驗證來源與授權、neutral T-Pose、humanoid mapping、scale、facing、expressions、Look At、Spring Bone。
- 左右側一律保留 VRM humanoid 語意名稱，不得依畫面空間 X 座標交換。
- Alicia 的 VRM0-derived quaternion `[x, y, z, w]` 轉到目前 VRM1 target basis 時使用 `[-x, y, -z, w]`。
- 最小回歸命令：

```text
node scratch/test_vrma_retarget_math.mjs
node scratch/test_active_character_pages.mjs
node scratch/test_vrma_preview_guard.mjs
python scratch/test_nanachi_vrm.py
```

回歸後以 Alicia 與 active `nanachi_dimitriyarts` 作固定視覺比較：`demo.html?poseId=1` 停在 `5000 ms`，兩者皆面向正面、左右語意一致且肩膀不塌；`demo.html?poseId=2` 停在 `3000 ms`，肩膀不互疊、手不因基底錯誤擠進胸口、hips/feet 站姿一致。再以 `demo_vrma_vs_pose_json.html` 檢查 pose JSON/VRMA 同時間畫格與 browser warning/error。全域 Codex Skill `vrm-character-pipeline` 包含完整角色匯入、retarget、故障分類與 Embodied Avatar research workflow。

## API

### 基本用法

```javascript
const mascot = new VrmMascot(document.getElementById('container'));
await mascot.load('models/mascot.vrm');
```

### 狀態機 — dispatch（主要 API，與 LLM intent 對齊）

```javascript
// 支援直接傳入物件格式 (與 LLM 輸出意圖對接)
mascot.dispatch({ type: 'do',    name: 'wave' });
mascot.dispatch({ type: 'say',   text: '部署完成了！', emotion: 'joy', motion: 'wave' });
mascot.dispatch({ type: 'emote', name: 'happy', duration: 2000 });
mascot.dispatch({ type: 'lookAt', target: 'mouse' });
mascot.dispatch({ type: 'reset' });

// 也支援方法參數呼叫：
mascot.dispatch('talking', { text: '你好', emotion: 'joy', motion: 'wave' });
```

### 代理意圖對接 — Agent Bridge (Phase 4)

為方便對接 LLM 代理（如 OpenAI、Gemini、Claude），可以利用 `performIntent` API 發送抽象的高階意圖，系統會自動轉譯為預置動作序列：

```javascript
// 執行成功意圖 (使用預設文字、表情與動作)
mascot.performIntent('success');

// 執行思考意圖 (覆蓋文字)
mascot.performIntent({
  intent: 'thinking',
  text: '讓我想想，怎麼寫程式才最優美...'
});

// 意圖參數完全覆蓋 (Override)
mascot.performIntent({
  intent: 'success',
  text: '我們成功搞定 Agent Bridge 了！',
  emotion: 'fun',
  motion: 'dance_short'
});

// 未知意圖防錯自動 Fallback (自動降級為 explain 並輸出控制台 Warning 警告)
mascot.performIntent({
  intent: 'unknown_action_name',
  text: '這是一個未定義的意圖，但安全防護會將其降級並照常說明。'
});
```

### 行為佇列 — ActionQueue (Phase 3)

讓角色可以排程連續行為，例如：`看向滑鼠` -> `招手說話` -> `開心跳躍`：

```javascript
mascot.enqueue([
  { type: 'lookAt', target: 'mouse' },
  { type: 'wait', duration: 500 },
  {
    type: 'say',
    text: '羽山哥，動畫與排程佇列載入成功！',
    emotion: 'joy',
    motion: 'wave',
    timeout: 6000 // Timeout Guard 防護 (毫秒)
  },
  { type: 'do', name: 'happy', timeout: 3000 }
]);

// 中斷並清空佇列
mascot.clearQueue();
```

### 便捷 API

```javascript
mascot.state.do('wave');
mascot.state.say('你好');
mascot.state.emote('happy');
mascot.state.lookAt('mouse');
mascot.state.reset();
```

### 子系統直接存取

```javascript
mascot.motion.play('dance_short');   // MotionController
mascot.motion.playClip('victory');    // Short Motion Clips
mascot.setExpression('happy', { intensity: 0.8, duration: 1200 }); // Expression Layer
mascot.clearExpression();
mascot.act('success');          // Acting Policy: happy + victory + mouse gaze
mascot.motion.playCustom(animData, { loop: true }); // 播放自訂 JSON 動畫
mascot.expression.set('joy', 0.8);  // ExpressionController
mascot.lookAt.setTarget('none');     // LookAtController
mascot.resetCamera();                // 重置 3D 視角
```

### 語意姿勢綁定 — PoseDirector (Phase M1)

Agent Runtime 不直接碰骨架，改透過語意姿勢 API 交給 VRM 表現層：

```javascript
mascot.poseForState('running');              // presenting
mascot.poseForIntentResult('done', intent);  // wave
```

`updateIntentTrace()` 會把 tool trace 更新餵給 ActingBridge；再由 `ActingPolicy.js`、`PoseDirector.js` 與底層 controllers 決定實際表演：
`pending/thinking`、`running/presenting`、`done/success`、`blocked/warning`、`failed/error`。

MotionController 會在 VRM 載入後立即套用 Natural Pose；所有內建程序式動作都建立在這個自然站姿上，再疊加呼吸、展示、警告或揮手動作，避免回到模型 bind/rest pose 的 T-Pose。

M2 Idle Micro Motion 只強化待機層：idle 會疊加胸口/脊椎/重心分層呼吸、肩膀放鬆、前臂與手腕微擺；LookAt `none` 時會加小幅頭部 drift，目標注視時不啟用這個漂移。

M3 Short Motion Clips 把短動作集中在 `MotionClips.js`：`wave`、`victory`、`warning_nod`、`shake_head`、`dance_short`、`punch_short` 都是短、可預期、可恢復的 clip。`MotionController.play(name)` 會自動路由 clip name，`playClip(name)` 可直接播放；clip 結束後會回到 idle 並重套 Natural Pose，避免殘留骨骼偏移。

M4 Expression Layer 把語意表情集中在 `ExpressionProfiles.js`，目前提供 `neutral`、`happy`、`thinking`、`surprised`、`sad`、`angry`。Expression layer 只控制 VRM blendshape 權重與 blink 疊加，不寫骨架 rotation / position；因此可和 `MotionController.playClip('victory')` 這類短動作同時存在。

M5 Attention & Acting Policy 把演出決策集中在 `ActingPolicy.js`：`success -> happy + victory + mouse`、`running -> thinking + presenting + point`、`blocked -> angry + warning_nod + mouse`。這層只產生 policy result，實際執行仍交給 Expression / Motion / LookAt controllers，且不進 `contextDigest`。

M6 Conversation Acting Bridge 讓 `ActingBridge.js` 接收 tool trace 與 talking lifecycle 事件，依 priority 裁決目前 acting state，並只呼叫 `mascot.act(state)`；runtime 仍持續更新 trace，expression / clip / gaze / pose 的細節留在 `ActingPolicy.js`、`PoseDirector.js` 與底層 controllers。

M6.7 Motion Template Importer 提供獨立開發工具 `motion_template_lab.html`：載入 Alicia 與本機 `.vrma`，取樣第一幀或指定時間點的 upper-body humanoid rotation，匯出可貼回 Character Inspector 的 NaturalPose preset JSON。這個 lab 不進 production runtime、不改 Agent、不寫 `contextDigest`。

M6.7.5～M6.13 讓 `motion_template_lab.html` 從 importer 升級成 Alicia Motion Mine：

- Motion-first 採礦：先定義整支 VRMA 的主分類，再釘選值得保留的 moment。
- Description-first 資料：人工撰寫「動作描述 / 用途描述 / Agent 用途」，分類可留給後續 LLM 或規則分析。
- Text Mining Classifier：由文字描述產出 `motion_text_reclass_report.json`，不改原始資料。
- Pose Style Recipe Generator：由描述萃取 `pose_style_recipes.json` 與 `pose_style_recipe_report.md`。
- Semantic Motion Library：整理出 `semantic_motion_library.json`，目前有 10 組 semantic motion 種子。
- Semantic Motion Picker / Registry / Variant Selector：可從 intent/trigger 選出 semantic motion，再找 preferred variant。
- Semantic Motion Preview Bridge：只在 Lab 內安全預覽 variant 對應的 VRMA，不接正式 Acting runtime。

v0.1.2 Alicia Showcase Pack 把採礦資料接到公開展示層：

- `scratch/generate_showcase_pack.mjs` 會讀取 172 筆 `motion_profiles.json` 人工描述與 semantic registry。
- 輸出 `showcase_motion_pack.json`、`showcase_events.json` 與 `showcase_motion_pack_report.md`。
- `demo.php` 優先使用 `showcase_events.json` 作為 Director 事件來源，沒有 showcase pack 時才 fallback 到原本 semantic motion catalog。
- release build 會把精選 VRMA 複製到 `motions/showcase/`；未驗證來源會標為 `research_preview`，不當成 approved asset。

v0.1.3 修正 Showcase Demo 的空間感：

- `VrmMascot.getSceneContext()` / `addSceneObject()` / `removeSceneObject()` 讓外部展示物件可掛進 Alicia 原本的 Three.js scene。
- `demo.php` 的 toy room / props 會優先使用 shared scene，共用 camera、depth、lighting；overlay renderer 只保留作 fallback。
- demo 物件改成落在 Alicia 周圍與地面深度上，避免看起來像浮在畫面前方的 2D UI。

v0.1.4 強化近距離物件互動：

- 新增 `crouch_touch` 展示動作，低物件互動時 Alicia 會蹲下並伸手觸摸。
- ScenePropLayer 加入 touch recoil / contact flash，物件被碰到時會有短暫受力回饋。
- GazeDirector 會讓頭部追蹤目前互動物件；使用者移動滑鼠時短暫改看滑鼠，停止後回到物件。

v0.1.5 修正 `crouch_touch` 蹲姿辨識度：

- 將 hips 下沉幅度從小幅示意提高到可視蹲姿，並加大膝蓋彎曲與上身前傾。
- 延長蹲姿停留時間，讓使用者能清楚看到靠近、蹲下、碰觸、站回來的節奏。

v0.1.6 修正 demo 對白蓋掉互動動作：

- Showcase Director 改用 `dispatch('talking')` 播對白，不再用 `performIntent()` 的 preset motion。
- 對白只負責文字、表情與嘴型，身體動作由 `event.animation` 單獨控制，避免 `wave` / `warning` 覆蓋 `crouch_touch`。

v0.1.7 修正 `crouch_touch` 骨架折疊：

- 將深蹲改成安全半蹲伸手，保留靠近、下降、觸摸、站回來的節奏。
- 移除高風險的大角度腿部折疊；在沒有 IK / foot locking 前，腿部 rotation 只允許小幅輔助。
- 測試新增 `crouch_touch` 腿部角度上限，避免展示頁再次出現骨折感。

v0.1.8 修正走路滑步與 VRMA 播放時序：

- Antigravity 方向已接上 VRMA playback：`MotionController` 可載入 VRMA、retarget humanoid tracks，並用 `AnimationMixer` 播放。
- `AliciaStageWalker.moveTo()` 改成先 preload `walk_cycle`，等 `davinci2_walking.vrma` ready 後才開始位移。
- `runEvent()` 會 await walker travel duration，避免場景位移、對白、後續互動動作彼此蓋掉。
- demo 加入 TTS 開關；預設仍關閉，不影響既有展示。

v0.1.9 補強 Showcase smoke 驗證入口：

- `demo.php?noAuto=1` 或 `demo.php?manual=1` 會停用自動 Director，方便單獨測試 `AliciaStageWalker.moveTo()`、VRMA preload 與走路同步。
- 預設 `demo.php` 行為不變，仍會自動播放 showcase events。

v0.1.10 修正 Mixamo VRMA 腿部 retarget：

- `davinci2_walking.vrma` 的原始 track 使用 `mixamorigRightUpLeg`，但 VRMA humanoid map 使用 `mixamorig:RightUpLeg`；舊版對不上時 retargeted clip 會變成 0 tracks。
- `MotionController` 現在會用 normalized node alias 比對 VRMA bone map，讓 hips、upper/lower leg、foot tracks 能正確進入 retargeted clip。
- 新增 regression test，避免 Mixamo 冒號命名差異再次讓走路動畫只剩場景 root 位移。

v0.1.11 修正公開展示滑步觀感：

- 保留 VRMA retarget / preload 能力給 Motion Mine 與研究素材，但 `walk` / `walk_cycle` 在公開 showcase 中改走程序步態。
- 程序步態每幀套 Natural Pose，再疊加大腿、小腿、腳掌、hips 與手臂擺動，避免只移動 scene root 造成滑行感。
- `AliciaStageWalker.moveTo()` 不再為 `walk_cycle` 預載 raw Mixamo VRMA，避免 rest-pose / coordinate mismatch 讓公開展示走路變成扭曲骨架。
- 新增 regression test：`walk_cycle` 不啟動 VRMA mixer，且 upper/lower legs 與 feet 會隨時間改變。

v0.1.12 修正非走路 VRMA 腿部飛天：

- `retargetVrmaClip()` 預設只允許上半身 track 進入 runtime；hips / legs / feet 只在 `walk` / `run` / locomotion 類型保留。
- `punch_short`、`warning`、`wave`、`presenting` 等語意動作不再吃 raw VRMA 的下半身資料，避免拳頭或手勢動作把 Alicia 雙腳帶飛。
- 新增 regression test：同一份 Mixamo-like clip 在 `walk_cycle` 可保留腿部 track，在 `punch_short` 必須濾掉 hips / legs / feet。

v0.1.13 修正公開 showcase raw VRMA 直播放殘留：

- 核心語意動作 `idle / think / presenting / warning / wave / victory / warning_nod / shake_head / dance_short / punch_short` 不再從 `getVrmaUrlForName()` 解析 raw VRMA，統一走程序 pose / MotionClips。
- `demo.php` 的 `playCustomAnimation()` 移除 `vrmaMap` 直播放，`kick_forward / crouch_touch / shy_wave / point_right` 等 showcase 動作改走本地安全 custom animation。
- raw VRMA 保留在 Motion Mine / Lab / Preview Bridge 當素材來源，不再直接接正式 showcase runtime，避免手臂轉到背後或腳部偶發飛起。

v0.1.14 修正行走面向與短距離滑步：

- `AliciaStageWalker.moveTo()` 新增 `faceWorld` 選項，Director 會把目前互動物件的 world position 傳入，讓 Alicia 移動時朝向目標物件。
- 場景 root 旋轉改用 shortest-angle interpolation，避免轉身走遠路或背對目標。
- 3D 場景下改以實際 `distance3d` 判斷是否啟動 `walk_cycle`，短距離但可見的 root 位移也會播放步態，不再只是平移。

v0.1.15 修正倒退走：

- `facingRotationFor()` 改用完整目標向量 `rootBaseRotationY + atan2(dx, dz)`，處理目標在角色後方時的 180 度轉向。
- 移動旋轉仍走 shortest-angle interpolation，讓 Alicia 正面朝移動/互動物件方向接近，不再背面倒退走。
- 3D walk 啟動門檻再降到 `distance3d > 0.006`，降低短距離可見位移但腳不動的機率。

v0.1.16 修正起步背對滑行：

- `animateSceneRoot()` 在 walking 模式下拆成轉身與位移兩個進度：前段先快速轉向，主要 root 位移延後到轉身後開始。
- 走路 rotation 在前 32% duration 完成，position 在 18% duration 後才開始主要前進，避免剛起步看起來仍在倒退滑行。

目前資料集狀態：

| 項目 | 數量 |
|------|------|
| git 內實體 VRMA binary | 0 |
| 本機 demo VRMA（可選還原） | 11 |
| motion profile 覆蓋的 VRMA 名稱 | 172 |
| motion profiles | 172 |
| 已有人類描述 profiles | 172 |
| mining log entries | 173 |
| pose style recipes | 10 |
| semantic motions | 10 |

VRMA binary 維持 local mining only，目前 git 內只保留 manifest 與衍生描述資料；若要重新預覽樣本，需依 `examples/m6_7_vrma_samples/SOURCES.md` 與 `docs/local-vrma-setup.md` 重新取回來源檔並再次確認授權。

資料位置：

```text
examples/m6_7_vrma_samples/
  SOURCES.md                       # VRMA 來源與授權狀態總表
  README.md                        # local-only demo sample 來源
  external/**/source_manifest.json # 外部礦區批次 manifest
  review/
    motion_profiles.json           # 172 筆人工描述與主分類
    mining_log.json                 # 採礦紀錄
    motion_text_reclass_report.json
    pose_style_recipes.json
    pose_style_recipe_report.md
    semantic_motion_library.json
    semantic_motion_library_report.md
    semantic_motion_registry.json
    semantic_motion_registry_report.md
```

Base pose preset 會依模型載入：

- `models/mascot.vrm` -> `motions/poses/alicia_solid.json`
- 未知或上傳模型 -> `motions/poses/default.json`
- Character Inspector 的本機設定只在有 localStorage preset 時覆蓋模型預設。

## 可用動作

| 名稱 | 說明 | 持續時間 |
|------|------|---------|
| `idle` | 呼吸微動（預設） | 持續 |
| `wave` | 右手短揮手 clip | 1.2s |
| `victory` | 短勝利 YA clip | 1.0s |
| `warning_nod` | 警示點頭 clip | 0.9s |
| `shake_head` | 否定式上身搖動 clip | 0.8s |
| `dance_short` | 短舞彩蛋 clip | 1.6s |
| `punch_short` | 輕吐槽短拳 clip | 0.7s |
| `think` | 托下巴沉思（已修正方向） | 3.0s |
| `happy` | 雙手舉高跳躍（已修正方向） | 2.0s |
| `presenting` | 伸手介紹面板 | 3.2s |
| `warning` | 警示姿勢 | 2.4s |
| `custom_animation` / `custom` | 播放自訂 JSON 動作 | 視動畫檔而定 |

## 可用表情

| 名稱 | VRM Preset |
|------|-----------|
| `happy` / `joy` | joy |
| `thinking` | fun + sorrow |
| `surprised` | fun |
| `sad` / `sorrow` | sorrow |
| `angry` | angry |
| `fun` | fun |

## 升級策略

VRM 版本相關 API 集中在 `VrmMascot.js` 的 `_vrm*` helper：

| Helper | 0.6.7 | 3.x (Phase 2) |
|--------|-------|---------------|
| `_vrmFromGltf()` | `VRM.from(gltf)` | `VRMLoaderPlugin` |
| `_getBlendShapeProxy()` | `blendShapeProxy` | `expressionManager` |
| `_getBoneNode()` | `getBoneNode()` | `getNormalizedBoneNode()` |
| `_vrmUpdate()` | `vrm.update(dt)` | `vrm.update(dt)` |
| `_vrmDispose()` | `VRMUtils.deepDispose()` | `VRMUtils.deepDispose()` |

升級時只改這 5 個 method，其餘模組不動。

## 與 my_yolo_train_tool 的關係

本專案已獨立在 `D:\mytools\my_vrm_mascot`，不再放在 `my_yolo_train_tool` 子目錄內。兩邊可以各自開發、測試與提交。

| 專案 | 責任 | 技術 |
|------|------|------|
| `my_yolo_train_tool` | 影片→骨架→motion draft | YOLO / Python |
| `my_vrm_mascot` | 可互動吉祥物 runtime | Three.js / ES Module |

兩者完全獨立運作。未來動作管線：
```
影片 → YOLO Pose → pose_record.json → pose_vrm_mapper → 手修 → .vrma → D:\mytools\my_vrm_mascot
```

## 作者

羽山 (https://3wa.tw)
