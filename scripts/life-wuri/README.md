# 小禾・烏日站旅客造型 01

原創成年通勤旅客。以 LIFE-TC03 的開襟衫長褲款為造型方向，重新建立幾何、五官、衣髮、骨架和掌型。空手、掌面朝前、拇指向上。針織開襟衫的稻穗紋與兩道袖口條紋方便辨認前後。無包件、帽飾或手持物。

## 2mv 輸入

`output/life-wuri/xiaohe-2mv-color.zip` 是彩稿，`xiaohe-2mv-gray.zip` 是同幾何灰模。每次取一組，解壓後各有三張單人 2304 × 2304 透明 PNG。依專案三視圖慣例，側面選 `left`。其餘檢視器截圖、臉部和手部特寫不送入重建。

| 檔案 | 角度 |
| --- | --- |
| front.png | 正面，兩手見掌心 |
| side.png | 本人左側，鼻尖朝畫面左 |
| back.png | 正背面，見手背 |

三張使用等比例正交攝影機，人物高度約 1.645 m，指尖距離約 1.707 m，髮頂和鞋底對齊。單張留白由整體展臂寬度決定。左手是正視時畫面右側。輸出 VRM 1.0 採 +Y 向上、+Z 正面、+X 角色左側。52 根人形骨，含 30 根指骨，無髮絲彈簧。為造型評估保留 T 姿，尚未測動作、表情混合、LIFE 的 19 骨轉接、配件掛點或群眾效能。VRM metadata 暫以內部作者預覽設定保留，未授權對外再散布。離線檢視器為 `output/life-wuri/index.html`。

## 重建與驗證

從專案根目錄執行。使用 Python + NumPy、Pillow，Blender 5.3 背景程序與專案鎖定的 Three.js、Playwright。可用 BLENDER_EXE 指定本機執行檔。手部合併的暫存保留在 `output/life-wuri-qa/palm`。在本次本機環境，Pillow 安裝於 `output/life-wuri-qa/python`，驗證指令需把該路徑加入本次程序 PYTHONPATH。

```powershell
npm ci --prefix skills/vrm-animation-director/scripts --ignore-scripts --no-audit --no-fund
python -B scripts/life-wuri/build.py
node scripts/life-wuri/bundle.cjs
node scripts/life-wuri/viewtest.cjs
node scripts/life-wuri/views.cjs --gray
$env:PYTHONPATH=(Resolve-Path output/life-wuri-qa/python).Path
python -B scripts/life-wuri/verify.py
```

`checks.json` 保存模型與兩套三視圖的 SHA-256、透明邊界、手指輪廓和壓縮包校驗。指縫為掌心附近半徑 64 mm 的投影圓弧抽樣。這個檢查器只驗輸入影像。實際 2mv 首跑結果見下節。

## 小禾 2mv 本機首跑

本機 Hunyuan3D-2mv 使用彩色三視圖、本人左側、seed 42、30 步、guidance 5、octree 256。此機已有的執行器可從專案根目錄使用 `pwsh -NoProfile -File .\output\2mv-local\run.ps1 -Inputs .\output\life-wuri\shape -Side left -Seed 42`。每次執行另生一個 run 目錄。模型權重與本機環境不在版控內。

本次產物在 `output/life-wuri/2mv-01/`。原始白模 `xiaohe-2mv.glb` 與 `output/2mv-local/run-20261224-153241/white.glb` 逐位元相同。輸入及輸出雜湊、GPU、耗時與參數見 `result.json`。三角形 147,104，單一連通閉合表面。可開 `index.html` 查看左右手、臉及其餘角度。中間手指相連、嘴形弱化，沒有骨架與貼圖。可動畫原型仍使用小禾原 VRM。

## 烏日候車日常 20 人

`cast.py` 的 CAST 是角色表，每位有固定 ID、年齡、身高、體型、膚色、髮式、眼鏡、主色與初始穿搭。角色的身高以鞋底至髮頂計算。20 人涵蓋 14 至 77 歲，身高 149 至 183 公分，男女各 10。共用同一套 T 姿展掌規格，每人四套幾何不同的成衣。單一人物換裝保留同樣的骨架與綁定矩陣。選擇角色後會按需載入該款，當次開啟期間會記住各自穿搭。

| 檔案，皆在 output/life-wuri | 用途 |
| --- | --- |
| cast/index.html | 本機試衣、轉向、特寫與下載目前穿搭，保留相對目錄 |
| cast/vrm/NN-L.vrm | 角色 01 至 20，0 針織開襟、1 條紋短袖、2 連帽運動、3 襯衫背心 |
| cast/shape/NN/ | 個人初始穿搭 2304 × 2304 彩色 PNG，正、本人左側與背面 |
| cast/verify.json、cast/views.json | 模型與輸入圖驗證，包含檔案雜湊與手部指縫弧長 |
| wuri-20-wardrobe.zip | 完整離線試衣間，全部解壓後用 Chrome 開啟 index.html |
| wuri-20-views.zip | 20 組展掌三視圖，保留各人自己的資料夾，尚未送 2mv |

### 產製與驗證

沿用小禾的依賴與 Pillow 路徑。cast_check.cjs 另使用本機 `output/life-wuri-qa/node_modules/gltf-validator`。前述 `node_modules`、Blender、Python、Chrome 與所有產物均在本機。每個步驟從專案根目錄執行。

```powershell
python -B -X utf8 scripts/life-wuri/cast.py
node scripts/life-wuri/cast_check.cjs
node scripts/life-wuri/cast_views.cjs
node scripts/life-wuri/cast_views.cjs --all
node scripts/life-wuri/cast_views.cjs --shape
node scripts/life-wuri/cast_sheet.cjs
node scripts/life-wuri/cast_bundle.cjs
node scripts/life-wuri/cast_test.cjs --all
$env:PYTHONPATH=(Resolve-Path output/life-wuri-qa/python).Path
python -B -X utf8 scripts/life-wuri/cast_export.py
```

glTF Validator 驗核心格式，VRMC_vrm 另以 Three VRM 實載，逐檔驗證 52 骨和 30 根指骨。三視圖另依綁定姿勢換算掌心弧線，抽測兩手正、背投影各有五指，確認透明背景及頭腳對齊。這批是造型與試衣原型，未測所有動作或衣髮碰撞，未轉換至 LIFE 的 19 骨，也未進正式站區。沿用小禾內部預覽權限。
