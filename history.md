# My VRM Mascot — 開發歷程

## 2026-12-24

### 20 位旅客進駐烏日站

- `scripts/life-wuri/station_pose.mjs` 驅動原生 52 骨的候車、坐姿和行走，保留四套穿搭。搭配相鄰 3wa_ride-wuri-life 的 `python -X utf8 -B scripts/build_wuri_life.py --zip`，建立 output/life-wuri/station/index.html 及 output/life-wuri/wuri-station-20.zip。
- Chrome 本機驗證臺鐵烏日站與另設的高鐵台中站 P2 示意區，點人跟拍、換裝、暫停定位、手機寬度與缺檔後重試皆通過。Ride 四站試跑以本機 E8 和測試平面驗證近載遠隱。未轉接 LIFE-TC 的 19 骨動作，未驗實地位置或實體手機，未推送或部署。

### 小禾的 2mv 首跑與烏日旅客試衣間

- 小禾彩色正、左、背面送本機 Hunyuan3D-2mv，RTX 5060 Ti 以 seed 42 完成 88.6 秒推理。輸出 output/life-wuri/2mv-01/index.html，GLB 147,104 面、單一封閉表面。近看中間手指相黏、嘴形較淡，保留原始展掌 VRM。
- [日常旅客](scripts/life-wuri/README.md) 另外製作 20 人、4 套各自建模的衣裝，新增 output/life-wuri/cast/index.html。80 份模型經 glTF Validator 零錯誤、零警告，Three VRM 逐檔載入確認 52 骨及 30 指骨，各人四套骨架一致。60 張 2304 × 2304 三視圖的 80 處手掌輪廓檢查通過。Chrome 離線切換全部穿搭、鍵盤與觸控模擬、故障回復及下載核對通過。交付 wuri-20-wardrobe.zip 與 wuri-20-views.zip。
- 20 人未批次跑 2mv、未轉接 19 骨或實測站區動作。未測實體手機，未 commit、push 或部署。

### 烏日候車旅客小禾・展掌 T-pose

- 依 [scripts/life-wuri](scripts/life-wuri/README.md) 建立原創成人小禾，產物留在本機 output/life-wuri。具 52 根人形骨、30 根指骨，雙手展開、掌心朝前。另附離線旋轉檢視器，以及彩色和灰模各三張 2304 × 2304 透明正交圖。側面臉朝左，供 2mv 選用。
- VRM 與三視圖檢查器通過，glTF Validator 0 錯誤、0 警告，VRM 擴充另由專案檢查器及 three-vrm 載入。桌機五鏡位、手機模擬、拖曳復位和離線載入通過。正、背面各掌的弧線抽測均可分辨五指。尚未送 2mv、未驗動作、未置換 LIFE 原模型、未提交或推送。

## 2026-12-22

### 大閔家的日常 · EP05、EP08、EP03

- 收錄[三集 1080p 原片、兩版 720p 連播與分鏡](docs/comic-cast/QComedy/README.md)，播放順序為《最後一顆貢丸》、《阿寶的 AI 修圖》、《爸爸，簽個名》。[重拍流程](scripts/q-comedy/README.md)包含動作、合成台詞、配樂、音效與章節製作。
- 兩版連播均為 100 秒、2,400 格，章節從第 0、40、70 秒開始。分享版經兩次編碼，保留原版 AAC 音軌，詳見[驗收資料](docs/comic-cast/QComedy/qa/series-verified.json)。

### 誰還沒睡？與魏小姐的殺氣 · Q 版

- 收錄[兩支家庭喜劇](docs/comic-cast/QComedy/README.md)的 1080p 和 720p 影片、封面、分鏡與[重拍腳本](scripts/q-comedy/README.md)。臥室戲用大閔的牙齒照亮棉被，客廳戲接續《午夜轉椅》的笑點。
- 兩片分別為 25 秒（600 格）和 30 秒（720 格）。四個檔案皆完整解碼，同片兩種解析度的 AAC 封包一致。[驗收資料](docs/comic-cast/QComedy/qa/verified.json)保留影片與七個 Q 版模型的雜湊。

### 灰階五人組 · 大閔一家＋阿寶

- 收錄[寬版與方形版](docs/comic-cast/GrayFamilyQ/README.md)、分鏡、[重拍腳本](scripts/gray-family-q/README.md)及驗收資料。五個特寫依序是二世、大閔、二世之一、阿寶與魏小姐。
- 兩版均為 386 格。沿用前作的 AAC 音軌，已核對開場五人位移、第 113 格硬切及四次疊化。

### 午夜轉椅 · Q 版

- 收錄[《午夜轉椅》](docs/comic-cast/MidnightSwivelQ/README.md)的 1080p 和 720p 成片、分鏡與[重拍腳本](scripts/well-night/README.md)。使用四格阿寶、魏小姐與大閔，將井景攝影機畫面投到客廳電視上，讓角色穿過螢幕交換位置。
- 兩版完整解碼通過，各 768 格、32 秒，立體聲 AAC 封包一致。[驗收資料](docs/comic-cast/MidnightSwivelQ/qa/verified.json)附模型與影片雜湊。

### 四格 Q 版 · 阿寶側辮與魏小姐鮑伯頭

- [阿寶](models/abao.vrm)的側辮、橘髮圈、辮尾共用三節點彈簧鏈，肩膀承托辮身，髮根跟頭轉。[魏小姐](models/mswei.vrm)分出瀏海、側分髮流、左右鮑伯和後腦髮尾。兩人各五組彈簧，以漸層權重銜接固定髮根，搭配頭、胸球形碰撞體和零重力。
- 工房和試鏡保留兩人的模型參數。以 ±60° 轉頭、跳躍落地及快速甩頭測試，60 Hz 與一拍二抽格在動作停止後都能於 200 ms 內收回各自峰值的 10% 以下。阿寶側髮阻尼調至 0.19 後，一拍二轉頭從 267 ms 縮至 133 ms。
- [製作、驗收與重跑指令](scripts/hayama/Q-Springs.md)涵蓋模型生成、動作量測、前後視角影片及 Blender 重開驗證。測試輸出放在本機 `output/q-springs/`。

### 灰階五人組 · Q 版

- 收錄[五人短片](docs/comic-cast/GrayFiveQ/README.md)的寬版、方形版與重拍腳本。沿用小黑、大閔、正偉、羽山及魏小姐的 Q 版 VRM、站姿和配件，為特寫另做表情與灰階光影。
- 兩版皆為 386 格，原音軌一致。從成片核對五人的開場位移、硬切和四次疊化，完整結果見短片目錄。

### 集齊十人長身版與《魏小姐 1v9・天台再戰》

- 收錄[羽山、大閔、小閔、小黑、正偉、二世、二世之一](docs/tall-cast-v1/README.md)的 V1 模型、可攜 Blender 母檔、15 個 VRMA 與離線展示台。十人合照可切換 Q 版對照，原圖鑑及工房選角維持原樣。
- [天台再戰](docs/mswei/Rematch/README.md) 以十份長身版 VRM 和站姿演出。收錄 60 秒、30 fps 的 1080p 和 720p 成片，附攻防編排、鏡頭及配樂重拍腳本。31 個接觸點和 3 次閃避前後共取樣 408 格。1080p 收錄版從同一批影格重新編碼，保留原音軌。

### 收錄魏小姐長身版 V1

- [魏小姐的離線展示台](docs/mswei/Greeting/README.md) 支援淺笑、開懷、正經、左右眨眼和髮尾物理。附 VRM 1.0、Blender 母檔、三段動作與 9 秒致意影片。保留舊工房和圖鑑版本。
- 從模型重建的展示台與三個 VRMA 均和驗收檔的 SHA-256 一致。Blender 5.3.1 重匯確認 52 根人形骨與 5 條髮鏈。致意動作的 241 個樣本中，17 組指定部位未測得穿插。

### 收錄阿寶 V2.1 與小咪 V10

- [阿寶 V2.1](docs/abao/Greeting/README.md) 只調整合嘴微笑的貼圖位置。同鏡位特寫中唇線下移 8 像素，大笑與各種眼神保持一致。另收錄三個骨架動作、8 秒招手影片與側辮碰撞取樣。
- [小咪 V10](docs/xiaomi/Pawstep/V10/README.md) 沿用 V9 骨架、編舞和配樂，保留可選表情、特寫及同步眨眼。兩位角色都提供 VRM 1.0、可編輯 Blender 原檔、離線舞台、影片、重建腳本與驗收資料。保留先前版本，工房和圖鑑未切換。
- 重建的兩個 HTML 與三個阿寶 VRMA 均與驗收檔的 SHA-256 相同。重錄的兩支影片完整解碼，視訊有細微渲染差異，收錄原驗收影片。Blender 5.3.1 重匯時有 VRM0 相容欄位重複警告，兩份 VRM 1.0 的人形骨均為 52 根且映射唯一。

## 2026-12-21

### 阿寶 V2 與小咪 V10 · 臉部表情與眨眼

- 在本機 `output/abao-tall-v2/` 收窄阿寶的頸部，保留臉型與肩寬，重排下巴陰影和鎖骨貼圖。離線展示頁可組合 8 種眼神與嘴型，另有自然眨眼。重新輸出 8 秒招手短片與 241 次動態相交檢查。
- 在本機 `output/xiaomi-v10/` 保留 V9 的骨架、蒙皮與髮絲物理。《小咪的貓步》新增特寫、12 種眼神與嘴型組合及自動眨眼，另錄含表情的 16 秒配樂影片。兩版均通過 Blender 5.3.1 重匯與 Chrome 離線操作，未替換工房或已收錄的舊檔。
- 將[頸部修形與表情實測](skills/tall-vrm-from-art/references/rig.md#表情與眨眼)補入技能。小咪的眼部和瀏海原先共用材質，眨眼時重複位移又回到張眼。改用獨立材質，核對兩個貼圖通道與畫面差異。VRM 內含表情綁定，自動眨眼由舞台計時，既有 VRMA 維持純骨架軌。

### 長身版製作技能與阿寶 V1

- 新增[長身版製作流程](skills/tall-vrm-from-art/SKILL.md)，附三視圖與 2mv 輸入核對、VRM 人形骨與髮鏈檢查，以及從小咪 V9 母檔擷取雙手並接合前臂的工具。
- 在本機 `output/abao-tall-v1/` 試作阿寶。從正、左、背空手展臂稿產生新白模，重做側辮、耳朵、掌型和右髖腰包。固定笑臉，地圖與鉛筆留給持物演出。此目錄為本機輸出，未替換工房角色。
- Blender 5.3.1 重匯 VRM 1.0，52 根人形骨含 30 根指骨，另有 8 個側辮節點與 5 顆碰撞球。離線舞台驗證站姿、展臂、張掌、招手。招手取樣 241 次，同幀開關物理的辮尾最大差 11.66 mm，八組指定部位未測到相交。近看後腦與捲袖仍有投影紋理拉伸。

### 小咪長身版 V9 與《小咪的貓步》

- 獨立收錄[小咪 V9、Blender 原檔及三組 VRMA](docs/xiaomi/Pawstep/README.md)。修整拇指、耳周、臉頸交界與馬尾接縫，馬尾和兩側捲髮共用五組彈簧骨。工房選角與 Q 版維持原樣。
- 附 16 秒配樂舞蹈、離線互動舞台、編舞與運鏡原始碼。以 Blender 5.3.1 確認貼圖內嵌，三組動作均通過 52 根人形骨與 30 根手指骨檢查，Chrome 離線實測髮絲開關、慢放、定位和重播。

### 從 VRM 站姿拍成短片

- 新增 [角色動畫](skills/vrm-character-animation/SKILL.md)、[多人攻防](skills/vrm-action-choreography/SKILL.md) 與 [動畫導演](skills/vrm-animation-director/SKILL.md)。共用同一套本機預覽和編碼工具，附跨欄、格擋反擊與原創配樂範例。原角色與影片保持獨立。
- 在乾淨副本安裝鎖定的套件，Chrome 離線載入十組 Q 版 VRM 與 VRMA。`--verify all` 量得小咪支撐期兩腳前後漂移皆小於 9 mm，亂序取樣一致。魏小姐右拳對大閔左格擋首碰間距約 0.915 m，錯開 Z 軸時沒有共同投影。
- [範例指令](skills/vrm-animation-director/references/render.md) 產出兩支四秒的 1280×720、30 fps 有聲 MP4，逐支核對 120 幀、AAC 音軌與完整解碼並抽格檢視。另用自訂場景驗證小咪持平板跳舞與揮手，以及輸出檔同名、缺角色、音軌過短時拒絕交付。

### 十人 Q 版與長身版圖鑑

- [雙版圖鑑](docs/comic-cast/README.md) 新增 8 位 Q 版和 10 位長身版，沿用阿寶持圖版與小咪靈感平板版。保留獨立的 VRM、VRMA、GLB、可編輯母檔、展示場景與離線預覽。
- 羽山用 Hunyuan3D-2mv 正、側、背展臂稿改善側面厚度。長身版依合照及小咪設定重做比例和衣髮，修正阿寶領口、鞋子及小咪平板握持。
- Blender 5.3.1 重匯 36 個新 VRM，檢查每個角色的 51 根人形骨、30 根指骨、眨眼、開口與彈簧鏈。Chrome 離線載入 20 頁，手機僅驗證模擬畫面。

### 小咪的靈感平板與《Pocket Spark》

- [模型與舞蹈](docs/xiaomi/README.md) 從灰階展臂稿做出空手母檔，再讓左手握平板、右手比 YA。站姿、招呼和舞蹈各有獨立 VRMA。舞蹈版調整馬尾、鬢髮和衣襬的彈簧，保留原工房角色。
- 收錄可編輯的 Blender 場景、GLB、影片與兩個單檔離線預覽。16 秒舞步配合 120 BPM 原創配樂，包含踏步、抬膝、轉圈和跳躍。
- 三個 VRM 和三組動作配對通過骨架、指骨、表情及彈簧檢查。以本機 Chrome 離線測試站姿、播放、配樂和拖曳，並完整解碼三支影片。行動版只測模擬尺寸。

## 2026-12-20

### 阿寶持圖版 v8 與 Q 版角色製作技能

- [原稿、模型與驗收](docs/abao/README.md) 保留灰階展臂幾何稿與彩色稿。從空手母檔分指、加彈簧骨，再由手骨帶動摺圖和鉛筆。修細兩手拇指、柔化頸部接縫，腰包往角色右前側凸出，褲子門襟改為雙縫線。辮尾避開 T-pose 肩部。
- 新增獨立的 `models/abao-map-v8.vrm`、配套 VRMA、可編輯 Blender 檔、固定 GLB、360° 影片與離線預覽。保留工房原有阿寶兩種身形和試鏡行為。
- [chibi-vrm-from-art](skills/chibi-vrm-from-art/SKILL.md) 包含角色建模、持物排姿和 VRM／VRMA 配對檢查。Blender 5.3.1 重匯 VRM 後驗證 51 根人形骨、30 根指骨、10 條彈簧鏈與兩個表情。重開場景比對六個網格，握持物與身體交叉為零。Chrome 離線驗證站姿與近看，未測實體手機。

### 小咪 Q 版調整為 3.1 頭身

- 維持 159/170 場景身高，從 2.62 頭身改為 3.1 頭身。胯和膝的高度移至身高的 39% 和 20%，短褲至襪口的距離由 13.2% 增至 17.4%。收窄身體、降低待機手臂角度，保留落肩與袖口堆褶。髮箍、眼鏡及馬尾隨頭部等比縮放。[同鏡位對照](docs/xiaomi/q-proportions.png)
- 腿長改變後，舊試鏡設定在全速跑步時鞋底未接地。以 standardRun 一個循環取 450 個樣本，重設小咪 Q 版接地高度為身高的 7%，按接地時鞋底的平均移速把每秒步幅校正為身高的 2.03 倍。重測有 46% 的樣本接地。
- Chrome 完成 5 秒試鏡，301 幀腿部與小熊抽驗、24 個 Q 版平板握姿、31 個 Python 測試與 11 組 JS 測試通過。兩版 glTF Validator 零錯誤、零警告，六頭身 VRM 重建與原檔一致。

### 四格角色工房第十位「小咪」

- 合併 `xiaomi-avatar` 的角色設定 `fdf68e6`。分支未附設定圖，依文字與色票新建 [Q 版與六頭身版](docs/xiaomi/vrm-preview.png)。兩版採 159/170 場景身高，`python scripts/hayama/build.py --actor xiaomi` 重建 Q 版，加 `--style tall` 重建長身版。
- 黑髮箍貼著頭部弧線，兩端有固定扣、白內耳和銀色貓掌鏈。白外套加寬肩袖與下襬，袖口收褶，左臂繡有 3wa 字樣。馬尾、小熊分別由彈性骨帶動，左腿加碰撞體。長身版保留呼吸與抬臂衣料變形。
- `comic_studio.html?actor=xiaomi` 可切換兩版，預設開口笑，支援笑眼、驚訝、眨眼與五母音。「拿平板」只在工房掛上道具，未寫入 VRM 或存檔。`audition.html?actor=xiaomi&style=tall` 可直接試跑長身版。
- 31 個 Python 測試、11 組 JS 測試通過，十位角色共 20 個模型重建後逐位元組一致。兩版 glTF Validator 均為 0 錯誤、0 警告，VRM 擴充另以 three-vrm 實載。Chrome 兩版均跑完 5 秒、3 公尺的試鏡，各取 301 幀檢查腿部和短褲頂點，未穿入小熊近似碰撞面。另測平板握姿、分版儲存及長身版 404 後切回 Q 版。這些檢查只涵蓋指定動作和取樣範圍。

## 2026-12-18

### 菲特 FIT 白色連身服 VRM 與工房雙造型

- `comic_studio.html?actor=feite&outfit=white` 載入 `models/feite-white.vrm`，同一角色的服裝按鈕切換設定稿、表情與下載。原網址 `?actor=feite` 和 `loadFeite()` 保留深藍制服，舊片不用改參數。正式白服以四視圖定頭身與手臂，另建綠眼罩、單天線、藍色 FIT 領巾與側結、素袖、雙藍腳環及單條白尖橘尾。另有左右眨眼和高光上移的開心表情。
- `python scripts/feite/make.py --style white` 建立白服，省略參數重建深藍版。兩者重建 SHA256 與工房成品一致，已測禁止直接輸出到 models。白服 19 根人形骨、54 個網格、260,788 個三角形。兩個檔案的 glTF Validator 均為 0 錯誤、0 警告，VRM 擴充以 three-vrm 實載及 `scratch/test_feite_outfits.py` 檢查。角色相關 30 個 Python 測試、11 組 JS 測試及雙版握力路徑檢查通過。
- 短臂沿用深藍握姿會讓直桿穿進臉頰，白版手腕向前轉 0.30 弧度修正。本機 Chrome 執行 `node output/feite-white/qa-clearance.cjs white 60 6`，揮手 361 幀、左右握柄和站立各 61 幀、T 姿勢 1 幀，受檢組合未相交。兩側握柄到臉頰最近 26.8 mm，揮手掌到臉頰最近 99.4 mm。這是指定部位與時間的蒙皮三角面抽樣，未涵蓋任意外部動作。
- Chrome 桌面及 390px 窄螢幕驗證角色、服裝、表情、鏡位、握力、暫停和兩套下載內容。模擬白服 404 可切回深藍，無效服裝參數回到深藍。對照圖與白服四視圖分別為本機 `output/feite-white/compare.png`、`output/feite-white/four-views.png`。白衣版 VRM、正式九圖、提示詞、工房、重建程式與測試一併納入 main，兩版模型重建雜湊與工房檔案一致。

### 菲特 FIT 正式設計稿與情境提示詞

- 依 UI 提供的四視圖與八張情境圖更新 `docs/feite/avatar_prompt.md`，正式造型採白色連身服、素白袖口、兩道藍腳環、FIT 領巾、綠色透鏡與單天線。九張圖複製至 `docs/feite/official/` 內的英文檔名，已比對來源 SHA256。色票為四視圖取樣、尺寸為像素估讀，3D 材質屬製作建議。舊稿完整保留於 `avatar_prompt-navy.md`，現有工房 VRM 與重建腳本的造型未改。
- 本機 `output/feite-prompts/FIT.html` 內嵌九圖，可切換八個情境、四視圖與 3D 公仔的中英文提示。該目錄下 `node pack.cjs` 從 Markdown 重包，`node check.cjs` 測試。Chrome 以本機檔開啟，20 種提示組合皆可切換，無外部請求，檢查了桌面、390px 窄螢幕、放大和負面提示切換。

### 準線吉祥物菲特加入工房

- `comic_studio.html?actor=feite` 及角色選單第十位載入 `models/feite.vrm`，沿用驗收的揮手、左右握柄、握力與表情，提供特寫、暫停與模型下載。單一吉祥物比例獨立於九位人形角色的 Q／長身造型、儲存與 VRMA 試鏡。設定稿、三張原圖在 `docs/feite/`，新版重建與握柄檢查在 `scripts/feite/`，原腳本保留。
- 從 Git 索引匯出另一路徑後，重建 12,138,388 bytes，SHA256 與驗收檔、工房檔相同。雙手握柄最小半徑 20.104 mm，glTF Validator 0 錯誤、0 警告。Chrome 實測正偉長身切到菲特，再切回羽山，驗證三張圖、表情、揮手、握柄、暫停、手機寬度與缺檔提示。原 28 個 Python 測試與 11 組 Node 測試通過。未部署網站。

### 菲特制服與握柄試模

- 回讀確認兩分支都在 GitHub main 的 `6de7fc3`。下列新版另外保留於本機，尚未提交或加入工房。依使用者提供的三張參考圖更新 `docs/feite/avatar_prompt.md` 與中英提示，分開張眼微笑和彎眼大笑，補上海軍藍寬鬆制服、FIT 三角領片、三道袖褲口條紋與四指併掌、側拇指。三張原圖置於同目錄，未覆蓋小咪的建模腳本。
- `output/feite-studio/` 含本機建模原始碼、`feite.vrm`、可用瀏覽器直接開的 `feite.html`、`compare.png` 及 8 秒無聲 `feite-demo.mp4`。用 `python make.py` 和 `node pack.cjs` 依序重建模型與互動頁。頁面內嵌 VRM，執行時需連線載入 jsDelivr 模組。握柄是試鏡用道具，左右手腕各設 GripSocket 節點，手型用各手四段自訂表情插值。
- 調整揮手的手肘角度、手腕旋轉和掌緣。Chrome 測 6 秒共 361 個姿勢，軀幹與手臂實際骨架矩陣套用至揮手側併掌、拇指、袖口與衣袖，頂點與臉殼比對無穿入。雙手各取 61 個不同握力檢查半徑 18.5 mm 握柄，三角形不穿柄。此檢查限本動作和道具尺寸。Chrome 單檔測試涵蓋表情、左右手握力與窄螢幕。glTF 結構檢查無錯誤、無警告，VRM 擴充另以 three-vrm 實載，試片共 240 幀並完成解碼與抽看。

### 角色參考圖與菲特建模資料合併

- 主線由 `de2b37f` 快轉至 `codex/zhengwei-camera` 的 `a27c5da`，再合併 `feite-avatar` 的 `a7080dc`。兩張九人 WebP 均能解碼，菲特分支包含設定稿與兩支 Python 腳本，未附文件引用的兩張圖或模型。原有 18 份 VRM 和工房入口未變。
- 乾淨匯出副本通過 28 項 Python 測試與 10 支 Node 測試。僅在暫存副本替換兩支腳本內的 Linux 固定輸出入路徑，用 Blender 5.3 背景模式匯出 GLB 並封裝 VRM，確認 19 個人形骨骼映射和 57 個網格。Chrome 以 three-vrm 載入並檢視靜態模型。試模僅供造型比對，未加入工房或部署。

## 2026-12-17

### 《富哥吃烤烤》漢口路石頭火鍋

- 本機成片 `output/hayama/fuge-bbq/fuge-bbq.mp4`，同目錄有播放器 `index.html`、四人封面 `fuge-bbq.png` 與成片分鏡 `storyboard.png`。用既有四位 Q 版 VRM 在 Three.js 拍攝，參照提供的照片搭建 108 桌木紋卡座。正偉對羽山、小黑對小閔，桌上並排嵌入圓烤網和火鍋。正偉翻肉、小黑兩度點五盤生魚片、小閔堆熟食碟，羽山伸筷子夾走最後一塊牛排。
- 從 `W:/var/www/html/demo/htm/game/campfire/assets/beef-albedo.jpg` 讀入牛肉紋理，與本機副本 SHA-256 一致。牛排輪廓參考 campfire 的 meat-variants.js。W 槽、原角色模型均未修改。四位角色共用 Edge TTS 台灣華語 YunJhe 聲線，以語速和音高區分。11 句配音對應 472 幀有聲嘴型，核對角色與時段無誤。配樂、烤肉聲、點餐鈴、咬下和碰盤聲為本次合成。
- 錄影寶逐格編碼 H.264 1600×900、30 fps、900 幀，AAC 48 kHz 雙聲道，影音各 30 秒。FFmpeg 完整解碼通過，抽看 12 格、試聽混音及封裝後音軌，成片 -16.9 LUFS。Chrome 無頭測試從本機 HTTP 播放器播至結尾，900 幀、掉 0 幀。製作檔和成品留在 Git 忽略的 output，未推送或部署。

### 正偉試拍合併至 main

- 依指示將 GitHub main 從 `8647724` 快轉至已測試的 `de2b37f`。回讀遠端並同步本機 main，確認兩者及 origin/main 提交一致。兩份正偉 VRM、試拍動作與工房入口的 Git 物件均與本機相符，main 共 18 份 VRM。保留原開發分支與本機未提交檔案，未另行部署。

### 正偉兩版模型與試拍動作推送

- 從已合併前八位的 main（`8647724`）建立 `codex/zhengwei-camera`，提交 `de2b37f` 並推至 origin。回讀遠端分支，確認與測過的樹狀物件一致，兩份正偉 VRM、試拍腳本及工房入口的 Git 物件與本機相符。該分支共 18 份模型，當下尚未合併至 main。
- 從暫存區匯出乾淨副本，28 項 Python 測試與 10 支 Node 測試通過。兩份重建模型 SHA-256 與提交檔一致，glTF 驗證無錯誤及警告。Chrome 實測兩種比例試拍和中途切換，預覽影片與圖片留本機。

### 正偉七頭身相機試拍

- 工房「站立手持」開放七頭身「試拍」。依長身版的臂長調整托鏡、雙肘、前臂扭轉與手指，先向前舉機，再將取景窗拉回左眼。背帶兩端跟機身移動，肩部固定，腰側向上滑。動作在工房播放，兩份 VRM 的 SHA-256 都未變。
- 預設身形取樣 150 幀，取景窗中心與眼睛高度差小於 0.0004 H，機身與鼻尖、撥盤與帽簷均保有間距。檢查正常結束與中斷後的相機網格都恢復原位置。Chrome 實測兩版試拍、換角、改揮手與中途卸下。28 項 Python 測試、10 支 Node 測試通過，含兩版握把、快門、取景窗與背帶接合檢查。
- 成片 `output/hayama/zhengwei/tall-camera.mp4` 與分解圖 `tall-camera.png`。雙鏡位含合成快門聲，H.264 1600×900、30 fps、150 幀，影片與 AAC 各 5 秒。FFmpeg 完整解碼、抽幀、快門試聽及 Chrome 回放至結尾，該次無頭回放掉 1 幀。預覽媒體僅保留於本機。

### 正偉 Q 版收瘦與相機試拍

- 身寬係數從 .92 收至 .85，袖口及前臂圍度減約 7–9%，到手掌前恢復原尺寸。保留原臉型、頭身及相機尺寸。Q 版重建結果可重現，長身版另建後與先前的 SHA-256 一致。
- Q 版選「站立手持」可按「試拍」。雙手托機、取景、按快門、放下微笑後回到站姿。兩臂使用逆向運動學，機身與背帶由工房驅動，未把動作烘入 VRM。Chrome 測試正常播放、改手勢、切換動作、卸下與重新選角。預設身形跑步 150 幀的手及褲管取樣均未進入相機機身和鏡頭各零件包圍盒。
- `output/hayama/zhengwei/q-compare.png` 為收瘦對照，`q-camera.png` 為分解圖，`q-camera.mp4` 為 5 秒雙鏡位試拍，含合成快門聲。實測 1600×900、30 fps、150 幀，影片與 AAC 各 5 秒，完整解碼、抽幀、試聽快門與 Chrome 回放至結尾。另更新角色圖、Q 版多視圖、並排跑步試鏡。27 項 Python 測試及 10 支 Node 測試通過，兩版 glTF 驗證均無錯誤或警告。

### 四格角色工房第九位「正偉」

- 依原彩稿與 `docs/art/comic-cast-v1/prompts/zhengwei/` 製作綠色棒球帽、方下顎、磚紅胸袋外衫及斜背相機。170 公分、74 公斤為造型設定，場景高度沿用羽山的基準。Q 版 2.70 頭身、長身版 7 頭身。兩份 VRM 各 51 根人形骨、78 個網格，支援手指、眉眼及五母音。前八位的模型與選單順序保留。
- 工房以右手兩節逆向運動學握住相機，掛胸與卸下可分版儲存。手型切換、揮手和跑步時放開握把。VRM 機身綁脊椎，背帶隨衣身蒙皮。原本低掛時膝蓋會穿過機身，已依兩種身形分開上移。以預設造型在 5 秒試鏡各取 150 幀，手臂與褲管頂點均未進入機身及鏡頭各零件的包圍盒。未做通用物理碰撞。
- 兩份 VRM 另行重建的 SHA-256 均與交付檔一致，glTF Validator 各 0 錯誤、0 警告。27 項 Python 測試與 10 支 Node 測試通過。Chrome 實測工房換角、手持、卸下後重讀、切換比例及兩版跑步至 5 秒。試鏡在 showcase 找不到跑步動作時，沿用本機 local_assets 內的 davinci3_standardRun.vrma。
- 造型與多角度預覽、無聲並排試鏡見 `output/hayama/zhengwei/`。H.264 1680×980，30 fps、150 幀，FFmpeg 完整解碼通過，Chrome 無頭回放至結尾。兩份 VRM 與工房動作一併納入版本控制，預覽圖與影片留在本機。

### 八位原創角色的 VRM 納入版本控制

- 已將八份 Q 版與八份長身版母模推至 `origin/codex/m20-4-world-grounded-orientation-adapter`，提交 `48db2e9` 僅含這 16 個檔案。回讀遠端分支後，逐檔比對該提交的 Git 物件與本機模型，16 份一致。未合併至 main。
- 保留既有忽略規則，其他模型、動作與影片仍留本機。

## 2026-12-16

### 《洗車時間》車庫有聲短片

- 本機成片 `output/hayama/wash-day/wash-day.mp4`。從 `W:/var/www/html/demo/php/3wa_ride/assets/simulator/` 讀取原尺寸 `nsr150-v23-3wa.glb` 和 `rc390-v12-yellowplate.glb`，逐檔比對 SHA-256 與 D 槽同名檔一致。W 槽原有修改保留，兩份 3wa_ride 都未寫入。
- 羽山、小黑、阿寶沿用 Q 版 VRM。以兩節手臂逆向運動學對準後軸扳手、抹布和水管。Three.js 生成車庫、布料折線、水柱軌跡、飛濺與積水。七句 Edge TTS 台灣華語搭配 274 幀有聲嘴型，核對每句對應角色。沿用錄影寶計時與 MP4 編碼程序，另混入本集配樂與音效。
- 1600×900，30 fps 共 600 幀，H.264 和 48 kHz 雙聲道 AAC 各 20.000 秒。FFmpeg 完整解碼通過，抽看 16 個時點並試聽整段音軌。本機 Chrome 無頭播放到結尾，播放時掉 2 幀。素材、拍攝腳本、配音、播放器與成片放在 Git 忽略的輸出目錄，未部署。

### 《拍照啦！》八人 Q 版有聲短片

- 本機成片 `output/hayama/photo-day/photo-day.mp4`。沿用八位原創 Q 版 VRM，Three.js 驅動倒數手勢、搶跳、落地與連拍。六位角色說 12 句 Edge TTS 台灣華語，另兩位參與動作演出。由人聲生成 401 幀有聲嘴型，逐句核對角色，阿寶喊「跳」在第 603 幀（20.10 秒）。
- `3wa_3D_Assets` 的 `main` 由 `514206b` 快轉至 `32ea97a`，重疊的 23 個水面檔已逐檔比對，本機先前暫存版另備份，未追蹤的手部工房保留。影片使用攤位、風機、木船、螃蟹和花台。借用 `3wa_3dviewer` 錄影寶的 `frameTime`、`encodeArgs` 與編碼程序，另以 FFmpeg 混音。未調整導演模式的模型數或片長限制。
- 本機 MP4 為 1600×900、30 fps、900 幀、H.264 與 48 kHz 雙聲道 AAC，音畫各 30.000 秒。FFmpeg 全片解碼通過，抽看 16 個時點、完整試聽混音。Chrome 無頭播放至結尾，回報 900 幀、播放時掉 5 幀。影片、配音與拍攝腳本保留在 Git 忽略的輸出目錄，未修改模型或工房，未部署。

### 長身版魏小姐、阿寶的胸廓起伏與衣料回彈

- `scripts/hayama/tall.py` 依兩人的服裝分片產生呼吸、抬臂、上提和回落四個變形，`build.py` 同時輸出位置及法線差。衣袖、背面、腰線固定。比對前版，靜態位置、法線、骨架和臉部造型維持不變。
- 阿寶的口袋縮短後仍沿用原高度權重，魏小姐的皮帶和扣環原本只跟髖骨，在試鏡 2.23 秒穿出西裝。`tall_props.py` 改依成形後的高度在外套各圈間內插權重，修正阿寶口袋組 956 點、魏小姐腰帶與扣環 198 點，已重拍檢查。
- `js/HayamaTorso.js` 讓工房沿用待機的呼吸和揮手抬臂量。試鏡台與髮束共用 60 Hz 動作取樣，依接地後的胸骨升降及前傾求慣性位移，再用阻尼平滑換腳時的急轉。兩人跳回 1.88 秒，變形權重和取樣頂點位移差皆為零，5 秒結尾回穩。
- 本機 Chrome 操作待機、轉頭、揮手、手部特寫與靜止，另取樣呼吸及跑步。阿寶辮尾對工裝正面取樣，預設造型呼吸最小間距約 0.0024 模型單位，跑步約 0.0032，兩組極端身形跑步最低約 0.0013。屬局部服裝形變和碰撞檢查，非全身布料求解，未驗證外部 VRM 播放器。
- 26 項 Python、10 支 Node 測試、6 支 JS 語法檢查及 16 份模型重建逐位元組比對通過。僅更新 `models/mswei-tall.vrm` 與 `models/abao-tall.vrm`，兩份 glTF Validator 均為 0 錯誤、0 警告，未涵蓋 VRM 擴充。雙人實拍 `output/hayama/comic-torso-motion/duo.mp4` 為 1280×720、30 fps、10 秒、無聲，已完整解碼。未部署。

### 長身版魏小姐、阿寶的工房髮束與服裝

- 依羽山的 A+2、A+3 設定，魏小姐採 C、阿寶採 D 的漫畫造型比例。只細分兩人胸前的長邊，翻領、襯衫、縫線及工裝口袋沿同一胸廓成形。新點內插蒙皮，12,340 個原有服裝頂點的權重未變。對比前一版，臉、手及 51 根人形骨架相同。
- 工房原本每幀只呼叫 `vrm.update(0)`。現在兩人長身版的待機、轉頭、揮手由 `js/HayamaHair.js` 每秒推進 60 次彈性骨。轉頭 0.46 秒，頭、頸和胸分攤原本角度。動作中途切換沿用當下姿勢，轉頭停穩後停止持續繪製。手部特寫、站立靜止及拖曳台詞時重設彈性骨。跑步試鏡沿用預先計算好的髮束動畫。
- 阿寶髮圈、辮身末端與第二節彈性骨共用定位點，胸骨下沿左襟設兩段 VRM 膠囊。以胸骨局部座標，將工裝正面三角形投影後和辮身、髮圈、短尾的蒙皮頂點比深度。預設造型工房 541 幀和跑步 251 點，辮尾最小前後間隔約 0.0043、0.0033 模型單位。身高、臉寬、身形分別設為 85/115/82 及 118/85/124 重測，兩組最小約 0.0017。另以相同的 301 點跑步取樣在測試頁將膠囊半徑設為零，辮尾最小間隔由 +0.00334 變成 -0.011，確認碰撞確實擋住衣袋。只確認取樣區域及動作，未做全身布料模擬或驗證第三方播放器。
- 本機 Chrome 實際操作兩人及 Q 版阿寶、長身羽山，另以 30/60/120 fps 取樣動作切換和停格。16 份 VRM 重建逐位元組相符，只換兩份長身版模型。24 項 Python、9 支 Node 測試與 3 支 JS 語法檢查通過，兩份 glTF Validator 均為 0 錯誤、0 警告，未涵蓋 VRM 擴充。
- `output/hayama/comic-studio-motion/` 有 `comparison.png`、`profile.png`、`wave.png` 和 `duo.mp4`。雙人近景 1280×720、30 fps、8 秒、無聲，已全片解碼驗證。未部署。

### 長身版魏小姐、阿寶的跑步髮束回彈

- `scripts/hayama/build.py` 支援指定父骨與多節 VRM 彈性骨。魏小姐 7 組控制瀏海、兩側鮑伯、外翹髮尾和後頸，髮夾及夾住的髮束固定。阿寶 5 組共 6 個旋轉節點，瀏海和側髮分開回彈，三股辮在肩前過渡至胸骨下的兩節彈性骨，髮圈隨辮身，短尾在髮圈下彎曲。確認兩份舊 C 版與新檔各網格的靜態頂點、法線、UV、材質及人形骨架一致，僅頭髮與橘色髮圈的權重有變。
- 第一輪阿寶辮尾往後的峰值約為身高 2%，加入胸前膠囊碰撞並調整剛度和阻尼後約為 0.6%。最初縮至 85% 身高會使停步時的髮圈仍偏移，因碰撞半徑未跟著縮放。`js/HayamaHair.js` 改為試鏡預算時依身高調整兩種半徑，完成或出錯都復原。實測 85% 和 118% 配合兩組極端臉寬與身形，停步後恢復。工房仍保留靜態造型。碰撞只涵蓋辮尾與左襟附近，未驗證任意動作或外部播放器。
- 本機 Chrome 進工房、跑步試鏡、暫停、重播與倒拖。兩人各 5 秒每 0.02 秒取樣，共各 251 點。預設造型魏小姐瀏海峰值 5.67°、外翹髮尾 13.80°，阿寶瀏海 5.19°、辮身 5.28°、辮尾相對髮圈 5.25°。跳回 1.88 秒的旋轉差均低於 0.000001 弧度。半速 WebGL 雙人特寫 `output/hayama/comic-hair-spring/duo.mp4` 為 1280×720、30 fps、6 秒、無聲，已解碼驗證。
- 23 項 Python、9 支 Node 測試與兩支 JS 語法檢查通過。16 份模型重新產製均與本機檔案相符，只更新 `models/mswei-tall.vrm`、`models/abao-tall.vrm`。兩份新檔的 Khronos glTF Validator 為 0 錯誤、0 警告，未涵蓋 VRM 擴充。未部署。

### 魏小姐、阿寶長身版採用 C 版臉型與漫畫髮型

- 依羽山選定的 C 版更新 `tall_face.py`，兩人保留圓下巴、淡唇、眼窩及顴骨起伏。對照本機 `output/hayama/soft-preview/`，臉部幾何、表情位移和貼圖一致。魏小姐維持 6 頭身，阿寶維持 7 頭身。
- 依 `docs/art/comic-cast-v1/references/` 彩稿在 `scripts/hayama/tall_hair.py` 製作偏分、大束亮面和漸層陰影。魏小姐短髮分出包臉內層與外翹髮尾，三角髮夾隨髮面後收。阿寶的 Q 版側辮套長身比例時，繞肩處會拉長，改沿長身版肩線依弧長編三股辮，同截面的三股共用頭胸權重，末端接回橘色髮圈。兩人的頭髮沒有新增彈性骨或碰撞。
- 用專案的 `conda_vm/server/env/python.exe` 重建比對 16 份 VRM，均與本機模型一致，只更新 `models/mswei-tall.vrm` 和 `models/abao-tall.vrm`。23 項 Python 測試與 9 支 Node 測試通過。新增下巴、薄唇、髮束 UV、染色和側辮權重檢查。兩份新模型的 Khronos glTF Validator 均為 0 錯誤、0 警告，驗證器未涵蓋 VRM 擴充。
- 本機 Chrome 檢視正側背、轉頭、染髮、大笑與自動環顧，共用試音記錄五個母音及閉口。工房進試鏡保留角色和比例，跑步各取樣 101 點，兩人起訖均接地、左右腳各有接地幀。對照圖與 360° 雙人轉台在 `output/hayama/comic-hair-c/`，`haircut.mp4` 為 WebGL 逐幀擷取，1376×884、30 fps、7 秒、無聲，已完整解碼。未測外部 VRM 播放器，未部署。

## 2026-12-15

- 選定四格羽山作為第一隻原創 Q 版母模。以本機工房樣角為參考，製作 [2D 設定稿 v1](docs/art/hayama-concept-v1.png) 與[原始提示詞](docs/art/hayama-concept-v1-prompt.txt)。已檢視正側背、揮手與五種表情，造型待確認。
- 本機 Chrome 驗證既有工房可保存及重載身高、刺頭高度，兩項調至上限時髮尖遭裁切，揮手結束也會蓋掉未儲存提示。現有試鏡跑完 5 秒的是 Alicia，跑步檔另有 Image_0.jpg 缺圖。羽山尚未建成 VRM，蒙皮、表情和同角色試鏡均待實作。
- 收到 [原味四格角色包](docs/art/comic-cast-v1/README.md)，依彩稿與線稿製作 [v2 三視圖](docs/art/hayama-v2-turnaround.png) 及[表情稿](docs/art/hayama-v2-expressions.png)，使用者確認後改以此版實作。僅製作羽山，鞋底至頭皮為 H，髮尖另計。
- 新增 `scripts/hayama/build.py` 產出本機 `models/hayama.vrm`，包含 21 個人形骨骼、41 個網格、38,980 頂點、71,420 三角形、四個表情。重建檔案 SHA-256 相同。Khronos glTF Validator 回報 0 錯誤、0 警告，工具不驗 VRMC_vrm 及 VRMC_materials_mtoon 擴充。四項 Python 模型測試、八支 Node 測試與六支 JS 語法檢查通過。
- 首頁增加工房入口，`comic_studio.html` 和 `audition.html?actor=hayama` 共用 VRM 與六項瀏覽器造型參數。修正髮尖裁切、未存提醒、揮手末端手腕跳動。試鏡只讀動作資料，略過缺圖的來源人偶。羽山專用修正包含負髖高、循環銜接、依移動距離調步頻、依鞋底修正垂直位置。未指定羽山時仍由角色池決定角色。
- 本機 Chrome 實看站姿四鏡、揮手、屈肘、轉頭、半蹲、四表情、手機寬度模擬、極端參數、儲存重開、跨頁、站跑停、暫停及重播。模擬儲存被拒、模型與動作缺檔，均能辨識失敗，指定羽山不回退。另驗一般試鏡可播放 Alicia。五秒取樣 101 點，起訖鞋底在地面，跑步左右腳皆有接地，雙腳騰空時最低鞋底最高約 0.023 H。影片 `output/hayama/hayama-audition.mp4` 為實際畫面逐幀輸出，1280×720、30 fps、150 幀，無音訊。
- 模型與試跑影片依原規則留在本機，造型不烘回 VRM。不含手指獨立骨、完整足部 IK 或布料碰撞。急彎時的衣褲擠壓、水平滑步及極側面五官層次仍需人工檢視。未驗證實體手機、Unity、舊演出頁載入羽山或正式部署。重建與使用方式見 [README](README.md)。


### 羽山母模 1.1

- 雙手補齊 VRM 1.0 的三節指骨與關節過渡權重，前臂和掌心改為連續網格。工房新增可旋轉的右手特寫與四種手型。揮手自動張掌，試跑依動作權重收指。手型不存入造型，舊版缺指骨的模型會提示重建。
- 將髮冠重塑為 33 束弧形髮束，分出受光面、挑光和暗側。調髮色時保留極深、極淺顏色下的明暗差與側剃底色。檢查 65%、100%、130% 高度的接縫與退化面。
- 重分肩袖、外套和膝臀權重，捲袖跟隨上臂，褲袋移至外側，褲腳跟隨靴子。試鏡僅對羽山匯入的髖與膝旋轉軌套用平滑限幅，保留原始 VRMA。以本機 Chrome 擷取預設造型 1.20 至 3.60 秒間 61 組骨架矩陣回放，右膝最大彎曲由 154.55° 降至 119.72°，褲管三角形各邊相對靜止姿勢的最大長度比由 4.346 倍降至 2.490 倍，捲袖邊長比維持 1.000。褲料最低點低於同幀兩腳最低鞋底的取樣由 2 次降至 0 次。這項量測無法排除局部穿插。
- 在 Chrome 直接讀取 1,376 個褲料頂點，五秒每 0.04 秒取樣一次，共 126 點。最大邊長比 2.490，褲料最低點全程未低於同幀最低鞋底，右拇指在停步時回到初始角度。
- 重建 2 次 SHA-256 相同，51 根人形骨骼、41 個網格、47,180 頂點、79,656 三角形。Khronos glTF Validator 為 0 錯誤、0 警告，未驗證兩項 VRM 擴充。10 項 Python 測試、9 支 Node 測試及 7 支 JS 語法檢查通過。Chrome 實看四鏡、手型、揮手、半蹲、極端染色、手機寬度模擬與試鏡播放，另測舊模型、缺檔、儲存失敗及一般試鏡 Alicia。五秒 101 點取樣顯示起訖鞋底貼地，左右腳皆有接地，雙腳騰空時最低鞋底最高 0.0219 H。
- 本機 `output/hayama/` 保留初版，新增 `hands-panel.png`、`hair-panel.png`、`studio-v2.png`、`hayama-compare.png`、`hayama-compare.mp4` 和 `hayama-audition-v2.mp4`。兩支新片皆為實際 WebGL 畫面，1280×720、30 fps、150 幀，無音訊。仍有深屈膝局部擠壓，未加布料碰撞、手指追蹤或髮束物理。未驗證 Unity、實體手機或部署。

### 羽山母模 1.2

- 掌丘、掌紋、指節與短指甲跟隨原有 30 根指骨。右手特寫改由前臂與腕部分攤旋轉，修正背側折線。工作服在外套腰側、袖子、褲管前後加入 18 處立體褶面，兩側材質和主布料共用邊界位置與權重。
- 33 束頭髮分配到 7 組 `VRMC_springBone`。每組一個旋轉節點和一個末端，51 根人形骨骼維持不變。固定髮根與底髮，髮尖、亮面與暗面同步彎曲。工房保留靜態髮型，羽山試鏡載入時依實際姿勢和接地結果每秒解算 60 次，播放與拖曳共用插值結果。
- 本機 Chrome 以預設造型每 0.02 秒取樣，共 251 點。最高髮尖相對頭骨位移峰值約 0.020 H，七組最大轉角約 8.15°，停步後回穩。重跳 1.88 秒各組角度差低於 0.000001 弧度。另測 130% 刺頭、暫停重播、舊模型、缺檔、儲存拒絕與一般試鏡 Alicia。五秒 126 點的褲料與衣褶最低點皆未低於同幀最低鞋底，101 點測得左右腳均有接地。
- 兩次重建 SHA-256 相同。模型共 46 個網格、54,928 頂點、94,568 三角形。15 項 Python 測試、10 支 Node 測試與 8 支 JS 語法檢查通過。Khronos glTF Validator 為 0 錯誤、0 警告，另有三個未驗證擴充及七個髮束末端空節點提示。
- 本機 `output/hayama/` 新增 `hands-v3.png`、`garment-v3.png`、`hair-spring.png`、`studio-v3.png`、`hayama-audition-v3.mp4` 及 `hayama-hair-slow.mp4`。半速片用同一母模、鏡位和跑姿，左側固定彈性骨，右側保留回彈。兩支影片皆為實際 WebGL 輸出，1280×720、30 fps、無音訊。服裝仍由蒙皮帶動，深屈膝可能擠壓，未做布料或髮束碰撞。尚未驗證其他 VRM 播放器、實體手機或部署。

### 羽山母模 1.3

- 重建 `models/hayama.vrm`。加入 VRM 1.0 表情式 LookAt、跟隨瞳孔的高光、左右挑眉、皺眉、驚訝與五個母音。眼、眉、嘴分開混合，保留原本的大笑與專注。閉眼時衰減視線。兩次重建 SHA-256 一致，47 個網格、53,915 頂點、92,240 三角形。
- 工房新增[臉部特寫](http://127.0.0.1:8765/comic_studio.html?view=face)，可跟隨指標、輕觸、自動環顧或看前方。台詞試演依播放時間同步嘴型、逐字提示、挑眉、眨眼和點頭。試音 `data/hayama/greeting.wav` 為本機 Microsoft Zhiwei 台灣華語合成，6.665 秒。嘴型依這句話手動編排，「準備、一起、跑步」字間分界依波形估算。未接即時收音或任意語音分析。
- 試鏡起跑前挑眉、跑動收眉、停步先移視線再回頭。頭部動作共用同一組髮束模擬，眼神隨三個鏡位調整。Chrome 重複跳轉核對頭部四元數與眼眉嘴權重一致，101 個時間點中起訖鞋底接地，左右腳在跑動時皆有接地。保留一般試鏡角色池，已試播 Alicia。
- 21 項 Python 測試、11 支 Node 測試與 11 支 JS 語法檢查通過。Khronos glTF Validator 為 0 錯誤、0 警告，另有三個未驗證的 VRM 擴充和七個空節點提示。Chrome 實測四向視線、轉頭、眉形、五母音、播放與暫停、拖曳與重播、15 字提示、窄版及極端造型。另模擬觸控、儲存被拒、舊模型、模型或動作缺檔、試音缺檔和恢復後重試。試音失敗時仍可拖曳。
- 本機 `output/hayama/` 新增 `studio-v4.png`、`expressions-v4.png`、有聲 `hayama-speaking.mp4`（200 幀）和無聲 `hayama-audition-v4.mp4`（150 幀）。兩片皆由實際 WebGL 畫面逐幀輸出，1280×720、30 fps，已解碼檢查並聽過成片音軌。互動與試音由網頁驅動，未寫入 VRM。未驗實體手機、其他 VRM 播放器或正式部署。

### 即時對嘴與四格班底

- [臉部特寫](http://127.0.0.1:8765/comic_studio.html?view=face) 加入麥克風、本機音檔和共用試音。Web Audio 依音量、頻譜和共振峰估算五母音，保留羽山原本的逐字台詞。麥克風由使用者啟動，只在本機分析，不回放、錄製或上傳。停止、切換角色、離開特寫或切到背景時釋放音源。共用試音為 Microsoft Zhiwei 台灣華語合成，四人共用一段音檔。
- 新增自然待機、只看呼吸、靜止。呼吸帶動胸肩，待機會眨眼、偏頭、看手、抬腕和點頭。可與即時對嘴疊加，手部特寫、指定姿勢與原台詞讓位給手動操作。Chrome 每模式採樣 21 秒共 127 點，呼吸時外套胸前 70 個頂點的平均高度差約身高的 0.43%，鞋底保持接地。
- 依 docs/art/comic-cast-v1 原彩稿新增小黑、小閔、大閔 0.1 樣角。scripts/hayama/build.py 可指定 --actor xiaohei、xiaomin 或 damin 產出同名 VRM。共用羽山的 51 根人形骨骼、表情和試鏡，分別調整體型、五官、服裝與配件。工房依角色分開存造型，沿用羽山存檔。四份模型各自重建的 SHA-256 均與現有檔案一致，羽山維持 1.3。新角的髮帽固定在頭部，未做配件碰撞。
- 22 項 Python 測試、14 支 Node 測試與 14 支 JS 語法檢查通過。四份模型的 Khronos glTF Validator 均為 0 錯誤、0 警告，VRM 擴充未由該工具驗證。Chrome 確認四人切換、造型獨立儲存與還原、共用試音、窄螢幕及模型缺檔、角色不符、音檔損壞等失敗路徑。四人跑步各採樣 101 點，起訖鞋底接地，跑動時左右腳皆有接地。
- Chrome 以模擬麥克風測過拒絕授權、取消後才取得串流、切換音源及背景釋放。另用實際本機合成語音檔播放，405 幀取樣中五母音均有反應，停頓時閉嘴。未測實體麥克風，嘴型為聲學估算。即時分析和待機由網頁驅動，未寫入 VRM。
- 本機 output/hayama/ 新增 comic-cast.png、comic-cast-side.png、studio-live.png、有聲 hayama-live-voice.mp4（204 幀）、無聲 hayama-idle.mp4（282 幀）與 comic-cast-run.mp4（150 幀）。三片皆為 WebGL 畫面，30 fps，已解碼檢查。未驗實體手機、外部 VRM 播放器或正式部署。

### 四格角色工房 05–08

- 依羽山指定名單與 docs/art/comic-cast-v1 彩稿新增魏小姐、阿寶、二世、二世之一的日常空手樣角。models/ 內對應 mswei.vrm、abao.vrm、second.vrm、second-one.vrm，可由 scripts/hayama/build.py --actor 指定重建。工房現在八位角色各自存造型，未改預設角色與一般試鏡角色池。原稿中的正偉尚未製作。
- 新四人的骨骼、蒙皮和表情端點套用同一套分段比例。魏小姐 2.65 頭身，保留金色三角髮夾、耳圈、梅紫西裝和低跟鞋。阿寶 2.68 頭身，左肩側辮由頭與胸部共同帶動，橘色工具包跟隨右髖。兩個孩子均為羽山身高的 81%、2.45 頭身，胯高 0.30 H、膝高 0.14 H。二世穿藍綠拉鍊帽 T 和橘袋，二世之一穿黃身紫袖上衣。
- 修正髮夾被瀏海遮住、半蹲外套下襬穿插、腰帶重複扣、紫領斷線及手掌特寫描邊穿過掌心。匯出時把零權重欄的關節編號歸零，解決魏小姐西裝衣襬和縫線的 10 項 glTF 警告。四份新模型均通過 Khronos glTF Validator，0 錯誤、0 警告。工具未檢驗 VRMC_vrm 與 VRMC_materials_mtoon。八人各重建一份與本機檔案的 SHA-256 相符，前四人原檔未改。22 項 Python 測試、14 支 Node 測試與 14 支 JS 語法檢查通過。
- Chrome 實測新四人的正側背、斜前、轉頭、半蹲、手掌、揮手、臉部特寫、共用試音、改色儲存與重開。320 至 1280 像素檢查頁寬。以二世取代二世之一、阻斷模型請求、模擬儲存失敗與損壞音檔，確認錯誤提示及取消切換可保留畫面。一般試鏡仍可載入 Alicia。
- 保留原步頻，依各角色的鞋底與腿長調整試鏡接地高度。新四人各取 101 點，起停貼地，跑動時左右腳均有接地。另在 1 至 3.6 秒每 0.01 秒檢查褲料和反摺褲腳，未測到低於地面的頂點。1.40 至 3.14 秒間以最低鞋底頂點離地小於 0.0005 為接地樣本，比較該頂點與前一幀的世界 X 位移絕對值。兩童接地門檻由 0.058 H 改為 0.040 H，樣本從 99 減至 45，平均位移從 0.00692 降到 0.00107。這是接地期間取樣，仍有少量滑動，未做足部 IK。
- output/hayama/ 新增 comic-cast-eight.png、comic-cast-05-08.png 與同前綴的 -quarter、-side、-back 預覽。comic-cast-05-08-run.mp4 為四個實際 WebGL 試鏡同框，H.264、1736×718、30 fps、150 幀、5 秒、無音訊，已完整解碼。未加手持物、空手道服或新角髮束與配件碰撞，深抬腿時衣襬和腰帶仍可能局部交疊。未驗實體手機、實體麥克風、外部 VRM 播放器或部署。

### 四格角色工房雙比例與立體鼻型

- 魏小姐與阿寶的 Q 版收窄下頰，耳朵、耳飾與腮紅同步移位，保留嘴角和眉眼。另建八位長身版，使用 scripts/hayama/build.py --actor 角色識別碼 --style tall 輸出 models/<角色識別碼>-tall.vrm。羽山、小黑、小閔、大閔、阿寶為 7 頭身，魏小姐 6 頭身，兩個孩子 5.5 頭身。鞋底至頭皮的相對身高沿用原稿。工房與試鏡網址共用 style=tall，兩套造型分開儲存，原網址仍預設 Q 版。
- tall.py 按部位調整網格、骨架、反向綁定矩陣和表情。加厚羽山的肩胸和上臂、小黑的腰腹、大閔的胸背與大腿。tall_props.py 保留胸袋、扳手、斜背包、工具袋與扣件的比例。長腿試跑曾因沿用 Q 版膝部配重而小腿彎曲、膝墊突出，已縮短膝墊並縮小大小腿混合蒙皮的範圍，按腿長調整步速和接地。
- 長身版鼻樑、鼻翼、鼻尖與鼻底線使用頭骨綁定。孩子的鼻樑較短，兩副眼鏡調整間距。大笑的上唇原本會靠到鼻底，同步調整笑容與 A 母音的唇、齒、舌和口腔形變。scratch/test_comic_tall.py 量測頭身、鼻尖突出量、鼻底與各嘴型上唇間距、蒙皮與骨骼。Q 版保留漫畫鼻型。
- 本機 23 項 Python 測試、14 支 Node 測試及 14 支 JS 語法檢查通過。兩套共 16 份 VRM 重建後 SHA-256 全部相符。Khronos glTF Validator 均為 0 錯誤、0 警告，VRM 擴充另由模型測試和 Chrome 實載檢查。長身版每人 58,874 至 107,832 個三角面，各比 Q 版多 614 個。
- Chrome 檢視八位正側背、斜前、半蹲、揮手、臉部旋轉、大笑與張嘴，檢查比例和角色切換、試鏡連結、375 像素寬畫面與阻斷模型下載後的錯誤狀態。試鏡每人 101 個時間點，起停貼地且兩腳在跑動中各有接地，預設角色池仍可載入 Alicia。未做足部 IK 和布料碰撞，深屈膝或抬腿時衣襬、腰帶與褲料仍可能局部交疊。未驗實體手機和外部 VRM 播放器，未部署。
- output/hayama/ 內有 wei-abao-cheeks.png、hayama-tall-portrait.png、comic-tall.png、comic-tall-noses.png、comic-tall-happy.png 等 WebGL 預覽。八人臉部繞拍 comic-tall-portrait.mp4 和跑步試鏡 comic-tall-run.mp4 均為 H.264、30 fps、150 幀、5 秒，無音訊，已完整解碼。

### 長身版臉部雕形與魏小姐、阿寶特寫

- 先調整魏小姐與阿寶，保留 6、7 頭身和原造型。魏小姐收窄下顎、保留眼尾弧度，採深栗虹膜與玫瑰唇。阿寶保留較柔和的臉頰、暖棕虹膜和珊瑚唇色。眼摺跟隨眨眼、笑與專注，調整兩人的笑容和 A 嘴型。兩位孩子的輪廓起伏與唇厚較小，未改 Q 版。
- scripts/hayama/tall_face.py 為八位長身版增加眼窩、眉骨、顴骨和下巴曲面，將五官及表情端點投影回同一臉部截面。修正小閔長身版腮紅埋入皮膚，並以八圈曲面做出唇峰和較飽滿的下唇。工房實測 MToon 未呈現頂點漸層，改由 build.py 將程序產生的 PNG 內嵌於 VRM，光面與陰影共用貼圖。
- scratch/test_comic_tall.py 增加眼窩深度、唇面厚度、唇緣接合、眼摺表情、UV 與貼圖檢查。23 項 Python 測試、14 支 Node 測試和 14 支 JS 語法檢查通過。16 份模型各自重建比對 SHA-256 相符，Khronos glTF Validator 均 0 錯誤、0 警告。另以暫存工具每人取 166,333 個眼眉、腮紅、口腔等表面樣本，含表情及母音混合，未測到穿入 Face 的樣本。未涵蓋刻意埋入皮膚的銜接面。
- Chrome 檢視八人正面、斜前與側面，操作五母音。魏小姐與阿寶的「自動環顧」配合「共用試音」均偵測到五個母音和閉口狀態，可進入對應跑步試鏡。output/hayama/ 有 comic-tall-wei-abao-compare.png、comic-tall-wei-abao.png、comic-tall-wei-abao-smile.png、comic-tall-faces.png 等。雙人特寫 comic-tall-wei-abao.mp4 使用 WebGL 鏡位和模型表情，1376×884、30 fps、5 秒、無聲，已完整解碼。未測外部 VRM 播放器或實體麥克風，未部署。

## 2026-07-12

- `GVHMR -> Alicia pose JSON -> VRM0/VRM1 basis -> 通過相容性 gate 的 target VRM -> pose JSON/VRMA comparison` 現為可重用角色管線；左右側遵循 humanoid 語意，目前 VRM1 target 對 Alicia VRM0 motion basis 使用 `[x, y, z, w] -> [-x, y, -z, w]`（Y 軸 180 度 quaternion 共軛）。
- Phase A 已安裝全域 `vrm-character-pipeline` Skill 與 Embodied Avatar Research Pack，涵蓋 VirtualHome、UniHSI、SAMP、POSA、COINS 概念、授權邊界及專案映射；未下載任何 research code、model、data、weights，也未進入 runtime 或 release。

## 2026-07-11

- Character Pool 將效果不佳的 `aim / shoot` 換成 local-only `victory / salute`；兩支都只套上半身 rotation，並固定在實測清楚的 `0.833s / 1.458s` 代表畫格，不新增授權未確認的 VRMA binary。
- 修正 Character Pool 的 VRMA 相容預覽：`run / aim` 原始 VRMA rest hips 為負值、`shoot` 為 0，現在播放前會以首個 hips translation 或 1m fallback 修復 retarget scale，並把 root 重定位到目標角色 hips 高度、鎖定原地；切換動作會先 reset normalized pose，避免上一支動畫殘留。
- `aim / shoot / attack` 改沿用 Combat Lab 的上半身 rotation track 範圍，避免來源動畫改壞頭、hips 與腳；`aim` 固定取 0.2s 姿勢，`shoot / attack` 改為單次播放。女僕角色實測 `run / aim / shoot / attack` 已不再沉地或模型破碎。
- 所有頂層 HTML 工具頁補上 `index.html` 回首頁入口，並新增 contract test 防止新頁再次成為無回程孤島。
- Deferred TODO：以 UniVRM 官方 exporter 重製 `davinci3_standardRun.vrma`、`davinci4_aimingGun.vrma`、`shoot_pose_190.vrma`；目前 viewer guard 只負責安全預覽，不把非法 rest pose 素材宣稱為正式 VRMA。
- 完成 Active Character Pool：Alicia 作為 read-only built-in record，外部角色保存在 ignored `local_assets/characters/`；preview 與「設為目前角色」分離，五個主流程頁面共用 `localStorage` active snapshot，模型失效時回退 Alicia。
- 已依 VRoid Hub 條款匯入 `maid_tianye`、`practice_07`、`cunning_fox`。三者皆禁止商用與再散布；`cunning_fox` 可修改但須署名，目前因模型比例過小維持 `testing`。兩個標示 `download is not allowed` 的候選僅可供連動 App 使用，未繞過限制下載。
- Nanachi ZIP 技術稽核：`.blend` 含 armature、手指、耳尾骨與 shape keys；修正貼圖路徑後已輸出 ignored `nanachi_poc.glb`（17 meshes、1 skin、6 morph target sets）並完成 Blender 回讀渲染。來源已確認為 Sketchfab `DimitriyArts / Nanachi | Made in abyss`，模型頁允許下載並採 CC Attribution（CC BY）；使用時須署名，公開或商業發布仍須另查《Made in Abyss》角色權利。原包缺 `hair_back.png`，且骨架需 T-pose/humanoid remap。
- 完成 Nanachi Blender VRM Add-on 自動轉檔：Blender 4.5 LTS + add-on 4.3.3 可由 `nanachi_relinked.blend` 一次輸出 1.20m T-Pose VRM 1.0；source SHA-256 前後一致，最大 pose bake error `1.8235514808628983e-06`，輸出 `10,611,384` bytes、84 nodes、17 meshes、27 primitives、6 morph targets。
- 自轉版建立 44 個 humanoid slots、`happy` expression、Look At、6 springs / 20 joints / 3 colliders / 3 collider groups；Spring chains 為雙耳、雙側髮、後髮與尾巴。Character Pool v3 viewer 已通過 neutral、walk、attack、happy `0 -> 1 -> 0`、spring runtime 與缺檔後 Alicia 單次 fallback，角色池狀態升為 `approved`。
- 透過 VRoid Hub 正常使用條款與 Download 流程取得 `Madoka-Senpai / Nanachi` reference；條件為 avatar/violent/commercial/alterations allowed、sexual acts/redistribution prohibited、attribution not required，僅作 local testing。reference 為 VRM 0.0、`14,716,172` bytes、168 nodes、1 mesh、34 primitives、918 morph targets、52 humanoid slots、17 expression presets、3 springs / 77 joints。
- 完成同 viewport matched visual QA：兩支模型 neutral / walk / attack 都保持非空、完整入鏡、四肢 finite；Character Pool 改用 `VRMUtils.rotateVRM0()` 正規化 VRM0 orientation，VRM0/VRM1 不再相差 180 度。四張 `672x918` comparison PNG 與模型/report 全部維持 ignored local-only。
- 修正 `pose_json_to_vrma.py` 的零高度 hips rest pose：hips rest Y 固定 1.0m，translation track 改為 rest + relative offset，避免官方 `createVRMAnimationClip()` 以 target hips height 除以 0 後產生 Infinity/NaN；重產 `punch_right.vrma` 後兩支 Nanachi 都能正常播放 attack。
- `demo.html?poseId=...` 已切到 Three 0.180 + three-vrm 3.x，沿既有 `VrmMascot` abstraction 補上 `VRMLoaderPlugin`、VRM 0.x orientation normalization、normalized bone lookup 與 camera distance；實測 active `Nanachi / DimitriyArts` 可載入 412-frame pose，時間軸 scrub 會改變 WebGL 畫面，失敗仍只回退 Alicia 一次。
- 修正自轉 Nanachi 與 Alicia pose JSON 的座標基底差異：保留 VRM humanoid 宣告的左右語意，不再依畫面 X 座標交換手臂；所有骨骼 quaternion 統一做 Y 軸 180° 共軛。`poseId=1` 保持正面與舞步，`poseId=2` 肩膀與左右手不再交叉擠進胸口。
- Deferred TODO：其餘 legacy `VrmMascot` 頁面仍使用 three-vrm 0.6.7，後續逐頁切換 modern runtime；複核 BOOTH `sayo` / `maid_melonzzam` / `green_simple` 的正常下載流程；Unity 配件素材池保留帽子、外套等 asset 的來源、授權與掛載點管理。
- 完成 UniVRM 前置 rotational BVH PoC：以官方 UniVRM control 的 4007-frame T-pose BVH 為基準，使用 Blender 4.5 native importer/exporter 將 Pose Library item #191 轉出 732-frame rotational BVH。
- 新增 `scripts/pose_json_to_rotational_bvh_blender.py` 與 `scratch/test_pose_json_to_rotational_bvh.py`，將 Blender 輸出固定為後續 UniVRM / pure-Python converter 的 golden reference。
- Round-trip report `ok=true`；輸出含 20 組 mapped bone quaternion tracks 與 hips translation。Root 恰有 6 channels；每個 child 恰有 3 組 rotation-only channels。
- 於 frames 1、366、732 取樣，BVH channel space 最大角度誤差為 0.0 degrees；root translation 最大誤差為 `1.6789656483866224e-09` Blender units。
- Generated/control artifacts 仍留在 ignored `local_assets`；`scripts/gvhmr_pt_to_bvh.py` 未修改。此次僅證明 BVH channel round-trip，不宣稱 visual quality 或 VRMA quality 已經證明，兩者保留到後續驗證。
- Deferred TODO：
  1. 下一階段先建立 Unity 2022.3 LTS + UniVRM BVH Converter、Importer、Viewer，再於 `demo_vrma_vs_pose_json.html` 比較官方 UniVRM VRMA 與目前 `pose_json_to_vrma.py`。
  2. 後續可撰寫 pure-Python rotational BVH writer，以本次 Blender output 為 golden reference，沿用 0.5 degree / 0.001 unit acceptance。
  3. 建立 Unity Editor exporter，將 `manualCorrections`、`boneOffsets`、hand gestures / `handPoseOverride` bake 進 `VrmAnimationExporter` frames。
  4. 僅在 standalone repeatability 完成後再連接 Pose Library。

## 2026-06-21

- 新增 M20.7 Pose Library DB 設計與實作計畫，將 YouTube / local mp4 / image / VRMA / pose JSON 素材收斂到本機 SQLite 管理層。
- 新增 `pose_db.py`，提供 `db.sqlite` schema init、分類 CRUD、素材 CRUD、queue claim、progress log、GVHMR demo 匯入與 VRMA sample 匯入；自測可建立 temp DB、claim job 並完成匯入驗證。
- `server.py` 新增 `/api/pose-db/*` API、GVHMR demo / VRMA 匯入端點，以及安全版背景 worker；目前 worker 僅驗證既有 `pose_json` / `vrma`，避免一啟動 server 就跑重型 GVHMR。
- 新增 `data.html` Pose Library 管理台，可建立分類、建立素材、搜尋篩選、匯入既有 GVHMR demo 與 172 筆 VRMA samples，並從列表開啟單筆預覽。
- 新增 `pose_demo.html?id=...` 入口，並讓 `demo.html?poseId=...` 支援 DB item 模式，隱藏原本範例下拉，沿用既有 Alicia GVHMR JSON 播放器避免雙份 3D runtime 分叉。

## 2026-06-18

- 新增 M20.4 World-Grounded Orientation Adapter 設計規格：
  - 新增 `docs/superpowers/specs/2026-06-18-m20-4-world-grounded-orientation-adapter.md`，定義 MotionBERT 保四肢、GVHMR/WHAM 補 world-grounded root/yaw/footContact 的低風險融合路線。
  - 明確 Phase 1 只做共同 world-motion contract、fixture-first tests、`AliciaWorldMotionAdapter` / `AliciaWorldMotionFusion` 與 GVHMR/WHAM subprocess stub，不要求本機先安裝重型研究模型。
  - 紀錄 GVHMR 靜態相機 `-s` 路徑與 WHAM contact-aware trajectory refinement 作為後續 Phase 2/3 的實驗依據。

- 完成 M20.4 Phase 1 World Motion Contract：
  - 新增 `js/AliciaWorldMotionAdapter.js`，正規化 GVHMR/WHAM/fixture world-motion 輸出，統一 `bodyYawDegrees`、`rootTranslation`、`footContact`、`confidence` 與 nearest-frame lookup。
  - 新增 `js/AliciaWorldMotionFusion.js`，先以非侵入方式把 world yaw、root translation 與 footContact metadata 融合進 Alicia pose payload；缺少或低信心 world motion 時會保留原 MotionBERT limb pose。
  - 新增 `scripts/gvhmr_lift.py` / `scripts/wham_lift.py` experimental stub，支援 fixture JSON 與 typed `missing_dependency` 回應，讓 Phase 1 不需要先建 GVHMR/WHAM conda env。
  - 新增 `scratch/test_alicia_world_motion_adapter.mjs`、`scratch/test_alicia_world_motion_fusion.mjs`、`scratch/test_world_motion_cli_stubs.mjs` 鎖定共同 contract、fusion 行為與 CLI stub。

- 推進 M20.4 Phase 2A GVHMR Adapter 邊界：
  - 新增 `docs/superpowers/plans/2026-06-18-m20-4-gvhmr-adapter-phase2a.md`，把本階段限定在 GVHMR checkout / demo command / static-camera / typed failure contract，不先猜 raw output parser。
  - `scripts/gvhmr_lift.py` 新增 `--gvhmr-root`、`--python-exe`、`--dry-run`，可組出官方 `tools/demo/demo.py --video=... -s` 命令；缺少 checkout、缺影片、dry-run、provider 失敗與 parser 尚未完成都會回非崩潰 JSON。
  - 擴充 `scratch/test_world_motion_cli_stubs.mjs`，鎖定 fixture 模式不退化、GVHMR dry-run command 形狀與 `-s` 靜態相機旗標。
  - 以本機 `micromamba` 建立 ignored 的 `conda_vm/gvhmr/env`，目前為 Python 3.10.20 base env；完整 GVHMR requirements / checkpoints 尚未安裝。

- 推進 M20.4 Phase 2B GVHMR 本機 bootstrap：
  - 新增 `scripts/gvhmr_env_check.py` 與 `scratch/test_gvhmr_env_check.mjs`，可檢查 `conda_vm/gvhmr/env`、GVHMR checkout、demo script、requirements、Python imports 與 checkpoint / SMPL body model 缺口。
  - 新增 `scripts/gvhmr_requirements_audit.py` 與 `scratch/test_gvhmr_requirements_audit.mjs`，在 pip install 前先掃出 Windows / CUDA 相容性風險。
  - 已 clone 官方 GVHMR 到 ignored `conda_vm/gvhmr/GVHMR`，目前 commit `6ec3ca3`；`gvhmr_lift.py --dry-run` 已可對官方 sample `docs/example_video/tennis.mp4` 組出絕對路徑 demo command。
  - 暫停直接安裝官方 `requirements.txt`：其中 `pytorch3d` 指向 `linux_x86_64.whl`，Windows env 不能安裝；`torch==2.3.0+cu121` / `torchvision==0.18.0+cu121` 也不適合公司 RTX 5060 Ti / CUDA 12.8 路線。
  - 目前 readiness：repo / demo / requirements / Python 3.10 env 已就緒；缺 `torch` / `cv2` imports、GVHMR/HMR2/ViTPose/YOLO checkpoints，以及 SMPL / SMPLX body model 權重。

- 安裝 GVHMR Windows/CUDA 12.8 conda env 主體依賴：
  - 在 ignored `conda_vm/gvhmr/env` 內安裝 `torch==2.11.0+cu128`、`torchvision==0.26.0+cu128`，CUDA smoke test 可看到 RTX 5060 Ti、CUDA 12.8、compute capability `(12, 0)`，並可完成 GPU matmul。
  - 安裝 GVHMR 主要 requirements：`numpy==1.23.5`、`timm==0.9.12`、`lightning==2.3.0`、Hydra、OpenCV、AV、Ultralytics、SMPLX、Wis3D、PyCOLMAP、`cython_bbox`、`lapx`、Jupyter 等；`chumpy==0.70` 需用 `--no-build-isolation` 才能避開舊 setup.py 的 build env 問題。
  - `pip check` 乾淨，核心 import smoke test 已過：`torch` / `torchvision` / `cv2` / `ultralytics` / `smplx` / `pycolmap` / `cython_bbox` / `lap` / `hmr4d`。
  - `scripts/gvhmr_env_check.py` 追加預設檢查 `pytorch3d` / `hmr4d`，並輸出 `missingImports`；目前真正剩餘 Python blocker 是 Windows 沒有可直接安裝的 `pytorch3d`。
  - 實跑 `gvhmr_lift.py` 官方 sample 會乾淨回 `provider_failed`，stderr 指向 `ModuleNotFoundError: No module named 'pytorch3d'`；另外仍缺 GVHMR/HMR2/ViTPose/YOLO checkpoints 與 SMPL / SMPLX body model 權重。

- 整理 `conda_vm` 可重建環境腳本：
  - `.gitignore` 改成繼續忽略 `conda_vm` 內的 env / cloned repo / binary / 權重，但允許追蹤 `*_build_conda_env.bat` 與 `*_requirements.txt`。
  - 新增 `micromamba_build_conda_env.bat`、`motionBERT_build_conda_env.bat`、`gvhmr_build_conda_env.bat`、`server_build_conda_env.bat` 與對應 requirements，讓新機器可從 `conda_vm` 入口重建 portable micromamba、MotionBERT、GVHMR、server env。
  - `run_server.bat` 現在優先使用 `conda_vm/server/env/python.exe` 執行 `server.py`，沒有 server env 時會提示先跑 `conda_vm/server_build_conda_env.bat` 並 fallback 系統 Python。
  - 已建立 ignored 的 `conda_vm/server/env`，server import smoke test 可載入 Flask、yt-dlp、MediaPipe、OpenCV、NumPy 與 `server.py`；`pip check` 乾淨。
  - 新增 `scratch/test_conda_env_build_assets.mjs`，鎖定 build assets 存在、可被 git 追蹤，且實際 env 路徑仍保持 ignored。

- 改用 server conda env 管理本機 server 啟停：
  - 新增 `scripts/stop_server.py`，以 Python 查 `netstat -ano` 找出指定 port 的 LISTENING PID，並用 `taskkill /F` 停止；支援 `--dry-run` 方便測試。
  - `stop_server.bat` 現在與 `run_server.bat` 一樣優先使用 `conda_vm/server/env/python.exe`，缺 env 時提示先跑 `conda_vm/server_build_conda_env.bat` 並 fallback 系統 Python。
  - 擴充 `scratch/test_conda_env_build_assets.mjs` 並新增 `scratch/test_stop_server_script.mjs`，鎖定 run/stop 都使用 server env，且 stop script 可安全 dry-run。

- 完成 Windows / CUDA 12.8 / RTX 5060 Ti 的 PyTorch3D source build 實測：
  - 先查 upstream 狀態：`facebookresearch/pytorch3d#1689` 的 Windows `long -> int64_t` 修補在目前 main 已不需要；`#1970` 仍是 CUDA 12.8 / RTX 50 系列編譯風險；`#2037` 是 modern packaging 修補但不是本次 CUDA crash 主因；第三方 MiroPsota index 有 `pt2.11.0cu128` wheel，但本次優先走本機 source build。
  - `conda_vm/gvhmr/env` 以 `torch==2.11.0+cu128`、CUDA 12.8、RTX 5060 Ti `sm_120`，從 `facebookresearch/pytorch3d` main commit `7f8a8a1` 成功編出並安裝 `pytorch3d 0.7.9`。
  - 踩雷紀錄：VS2026 / MSVC `14.51.36231` 會讓 `nvcc` 在 `cudafe++` 階段以 `0xC0000005 ACCESS_VIOLATION` 失敗；改用 VS2022 Community / MSVC `14.44.35207` 後可通過 67 個 extension object、link 與 install。
  - 成功參數：`DISTUTILS_USE_SDK=1`、`CUDA_HOME=C:\cuda\12.8`、`CUDA_PATH=C:\cuda\12.8`、`FORCE_CUDA=1`、`TORCH_CUDA_ARCH_LIST=12.0`、`NVCC_FLAGS=-allow-unsupported-compiler`、`MAX_JOBS=4`。
  - 驗證通過：`pytorch3d._C.cp310-win_amd64.pyd` 可 import，CUDA `pytorch3d.ops.knn_points()` 在 5060 Ti 上回傳 finite tensor；`scripts/gvhmr_env_check.py` 的 `torch` / `cv2` / `pytorch3d` / `hmr4d` imports 已全綠，剩 GVHMR/HMR2/ViTPose/YOLO checkpoints 與 SMPL/SMPLX body model 權重未補。

- 接上 M20.4 GVHMR asset gate 與 Lab 實驗入口：
  - 新增 `scripts/gvhmr_asset_check.py`，專門檢查 `gvhmr_siga24_release.ckpt`、HMR2、ViTPose、YOLOv8x、SMPL、SMPLX 六個必要 asset；缺任何一項都只回 `{ ok: false, missing: [...] }`，讓 UI 不會誤以為 GVHMR 可跑。
  - `server.py` 新增 `POST /api/capture/video/world-motion`，沿用 local video URL 限制，先跑 asset gate，再呼叫 `scripts/gvhmr_lift.py`；缺權重時回 `reason: "missing_assets"` 且不啟動 GVHMR subprocess。
  - `motion_capture_lab.html` 新增 `Run GVHMR World Motion` 實驗按鈕與 GVHMR status / yaw confidence / foot contact trace 摘要；成功取得 world motion 後，Pose Copier scrub/play sync 會透過 `AliciaWorldMotionFusion` 套用 root yaw 與 root translation。
  - `AliciaWorldMotionFusion` 追加 hips/root yaw quaternion 差值融合，保留 MotionBERT limb pose，但讓 GVHMR world yaw 真正影響 Alicia root，不只停在 metadata。

- 新增 M20.5 Orientation Alignment Layer 設計規格：
  - 新增 `docs/superpowers/specs/2026-06-18-m20-5-orientation-alignment-layer.md`，把下一階段限定為方向層 MVP：body yaw、head gaze、chest / shoulder reference-frame correction。
  - 明確不做 full SMPL retarget、不重寫 limb retarget、不破壞 `MotionController` / `LookAtController` 責任邊界；Orientation Layer 只能修 root / gaze / chest frame，不得直接覆蓋 Alicia 四肢骨頭 rotation。
  - 規格定義 orientation contract，包含 `bodyYawDegrees`、`headYawDegrees`、`headPitchDegrees`、`chestYawDegrees`、`shoulderRollDegrees`、confidence 與 `source` attribution，方便後續 fixture-first TDD。

- 完成 M20.5 Orientation Alignment Layer MVP 第一版：
  - 新增 `js/AliciaOrientationAlignment.js`、`js/AliciaHeadGazeEstimator.js`、`js/AliciaUpperBodyAlignment.js`，用 fixture-first TDD 鎖定 orientation contract clamp、source attribution、head gaze fallback 與胸肩小角度修正。
  - `AliciaMotionPreviewAdapter.previewPoseAtTimeMs()` 新增 `orientationTransform`，先生成原本 limb pose，再只修 chest / spine reference frame 與 `LookAtController.setPreviewGaze()`；測試鎖住 Orientation Layer 不直接改 Alicia 四肢骨頭 rotation。
  - Motion Capture Lab 新增 Orientation Layer / Body Yaw / Head Gaze / Chest Align read-only diagnostics，Pose Copier scrub/play sync 會同步估測並顯示方向層狀態。

- 新增 M20.6 Contact & Foot Lock Layer 設計規格：
  - 新增 `docs/superpowers/specs/2026-06-18-m20-6-contact-foot-lock-layer.md`，把下一階段限定為 soft foot lock MVP：footContact trace、planted foot lock、root translation smoothing、stride phase diagnostics。
  - 明確不做 full SMPL retarget、不做 full IK、不用 contact layer 直接覆蓋 Alicia 大腿 / 小腿 rotation；MVP 優先用 root / hips compensation 減少腳滑。
  - 規格定義 contact contract，包含 `contact`、per-foot confidence、`plantedFoot`、raw/smoothed root translation、root drift、stride phase 與 source attribution，並保留 GVHMR 缺失時的 skeleton fallback。

- 建立公司電腦 MotionBERT 本機環境：
  - 以 portable `micromamba` 建立 `conda_vm/motionBERT/env` prefix env，Python 3.10.20，並補上 MotionBERT sidecar 所需的 PyTorch、NumPy、PyYAML、EasyDict 等依賴。
  - 下載官方 Hugging Face `FT_MB_lite_MB_ft_h36m_global_lite/best_epoch.bin` checkpoint 到 MotionBERT 預設路徑，讓 `server.py` 的 real MotionBERT readiness checks 可找到 env、repo、config、checkpoint 與 sidecar。
  - 公司 RTX 5060 Ti 是 `sm_120`，`torch+cu118` 會出架構不相容警告；改用 `torch 2.11.0+cu128` 後，CUDA tensor matmul 與 `scripts/motionbert_lift.py` sample smoke test 均可用 `device: cuda` 完成。

- 修正 Workbench 首頁入口漏掛 Motion Capture Lab：`index.html` 與相容入口 `portal.html` 的首屏按鈕與 Motion Mining 卡片都加入 `motion_capture_lab.html`，並擴充 `scratch/test_workbench_portal.mjs` 鎖定入口 contract。

- 修正 Motion Capture Lab Alicia preview 小腿 retarget 角度：
  - 根因是 `AliciaMotionPreviewAdapter.legOffsets()` 的 lower leg lateral rotation 仍沿用全腿 / 大腿方向，遇到膝蓋在外、腳踝回內的姿勢時，小腿會繼續往外甩。
  - lower leg 現在用 `knee -> ankle` segment 的 x 方向決定左右旋轉，缺少 knee landmark 時才 fallback 全腿向量；新增 `bent_knee_shin_trace` regression，鎖定小腿會跟 shin segment 回內。
  - 再收斂腿部 lateral retarget 係數與角度上限，避免寬腳踝 skeleton 在 Alicia preview 中被放大成過度劈腿；`leg_spread_trace` 現在鎖定上腿可見開腿但不可 over-abduct、小腿 lateral rotation 也有上限。
  - 依實機 preview 視覺再將腿部 lateral stance 係數與 clamp 下修 10%，讓 Alicia 開腳程度更接近裙裝角色可接受範圍。

- 新增 Alicia body-proportion skeleton retarget layer：
  - 新增 `js/AliciaSkeletonRetargeter.js`，把來源影片 / MotionBERT skeleton 視為動作意圖，先正規化成 Alicia-local 身材比例骨架，再交給 `AliciaMotionPreviewAdapter` 產生 preview bones。
  - retargeter 使用 Alicia rig profile 的骨長，並以 two-bone chain 保留 wrist / ankle endpoint 意圖與 elbow / knee bend plane，避免拍攝者身高、腿長、手長或 skeleton scale 漂移直接放大到 Alicia。
  - `AliciaMotionPreviewAdapter` 現在只用 raw source hips 保留 root 位移，手腳 rotation 改吃 Alicia-normalized landmarks；upper arm Y twist 改左右鏡像，讓左右手基準 pose 對稱。
  - 新增 `scratch/test_alicia_skeleton_retargeter.mjs`，並擴充 `scratch/test_motion_clip_exporter.mjs`，鎖定高個子 / 矮個子 / 長手長腿來源 retarget 後骨長與 preview rotation 都會收斂。

- 新增 Alicia body orientation / yaw estimator：
  - 新增 `js/AliciaBodyOrientationEstimator.js`，以肩寬/髖寬投影、左右肩 / 髖 z order、臉部可見度與腳踝 z order 推估 `facing`、`yawDegrees` 與 `confidence`。
  - Motion Capture Lab preview 現在會在 `normalizeSkeletonToAlicia()` 前先估 body yaw，將側身 source skeleton 反向旋回 Alicia front space 做 limb retarget，再把 yaw 加到 Alicia hips/root rotation。
  - 新增 `scratch/test_alicia_body_orientation_estimator.mjs`，並補強 retargeter / preview exporter regression，鎖定側身走路不再把前後腳誤解成大幅左右開腳，且 Alicia root 會真的轉向。

- 強化 Motion Capture Lab Skeleton extraction 進度回饋：
  - `Extract Skeleton From Video` 現在會顯示進度條、目前階段、細節 log 與成功 / 失敗收尾狀態；等待後端單次 API 回應期間以 client-side heartbeat 標示 MediaPipe extraction、MotionBERT depth lift 與等待結果。
  - 回應後會顯示實際 skeleton frame count、pose mode、depth source 與 lead foot 等細節，避免長時間抽取時不知道流程卡在哪一步。

- 修正 Alicia 大腿 / 膝蓋 retarget 對齊：
  - `AliciaMotionPreviewAdapter.legOffsets()` 現在有 knee chain 時會讓 upper leg lateral rotation 主要跟 `hips -> knee`，只有在 knee 與 ankle 同方向時才讓 `hips -> ankle` 補少量 stance。
  - 新增 `knee_dominant_leg_trace` regression，鎖定腳踝外伸但膝蓋往內/靠身體時，大腿不會被 ankle endpoint 拉成過度外開，小腿仍跟 `knee -> ankle` 方向。

- 新增 Motion Capture Lab Pose Copier 同步主線：
  - 右側預覽改為 `Alicia Pose Copier Preview`，新增 `Pose Copier / Walk Extractor` 模式；Pose Copier 會在影片 scrub、seek 與播放中同步目前 skeleton frame 到 Alicia 單幀姿勢，不再只依賴 walk loop preview。
  - `AliciaMotionPreviewAdapter` 新增 `previewPoseAtTimeMs()`，可找最近 skeleton frame 並產生 Alicia 單幀 retarget pose；`MotionController` 新增 `holdCustomPose()`，用 `custom_pose` 狀態維持該姿勢而不播放動畫時間軸。
  - 保留原本 Walk Extractor 的 `walk_style_v1` 匯出與 preview，下一階段可在 Pose Copier 基礎上接 `Record Synced Pose Clip -> Smooth / Normalize -> Export Alicia Motion Clip`。

- 修正 M21.0 3D lifted skeleton 對齊後 Alicia preview 手臂仍不跟的問題：
  - 根因在 `AliciaMotionPreviewAdapter` 的 skeleton trace retarget，而不是 MotionBERT；原本手/肘越往上，upper arm `z` offset 反而把 Alicia 往自然下垂方向推，且沒有輸出 shoulder 軌。
  - `joint_chain_preview` 現在會輸出 `leftShoulder/rightShoulder` keyframe，並把 arm elevation / lateral reach 轉成上舉方向的 upperArm offset，讓抬手到頭旁邊的 skeleton trace 能反映到右側 Alicia preview。
  - 新增 regression case `raised_arm_trace`，鎖定手腕抬高時左右 upper arm quaternion 會跨離 down-pose 方向，避免右側再次退回 generic walk / 手臂不跟的狀態。

- 修正 Alicia 手在人物前方時仍停在身側：
  - `AliciaMotionPreviewAdapter.armOffsets()` 現在會把 wrist / forearm 的 near-camera z 與 cross-body reach 納入上臂前伸與側掛解除；當手腕已在人物前方但 elbow 仍接近身側時，上臂也會離開自然下垂姿勢。
  - 前伸補償只套在低位 / 胸前手勢，避免破壞既有手靠近頭部時 upper arm 側向旋轉被中和的修正。
  - 新增 `front_hand_cross_body_trace` regression，鎖定右手在身體前方時 Alicia right upper arm 會跟出來，lower arm 仍維持向 hand pose 彎曲。

- 修正 Alicia 左前臂彎折方向不對：
  - `AliciaMotionPreviewAdapter.armOffsets()` 的 lower arm side roll 不再對 `elbow -> wrist` 的 x 方向取絕對值，改成保留內折 / 外伸方向，避免左手往頭側或身側彎時被套成同一個固定 roll。
  - 新增 `left_forearm_direction_trace` regression，鎖定同一個左 elbow 位置下，wrist 在內側與外側時 Alicia leftLowerArm 會產生相反側向彎折。

- 修正 Alicia 低位側伸手前臂過度下折：
  - 針對影片 `xc-YZjU4xOs` 約 1.87s 的側伸手姿勢，`leftShoulder -> leftElbow -> leftWrist` 接近同方向往外延伸時，Alicia 原本會把 lower arm bend 放大成明顯下垂。
  - `AliciaMotionPreviewAdapter.armOffsets()` 現在只在手低於肩、上臂與前臂同方向往外側延伸時降低 elbow flex，保留頭上彎手與胸前跨身手的彎折。
  - 新增 `side_reach_lower_arm_trace` regression，鎖定低位側伸手會維持較接近伸直的前臂角度。

- 修正 Alicia 手交叉無法跟上 skeleton：
  - 針對影片 `Ko1zDenQA7Y` 約 6.27s 的雙手交叉姿勢，skeleton 的 wrist 已跨過 chest center，但 Alicia upper arm 仍留在身體兩側。
  - 根因是 `AliciaMotionPreviewAdapter.armOffsets()` 用固定 left/right x 方向判斷 cross-body reach，遇到影片 / normalized skeleton 的左右座標方向相反時會把同側伸手當交叉、真正交叉手反而沒有 across-body 補償。
  - cross-body reach 現改用 shoulder 相對 torso center 的實際位置判斷，不再依賴 hard-coded side；新增 `crossed_arm_trace` regression，鎖定 wrist 跨胸時 upper arm 會比同側 wrist 更往胸前收。
- 針對 `https://www.youtube.com/shorts/fRcWSuVjjfc` 修正 Alicia skeleton trace 精準度：
  - 實測該片 real MotionBERT 可產生 92-frame `3d_lifted` trace，但 `depthConfidence/frontBackConfidence` 只有約 0.07，因此前後腳/前後手不適合硬做高信心判斷。
  - 新增 bent-hand-near-head regression：當 wrist 已高過 shoulder、elbow 仍低於 shoulder 時，forearm raise 也會中和 Alicia upperArm 的 down-pose 側向旋轉，改善手靠頭/彎手動作。
  - `torsoOffsets` 改用 chest-to-hips screen angle 估 torso roll，並新增 `hips` rotation keyframe，讓斜身 skeleton trace 能驅動 Alicia hips/spine/chest，不再只有手腳動、身體仍直挺。

- 新增 M21.0 real MotionBERT 3D Lift 整合：
  - 在 `conda_vm/motionBERT/` 建立本機 MotionBERT PoC 環境，改用 CUDA 11.8 PyTorch，並下載官方 `FT_MB_lite_MB_ft_h36m_global_lite/best_epoch.bin` checkpoint。
  - 新增 `scripts/motionbert_lift.py` sidecar，將 Alicia canonical 2D skeleton sequence 轉為 H36M 17-joint input，載入 MotionBERT checkpoint 後輸出 3D lifted z，不產生影片、不做 VRM bone retarget。
  - `/api/capture/video/skeleton` 的 `enable3dLift` 改為先嘗試 real MotionBERT；成功時標示 `depthSource: "motionbert"` 與 `MotionBert3DLiftSubprocess`，非 strict 模式不可用時才明確 fallback 到 `motionbert_poc`，strict 模式則回 503。
  - `walk_style_v1.metadata.motionBert` 保留 real/fallback 狀態，右側 Walk Style Summary 新增 MotionBERT 欄位，讓實際是否使用真 BERT 一眼可辨。
  - 中間 Skeleton Analysis 新增 `2D / 3D` 雙模式：2D 保留原平面分析，3D 模式以 canvas 投影 MotionBERT lifted skeleton，可用滑桿或拖曳旋轉，並用黃色/藍色深度顏色顯示 near/far。
  - 新增 MotionBERT mini summary 與 `Show MotionBERT 3D Skeleton` debug panel，顯示 Lead Foot、Depth Confidence、Viewpoint 與目前 frame 的 lifted joint `{x,y,z}` JSON，方便確認影片 -> 2D pose -> 3D lift -> WalkStyleExtractor 鏈路。

- 新增 M21.0 MotionBERT 3D Lift PoC sidecar：
  - 保留 M20.3 Walk Style Extractor 主線，不做 MotionBERT -> VRM bone retarget；MotionBERT PoC 只負責補 Z 軸語意，供 WalkStyleExtractor 判斷前後腳與 depth confidence。
  - `/api/capture/video/skeleton` 新增 `enable3dLift: true` 路徑，會在 2D/MediaPipe pose sequence 後套用 `MotionBert3DLiftPoc` metadata，輸出 `poseMode: "3d_lifted"`、`depthSource: "motionbert_poc"`、`viewpoint`、`frontBackConfidence` 與 `leadFoot`。
  - `WalkStyleExtractor` 若 sequence 有 z / 3D lift metadata，會用 ankle/knee z 推估 lead foot 與 `frontBackConfidence`；沒有可用深度時維持 2D heuristic fallback。`confidence` 保留既有 `overall/legs/arms`，並新增 `trackingConfidence/depthConfidence`。
  - `walk_style_v1` export 以 additive 欄位保留相容性：新增 `poseMode`、`viewpoint`、`frontBackConfidence`、`leadFoot` 與 `metadata.poseMode/depthSource`，不輸出逐骨頭 mocap。
  - Skeleton Canvas 的深度 badge 從 `front/back` 改成 `near/far + %`，低於 0.6 顯示 `uncertain`；右側 Summary 補 `Pose Mode`、`Depth Source` 與 `Lead Foot`。

- 修正 M20.3.9 Walk Style Preview 來源不透明：
  - 根因是 `motion_capture_lab.html` 雖然在 preview 前把 extract 出來的 `previewFrames` 掛到 `walk_style_v1`，但 `AliciaMotionPreviewAdapter.previewClip()` 對 `walk_style_v1` 會先走 `AliciaWalkGenerator`，導致右側看起來像 generic Alicia walk，而不是目前 extract skeleton 的 trace。
  - `AliciaMotionPreviewAdapter` 改成 `walk_style_v1 + previewFrames` 時優先播放 extracted skeleton trace，沒有 frame 時才 fallback 到 Alicia Walk Generator；正式 export 仍保持 `walk_style_v1`，不把 skeleton frames 寫進 runtime style JSON。
  - 右側 Walk Style Summary 新增 `Preview Source`，preview 後會明確顯示 `Extracted skeleton trace` 或 `Alicia walk generator`，避免把參數化生成誤認成影片逐格 retarget。
  - 擴充 `scratch/test_walk_style_extractor.mjs` 與 `scratch/test_motion_capture_lab.mjs`，鎖定 skeleton trace 優先序與 UI source label。

- 新增 M20.3.8 Motion Capture Lab 新版 Walk Style Extractor 介面：
  - `motion_capture_lab.html` 改成新版三步驟工作流：`Input Source`、`Walk Cycle Analysis`、`Alicia Walk Preview`，主畫面正式呈現為 Walk Style Extractor，不再以 Full Mocap / Motion Clip 為主敘事。
  - 左側保留 YouTube URL、Skeleton JSON、影片預覽、影片資訊與單段 Capture Range；進階的 Video file / Webcam / VRMA / source type 收進 `Advanced Debug`，讓主要流程更乾淨。
  - 中間新增 `Walk Parameters (Extracted)` 面板，直接顯示 `stride`、`cadence`、`armSwing`、`hipBob`、`bounce`、`bodyLean`、loop range 與 confidence，並把 phase marker 表單降為 debug 區塊。
  - 右側新增 Walk Style Summary、preview speed、refresh preview、`Export Walk Style (walk_style_v1)` 與 collapsible JSON viewer；`previewSpeed` 會作為 Alicia Walk Generator 的預覽倍率，不改寫正式 export 參數。
  - 擴充 `scratch/test_motion_capture_lab.mjs` 鎖定新版 UI contract、面板資料同步函式與 preview controls，並保留既有 YouTube / range / skeleton / Alicia preview 流程測試。

## 2026-06-17

- 新增 M20.3.7 Walk Style Extractor 轉向：
  - 將 M20.3 主線從「Video Skeleton Motion Trainer / 逐骨頭 retarget」收斂成「Walk Style Extractor」：正式輸出改為 `walk_style_v1`，不再把 shoulder / wrist / ankle 等點硬轉成 VRM 骨頭角度。
  - 新增 `js/WalkStyleExtractor.js`，從 Pose Sequence、Cycle Detector 與 Phase markers 估算 `stride`、`cadence`、`armSwing`、`hipBob`、`bounce`、`bodyLean` 與 confidence，保留對低品質影片、遮擋、腳看不清楚、鏡頭角度不同的容錯。
  - 新增 `js/AliciaWalkGenerator.js`，由 `walk_style_v1.parameters` 生成 Alicia-style procedural custom animation；`AliciaMotionPreviewAdapter` 支援 `walk_style_v1` 並回報 `walk_style_generator`。
  - `motion_capture_lab.html` 的正式 export/preview 改走 `walk_style_v1` / Alicia Walk Generator；既有 `motion_clip_v1` 與 joint-chain retarget 保留為 legacy/debug，不再作為 M20.3 的主產品承諾。
  - 新增 `scratch/test_walk_style_extractor.mjs`，並調整 `scratch/test_motion_capture_lab.mjs`，鎖定 Walk Style contract、Alicia generator 行為與 lab page 主線。

- 新增 M20.3.6 Motion Capture Lab joint-chain retarget：
  - 釐清目前精度瓶頸已從 video-to-skeleton 轉到 skeleton-to-VRM retarget；原本 3D preview 只用 shoulder-wrist、hips-ankle endpoint 估 Euler 角度，側身、手腳前後交錯時會失真很大。
  - `server.py` 的 MediaPipe canonical conversion 新增 optional `leftElbow`、`rightElbow`、`leftKnee`、`rightKnee`，不破壞既有 9-point skeleton schema，但新抽影片可保留二段肢體資訊。
  - `motion_capture_lab.html` 的 Skeleton Canvas 會畫 elbow/knee 二段骨架；Alicia preview status 會顯示 `joint_chain_preview` 或 `endpoint_preview`，方便判斷目前是不是用到新資料。
  - `AliciaMotionPreviewAdapter` 改成優先以 shoulder-elbow-wrist、hips-knee-ankle joint-chain 推 upper/lower arm/leg，並保留舊 endpoint fallback 給舊 skeleton JSON。
  - 擴充 `scratch/test_video_skeleton_api.py`、`scratch/test_motion_capture_lab.mjs`、`scratch/test_motion_clip_exporter.mjs`，鎖定 elbow/knee 輸出、Canvas 二段骨架，以及 elbow/knee 變化會實際改變 3D custom animation quaternion。

- 新增 M20.3.5 Motion Capture Lab skeleton depth cue：
  - 中間 Skeleton Cycle Canvas 改成帶深度語意的 2.5D 檢視：越靠近 camera 的點/骨段越暖色、越大、越不透明；越遠的點/骨段越冷色、越淡。
  - 新增手腕與腳踝的 `front` / `back` / `level` badge，分別以 wrist vs shoulder、ankle vs hips 的 z 差判斷，讓 range 調整時能快速看出手腳在人物前方或後方。
  - 擴充 `scratch/test_motion_capture_lab.mjs` 鎖定 depth helper、depth marker、front/back badge 與 canvas renderer contract。

- 修正 M20.3.4 Motion Capture Lab Alicia preview 固定不變：
  - 根因是 `AliciaMotionPreviewAdapter.previewClip()` 只呼叫內建 `motion.play('walk_cycle')`，完全沒有使用 `motion_clip_v1.keyPoses`；因此 range、phase 與 export JSON 有變，但右側 3D preview 永遠播放同一套固定程序步態。
  - `AliciaMotionPreviewAdapter` 改成優先將 `keyPoses` 轉成 `motion.playCustom(...)` 可播放的 custom animation，包含 hips position、torso、arms 與 legs 的粗略 retarget；沒有 custom runtime 時才 fallback 內建 walk cycle。
  - `Preview Walk Cycle` 按鈕改成每次都從目前 UI 重新 `exportCurrentClip({ silent: true })`，避免沿用舊的 `state.clip` cache，造成調整 start/end/phase 後 preview 還是舊片段。
  - 進一步修正手臂高舉漏失：preview now 會在暫時 clip 附上 loop 區間內的 dense skeleton frames，不只吃 8 個 phase key poses；手腕高於肩膀、離肩膀越遠時會更明顯推動 upper arm rotation，讓影片中手舉起來能反映到 Alicia 3D preview。
  - 擴充 `scratch/test_motion_clip_exporter.mjs` 與 `scratch/test_motion_capture_lab.mjs`，鎖定 custom preview adapter 與 preview 重新 export 行為。

- 新增 M20.3.3 Motion Capture Lab 單段影片範圍抽取：
  - `motion_capture_lab.html` 新增 Capture Range 控制面板，支援 start/end range slider、毫秒輸入，以及用目前播放位置快速設定起點/終點。
  - `Extract Skeleton From Video` 會把 `startMs/endMs` 一起送到 `/api/capture/video/skeleton`，只抽該單段走路片段；抽完後既有 cycle range 會落在該段 skeleton 的首尾時間。
  - 中間 Skeleton Cycle 欄位縮小，`skeletonPreviewCanvas` 高度下修，讓左側影片選段與右側 export 成為主要操作區。
  - `server.py` 新增影片範圍驗證與 OpenCV seek：`endMs <= startMs` 會在進 extractor 前回 400，MediaPipe 只處理指定時間區間。
  - 擴充 `scratch/test_motion_capture_lab.mjs` 與 `scratch/test_video_skeleton_api.py`，鎖定 UI contract、range 參數送出與 invalid range 防護。

- 新增 M20.3.2 Motion Capture Lab video-to-skeleton extractor：
  - 修正 YouTube 來源 UX 斷點：使用者不需要自備 Skeleton JSON，`motion_capture_lab.html` 新增 `Extract Skeleton From Video`，會把目前 YouTube cache 影片送到 `/api/capture/video/skeleton`，回傳後直接灌入既有 Skeleton Cycle / Motion Clip export 流程。
  - `server.py` 新增本機影片 URL resolver、MediaPipe/OpenCV skeleton extractor、canonical landmarks mapping 與 `/api/capture/video/skeleton`；目前先支援 `capture/youtube/*.mp4`，本機 browser blob 影片待後續 upload endpoint。
  - `requirements.txt` 補齊並 pin `numpy`、OpenCV、MediaPipe、JAX/ML dtypes，避免姿態偵測依賴把既有 TensorFlow/Scipy 環境拉壞。
  - 新增 `scratch/test_video_skeleton_api.py`，擴充 `scratch/test_motion_capture_lab.mjs`，並用 `local_assets/capture/youtube/LVqSKQtfU8M.mp4` smoke 驗證實際可抽出 65 個 skeleton frames。
  - 修正 Skeleton Preview 判讀誤差：Canvas 原本永遠畫第一格，會與左側影片播放時間不同步；現在依 `videoPreview.currentTime` 選最近的 skeleton frame，並加上骨架連線與 frame time 標示，避免把不同時間點拿來比較。

- 新增 M20.3.1 Motion Capture Lab YouTube 來源：
  - `motion_capture_lab.html` 新增 YouTube URL source，輸入網址後呼叫本機 `/api/capture/youtube`，成功後把回傳的 local video URL 接回既有 `videoPreview` 流程。
  - `server.py` 新增 YouTube URL validation、`yt-dlp` 本機下載 wrapper、`local_assets/capture/youtube/` cache 與 `/capture/youtube/<filename>` 安全檔案 route；下載素材維持 local-only，不進 git。
  - 新增 `scratch/test_youtube_capture_api.py`，並擴充 `scratch/test_motion_capture_lab.mjs` 鎖定 UI/API contract 與 video source cleanup 行為。

- 新增 M20.3 Motion Capture Lab：
  - 建立 `motion_capture_lab.html` lab-only 捕捉頁，串接 Video/Webcam/Skeleton JSON/VRMA 來源入口、Skeleton Preview、Cycle Detection、Alicia Preview 與 Motion Clip export；頁面保持 body no-scroll、三欄面板內部捲動，避免中間預覽高度誤判。
  - 新增 Motion Capture 資料契約與 adapter：`MotionCaptureTypes`、`SkeletonSequenceAdapter`、`PoseEstimatorAdapters`、`MotionCycleDetector`、`MotionClipExporter`、`AliciaMotionPreviewAdapter`，先完成 deterministic Skeleton JSON -> Cycle Detection -> Key Pose Extraction -> `motion_clip_v1` -> Alicia Preview adapter 路徑。
  - 新增 `motions/capture_samples/walk_reference_001.json` 作為 9-frame walk reference sample，支援 Contact/Down/Passing/Up 八相位 seed 與 `walk_cycle_001` export。
  - Alicia preview 維持 optional：VRM binary 仍是 local-only，不簽入 repo；頁面會先檢查 `models/mascot.vrm`，缺本機模型時停用 preview 並保留 Skeleton JSON export 完整可用。
  - 修正 lab source 切換時的 webcam stream cleanup：重新啟動 webcam 或切換到 video file 前會停止既有 `MediaStreamTrack`，避免攝影機在頁面 session 中殘留啟用。
  - 補齊 M20.3 regression tests：資料契約、Skeleton JSON adapter、pose estimator adapter registry、cycle detector、motion clip exporter、preview adapter 與 lab page contract；測試涵蓋 malformed input、missing model fallback、retarget hint fallback、missing frame marker 與 sample -> seed -> export 行為。

- 新增 M20.2 Motion Quality Tuner：
  - 擴充 `HumanMotionLayer.configure()`，加入 `motionIntensity`、`breathingAmplitude`、`weightShiftAmplitude`、`shoulderRelax`、`headDrift`、`gestureEase`、`gestureDuration`、`idleAsymmetry` 等可選參數，預設倍率維持 1，未啟用 humanization 時不改 production default。
  - 強化 idle overlay：Level 1 呼吸連動 spine/chest/hips/shoulders，Level 2 加入重心轉移、head/neck drift 與左右肩/手腕/hips 的不對稱微動，避免站姿完全鏡像死僵。
  - 重做 `touch_face` 與 `stretch` 手勢 envelope，改成 anticipation / action / recovery 三段式，並讓 stretch 串起胸口、肩膀與頭部連動。
  - 在 `pose_training_lab.html` 新增 Motion Quality Tuner panel，可即時調整 motion intensity、呼吸、重心、肩頸、頭部、手勢 easing/時長與 idle asymmetry；Stop Playground 仍走 `disableHumanization()` 回復原 idle 管線。
  - 修正 `pose_training_lab.html` 初始 preview camera framing：Lab 載入 VRM 後會覆寫成更低、更遠的全身視角，避免沿用 core 預設近距離相機時只看到頭頂，並讓 Alicia 盡量落在畫面中央。
  - 修正 Pose Training Lab layout：鎖定 `html/body` 為 viewport 高度並關閉 document-level scroll，讓左右面板各自滾動，中間 WebGL stage 不再被右側內容撐高而誤判人物位置。
  - 新增 Pose Training Lab Click-to-Select Bone：在 Lab canvas 點擊 Alicia 身體部位時，會將對應骨骼 world position 投影為熱區並自動切換右側 `boneSelect` 與骨骼 slider；此功能只作用於 Lab，不修改 `VrmMascot` core public API。
  - 擴充 `scratch/test_human_motion_layer.mjs` 與 `scratch/test_pose_training_lab.mjs`，驗證調參倍率、idle 不對稱、gesture phase、stretch 連動與 lab UI contract。

- 新增 M21 Scene Object Interaction Demo Adapter：
  - 新增 `js/SceneObjectAdapter.js`，提供 `registerObject()`、`listObjects()`、`getObject()` 與 `perform()`，支援 deterministic listing、duplicate guard、replace、unknown object / unknown verb 安全回傳，以及 callback dispatcher。
  - 升級 `demo.php` 的 Alicia Scene Playground，註冊 `cake`、`release_box`、`warning_probe` 三個 3D prop 物件，並加入 DOM-only `asset_manifest_panel` 與 `terminal_panel`，先在 demo 層驗證 object + verb 語意模型。
  - 將 toy card click flow 改成先呼叫 `sceneObjectAdapter.perform()`，再映射到既有 `AutoDirector.runEvent()` story beat；若 adapter 無法解析則 fallback 原本 topic 行為。
  - 新增 `focus` 的 demo-only focus-only 分支，只做 scene focus / gaze，不觸發完整演出；蛋糕完整生日演出改以 `eventId: birthday_cake` 明確鎖定，避免一般 inspect/focus 誤觸發 celebration。
  - 鎖定 Adapter Contract：`SceneObjectAdapter` 是 demo-first contract，不依賴 STEP、不修改 `VrmMascot` core；`perform()` 失敗一律回 `{ ok: false }`，`focus` 作為低風險共通 verb，`birthday_cake` 以 `eventId` 明確綁定 story beat，避免後續 topic 分歧。
  - 新增 `scratch/test_scene_object_adapter.mjs`，並擴充 `scratch/test_showcase_pack.mjs`，確認 demo 引入 adapter、註冊至少三個物件、卡片點擊走 `adapter.perform()`、cake celebrate 對應 birthday cake story beat，且不修改 `VrmMascot` core default behavior。

- 新增 M20.1.7 Scene Playground Integration 官方展示頁整合：
  - 升級 `demo.php`，在 Alicia 載入後自動啟用進階 Level 4 擬人化行為（眨眼、呼吸微動、重心位移與自動手勢）。
  - 在 `ScenePropLayer` 中加入程序化 `birthdayCake` 互助道具，包括粉紅蛋糕體、白色奶油層、黃色蠟燭及具備隨機抖動/縮放動畫效果的 `Flame` 火焰網格（MeshBasicMaterial）。
  - 於 `ToyRoomStory` 中新增 `birthday_cake` 生日慶祝事件（Chapter 6），並在 `AutoDirector.runEvent()` 中實作專屬腳本演出序列（gaze look-at -> thinking 表情 -> 觸發 touch_face 手勢 -> 觸發 stretch 手勢 -> 成功喜悅表情與吹蠟燭對白）。
  - 於 HUD 面板中央上方新增精美的 `toy-card cake` 按鈕，點擊可直接觸發慶祝劇情。
  - 將前端自動導演 `AutoDirectorLite` 整合進 `demo.php` 背景動畫循環，於劇本序列執行期間（`isExecuting`）自動暫停排程器，並在手勢觸發時重設冷卻時間（`notifyManualGesture`），確保自然無衝突的活人感演出。
  - 擴充 `scratch/test_showcase_pack.mjs` 自動化整合測試，驗證 `AutoDirectorLite` 引入、Level 4 擬人化調用、蛋糕道具構造與火焰動畫查詢、生日劇本與手勢序列、以及確保未修改任何 core production defaults。

- 新增 M20.1.6 Auto Director Lite 模擬自動導演：
  - 新增 `js/AutoDirectorLite.js` 模組，作為純前端的自動導演排程器，負責管理手勢觸發間隔（Touch Face 90秒、Stretch 180秒）、冷卻時間（8秒）、觸發資格校驗與 Tie-breaker（兩者皆到期時 Stretch 優先且重設 Touch Face）等邏輯。
  - 升級 `pose_training_lab.html`，在擬人化行為遊樂場中加入「啟動自動導演」勾選框，並提供即時 HUD 狀態監測面板，顯示運行狀態、觸發資格、上次動作、倒數計時及冷卻時間。
  - 串接遊樂場控制邏輯，停止遊樂場預覽時自動停用自動導演並清空所有計時器；手動測試手勢時通知排程器以重設計時與冷卻時間。
  - 新增 `scratch/test_auto_director_lite.mjs` 自動化測試，驗證不同擬人化層級、各項觸發資格條件、冷卻時間限制、Tie-breaker 優先權重與重設行為；同步擴展 `scratch/test_pose_training_lab.mjs` 確保 HTML 頁面包含自動導演 DOM 元素及相關腳本契約。

- 新增 M20.1.5 Human Motion Playground 擬人化行為遊樂場：
  - 新增 `js/HumanMotionLayer.js` 模組，掌管呼吸微動（Level 1）、重心位移（Level 2）及可手動觸發的摸臉（Level 3）與伸展（Level 4）手勢。
  - 調整 `MotionController.js`，使內建程式化呼吸微動可受 `#idleMicroMotionEnabled` 控制，避免與擬人化行為層疊加。
  - 調整 `VrmMascot.js`，引入 `HumanMotionLayer` 並提供 `enableHumanization()`、`disableHumanization()` 與 `triggerGesture()` 頂層 API。
  - 升級 `pose_training_lab.html`，於右側控制面板加入「擬人化行為遊樂場 (Playground)」區塊，包含 L0-L4 模擬層級切換、眨眼/呼吸/重心/摸臉/伸展狀態指示燈，以及手動測試手勢與停止預覽功能。
  - 新增全套自動化測試 `scratch/test_human_motion_layer.mjs`，驗證各擬人層級下的骨骼位移行為與動作/VRMA 限制；同步升級 `scratch/test_pose_training_lab.mjs` 確保 DOM 與 API 連接契約完整。

- 新增 M20.1 Pose Training Lab 姿勢微調與評分系統：
  - 新增 Pose Library，並將首個自然站姿種子檔案存入 `motions/poses/standing/stand_relaxed_001.json`。
  - 實作本機 Pose Library API (`GET /api/pose-library` 與 `POST /api/pose-library`)，具備自動遞迴掃描目錄、自動生成/重寫 `pose_library_manifest.json`、安全 Slug ID、合法分類與路徑防穿越校驗功能。
  - 新增 `pose_training_lab.html` 工具，整合 VrmMascot (Three.js/GLTFLoader/OrbitControls/three-vrm) 提供即時 3D 模型預覽、關節角度與 Hips 位移調整滑桿、鏡像模式、Static QA 姿勢檢核、擬人化層級設定及 Runtime QA 欄位預覽。
  - 建立全套自動化驗證測試：包含 `scratch/test_pose_library.mjs` (校驗 Preset 格式與 MotionController 相容性)、`scratch/test_pose_training_lab.mjs` (校驗網頁 DOM 與 API 連接契約) 以及 `scratch/test_pose_library_api.py` (校驗 GET/POST、不合法分類與路徑穿越防護)。
- 新增 v0.1.11 Alicia Showcase 程序步態修正：`walk` / `walk_cycle` 改走 MotionController 內建 procedural gait，公開展示不再依賴 raw Mixamo walking VRMA 直接播放。
- 保留 v0.1.10 的 Mixamo VRMA retarget alias 修正作為研究與 Motion Mine 能力，但 `AliciaStageWalker.moveTo()` 不再預載 `walk_cycle` VRMA，避免 raw retarget 座標差異造成骨架扭曲。
- 新增 regression test：確認 `walk_cycle` 不啟動 VRMA mixer，且 upper/lower legs 與 feet 會隨時間變化，避免回到只有 scene root 位移的滑步狀態。
- 新增 v0.1.12 Alicia Showcase runtime lower-body lock：非 locomotion VRMA 只 retarget 上半身，`punch_short` / warning / wave / presenting 不再讓 raw VRMA 的 hips、legs、feet track 把腳帶飛。
- 新增 regression test：`walk_cycle` 仍可保留 Mixamo leg tracks，`punch_short` 會濾掉 hips / legs / feet，只保留 spine / arms。
- 新增 v0.1.13 Alicia Showcase safe runtime motion：核心語意動作不再透過 `getVrmaUrlForName()` 解析 raw VRMA，`demo.php` 的 custom showcase 動作也移除 `vrmaMap` 直播放，統一使用程序 pose / MotionClips / safe custom animation。
- 明確切開素材層與演出層：raw VRMA 只留給 Motion Mine / Lab 預覽與後續 recipe 生產，不直接接公開 demo runtime，避免手臂跑到背後或下半身偶發失控。
- 新增 v0.1.14 Alicia StageWalker 面向修正：`moveTo()` 接受互動物件 `faceWorld`，移動時以目標物件方向決定 root yaw，並用 shortest-angle interpolation 平滑轉身。
- 3D root 位移改以 `distance3d` 觸發 `walk_cycle`，避免短距離場景位移只有 root 平移、腳沒有步態。
- 新增 v0.1.15 Alicia StageWalker 倒退走修正：`facingRotationFor()` 改用 `rootBaseRotationY + atan2(dx, dz)` 的完整 2D 目標向量 yaw，補上目標在角色後方時的 180 度轉向。
- 3D walk 啟動門檻降低到 `distance3d > 0.006`，減少短距離 root 位移但腳不動的觀感。
- 新增 v0.1.16 Alicia StageWalker 起步轉身修正：walking 模式下 rotation 先行、position 延後，避免轉身與位移同時開始時仍像背對目標倒退滑行。

## 2026-06-16

- 從 `D:\mytools\my_yolo_train_tool\my_vrm_mascot` 拆成獨立專案，移到 `D:\mytools\my_vrm_mascot`。
- 同步搬移 Alicia / VRM mascot 相關 `scratch` 測試與 `docs/superpowers` 規格、計畫文件。
- 新增獨立專案用的 `requirements.txt` 與 `.gitignore`，讓後續不需要依附 YOLO 訓練工具環境。
- 釐清資料狀態：repo 內實體 VRMA 是 11 支；172 是 motion profile / manifest 層的採礦資料，第三方外部 VRMA binary 未簽入。
- 調整 git 基底策略：VRM / VRMA binary 改為 local-only；git 只保留程式碼、測試、規格、manifest、motion profile、semantic registry 與衍生報表。
- 新增本機 VRMA 還原規則：建議放在 `local_assets/vrma/`，並讓 `/api/vrma-samples` 同時掃 legacy sample 目錄與 local assets 目錄。
- 完成 local VRMA restore 驗證：`local_assets/vrma/` 已還原 11 支 demo VRMA；`server._list_vrma_samples()` 回報 local 11、總樣本 22。
- 驗證通過：全套 `scratch/test_*.mjs`、`scratch/test_motion_profile_api.py`、`python -m py_compile server.py`、`git diff --check`、`git diff --cached --check`。
- 核准 M18 / M19 切法：M18 先做 HTTP-first 本機 Alicia Skill Bridge，M19 再處理 3wa online demo、SSE 或 WebSocket。
- 新增 M18 設計範圍：`/api/alicia/actions`、`/api/alicia/actions/next`、`/api/alicia/actions/:id/result`、in-memory queue、runtime polling、`performIntent` / `act` mapping 與測試；排除 WebSocket、SSE、Motion Mine、線上部署與 local VRMA binary 管理。
- 新增 Alicia release/deploy 設計方向：本機 repo 是唯一開發來源，3wa 或其他部署主機只吃版本化 release build，`current` 指向穩定版，專案只引用 `current/alicia-runtime.js`，客製化以 adapter 完成。
- v0.1.0 release package 定義為 runtime、approved assets、manifests、usage docs、skill interface 與 adapter examples；排除 `scratch/`、測試、Motion Mine、local assets、cache、logs 與大量內部 superpowers specs。
- 補強 release 鎖點：`build_release.bat vX.Y.Z` 固定輸出到 `dist/releases/vX.Y.Z/`，`release.json.version` 不含 `v`，且 `asset_manifest.json` 的每個 VRMA 必須列出 `licenseStatus`、`source`、`distributable`。
- 實作 `build_release.bat vX.Y.Z` 與 `scripts/build_release.ps1`，打包 Alicia Runtime 到 `dist/releases/vX.Y.Z/`，包含 runtime、approved assets、manifests、skill docs、usage docs、adapter examples、`release.json` 與 `asset_manifest.json`。
- 新增 `scratch/test_release_build.mjs`，用實際產出的 `dist/releases/v0.0.0/` 驗證 release 結構、`release.json.version`、VRMA 授權欄位，以及排除 `scratch/`、`local_assets/`、內部 specs 與 Motion Mine workbench。
- 新增 v0.1.2 Alicia Showcase Pack：由 172 筆 `motion_profiles.json` 人工描述與 `semantic_motion_registry.json` 產生 `showcase_motion_pack.json`、`showcase_events.json` 與報表，挑出 28 筆 mined showcase motions。
- `demo.php` 改成優先讀 `showcase_events.json`，讓 Director 先展示採礦成果；沒有 showcase pack 時才 fallback 到原本 semantic motion catalog。
- release build 會複製 `demo.php`、showcase manifests 與 `motions/showcase/` 精選 VRMA，並在 `asset_manifest.json` 保留 `approved` / `research_preview` / `distributable` 欄位，不假裝未驗證素材已授權。
- 新增 v0.1.3 Alicia Showcase 空間感修正：`VrmMascot` 公開 shared Three.js scene API，`demo.php` 的 toy room / props 改掛同一個 scene、共用 camera/depth/lighting，避免四周物件像 overlay 浮在畫面前方。
- 新增 v0.1.4 Alicia Showcase 近距離互動修正：低物件使用 `crouch_touch` 蹲下伸手，ScenePropLayer 提供 touch recoil / contact flash，GazeDirector 讓頭部追蹤互動物件並支援滑鼠暫時接管視線。
- 新增 v0.1.5 Alicia Showcase 蹲姿辨識度修正：加深 `crouch_touch` hips 下沉、腿部彎曲與上身前傾，並拉長蹲姿停留，避免看起來只是微微彎腰。
- 新增 v0.1.6 Alicia Showcase 對白/動作解耦修正：Director 對白改走 `dispatch('talking')` 且不帶 motion，避免 `performIntent()` preset motion 覆蓋 `crouch_touch` / kick / point 等 demo 專用互動動作。
- 新增 v0.1.7 Alicia Showcase 蹲姿安全修正：`crouch_touch` 改成半蹲伸手，降低 hips 下沉與腿部 rotation，避免沒有 IK / foot locking 時出現骨架折疊；測試加入腿部角度上限。
- 接續 antigravity 的 v0.1.8 Alicia Showcase VRMA playback 研究：`MotionController` 增加 VRMA 載入、retarget、AnimationMixer 播放與 walk speed 推估；`AliciaStageWalker` 會先 preload `walk_cycle` 再開始位移，修正第一次走路時動畫未 ready 導致的滑步。
- 新增 v0.1.9 Alicia Showcase smoke mode：`demo.php?noAuto=1` / `?manual=1` 可停用自動 Director，方便單獨驗證走路、VRMA preload 與場景 root 位移同步；預設展示行為不變。
- 新增 v0.1.10 Alicia Showcase Mixamo retarget 修正：支援 `mixamorig:RightUpLeg` 與 `mixamorigRightUpLeg` 這類 node name alias，避免 retargeted walk clip 變成 0 tracks，讓 legs / feet tracks 能實際驅動 Alicia 腳步。
