# 小咪 V9 掌型與捲袖前臂

適合用獲准的 V9 手型替換 2mv 黏指或反向拇指。保留掌背、指甲、虎口、權重與拇指的三段轉軸。小咪的手指長度、腕寬和袖口不一定適合其他角色，先從目標身形量腕點、肘點和袖口。

## 從母檔取出零件

用能開啟母檔的 Blender 背景程序執行 [extract.py](../scripts/hands/extract.py)。先將前三行設為本機實際路徑。以下從專案根目錄示範，獨立安裝技能時替換 `$tools`。不需啟動 MCP 或安裝 VRM 匯出外掛。

```powershell
$blender = (Get-Command blender -ErrorAction Stop).Source
$tools = (Resolve-Path 'skills/tall-vrm-from-art/scripts/hands').Path
$source = (Resolve-Path 'docs/xiaomi/Pawstep/Xiaomi-Multiview.blend').Path
$parts = Join-Path $PWD 'output/actor-v1/hands'
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python "$tools/extract.py" -- --source $source --out $parts
if ($LASTEXITCODE) { throw 'V9 掌型提取失敗' }
```

工具先驗證已採用的 V9 母檔 SHA-256。重存過的檔案即使同名也會拒絕，請使用原始版本。已存在的輸出目錄與技能內的輸出位置都會拒絕。成功時產出 `v9_hands.npz`、`peach.png` 與 `manifest.json`，需一起保留。[handkit.py](../scripts/hands/handkit.py) 讀取時會核對來源、NPZ 與貼圖雜湊。

## 對齊新角色

接續前段指令，用有 NumPy 的 Python 從任意目錄載入。範例為阿寶 170 公分長身版的雙手與前臂，會在零件目錄另存兩個可供建模腳本讀取的 NPZ。使用公尺、Y 向上、+Z 正面、本人左手 +X。

```powershell
@'
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from handkit import make_arm
root = Path(sys.argv[2])
for side, sign in [('left', 1), ('right', -1)]:
    h = make_arm(root, side, wrist=(sign*.623, 1.348, -.036),
                 elbow=(sign*.396, 1.343, -.041), cuff=(sign*.450, 1.345, -.040),
                 length=.176, radius_y=.036, radius_z=.038, overlap=.025)
    assert np.allclose(h['w'].sum(1), 1) and (h['w'] > 0).sum(1).max() <= 4
    h['texture'] = Path(h['texture']).name
    with (root / f'{side}.npz').open('xb') as stream:
        np.savez_compressed(stream, **h)
'@ | python -B - $tools $parts
if ($LASTEXITCODE) { throw '前臂適配失敗' }
```

- `make_arm` 適用水平展臂。袖口中心在同側的肘與腕之間，腕環到袖口需有至少 5 公分的建模空間。`radius_y` 和 `radius_z` 是袖口處皮膚截面的兩個半徑，`overlap` 是伸入袖內的長度。前臂與手共用 80 個腕環頂點。
- 長袖只需手掌時改用 `make_hand(root, side, wrist, length=.176)`。量腕點到中指尖的水平長度。`thickness` 和 `width` 分別調整腕部厚度與寬度倍率，變化在拇指基部前消退。已有前臂時可用 `open_wrist=True` 保留開口，反向沿 `rim` 逐點接面。裸露手腕可用 `wrist_u=.88` 淡化舊袖口陰影。

## 接回骨架

- `v` 為頂點、`f` 為三角索引、`uv` 為每個三角的三組 Blender UV。沿用 `peach.png` 作為 MToon 底色與陰影乘色貼圖，儲存時一併內嵌。幾何、骨點與軸進入 Blender 時一起轉成 `(x, -z, y)`。
- `w` 每欄對應 `names` 的骨名。第 0 欄為原有 LowerArm，1 為 Hand，2–16 為 15 根指骨。前臂模式另有第 17 欄 UpperArm，只用其名稱銜接既有權重。依骨名對回全身索引，保留原來的肩肘骨點，令 LowerArm 末端抵達腕點。
- 只建立或更新索引 1–16 的骨頭。按 `parent`、`heads`、`tails` 放置，轉換 `z_axes[i]` 後呼叫 `edit_bone.align_roll(axis)`，保留拇指的對掌軸。不要把左右拇指當成四指的同軸副本。
- 先看手背、拇指側面及掌心，再屈曲、攤掌和放鬆。彎肘並轉腕時確認袖口不露洞。握拳時四指向掌心收，拇指貼於彎指外側。匯出後重驗指骨映射和實際動作，另外檢查手與腰包、衣服、道具的距離。
