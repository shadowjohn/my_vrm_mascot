---
name: vrm-character-animation
description: 為既有 VRM 角色搭配 VRMA 站姿編排跑步、跳躍、落地、平衡、舞蹈、持物與揮手。適用「小咪拿平板跳舞」「讓阿寶跑酷」「腳底打滑」「轉身時手指穿過道具」等單人動作製作與驗收。可供多人編排重用每位演員的動作。
---

# VRM 角色動畫

先決定觀眾要看懂哪個動作。用單一角色、固定全身鏡位和有地面參照的短循環確認承重與握姿，再把動作交給運鏡或群戲。

## 從既有演員開始

1. 找出使用者選定的身形、演出模型和對應站姿。用角色本人的左右記錄持物手、慣用手與起跳腳。若需要重綁手指、修改服裝或新增未綁定的道具，先用 `$chibi-vrm-from-art` 處理模型副本。
2. 在 `my_vrm_mascot` 根目錄依 [導演技能](../vrm-animation-director/SKILL.md) 準備共用環境。先跑下方驗證，核對站姿、比例、腳底和道具。自訂模型先讀 [骨架條件與動作參數](references/motion.md)。
3. 在場景模組頂層寫 `import { loadActor } from '@3wa/actor'`，再於 `setup` 內載入角色，將 `actor.root` 加進場景。每幀先指定根節點位置、朝向，再呼叫一次 `actor.update(t, options)`。使用從零開始的絕對秒數，暫停、倒帶和逐格輸出才會一致。

```powershell
node skills/vrm-animation-director/scripts/render.mjs --verify motion
node skills/vrm-animation-director/scripts/render.mjs --scene motion --at 1.5 --out output/jump.png
node skills/vrm-animation-director/scripts/render.mjs --scene motion --duration 4 --out output/jump.mp4
```

## 安排動作曲線

- **跑步**　先對齊落腳與地面移速。每半秒一循環，左右腳錯開四分之一秒。支撐期用地面標記確認腳踝沒往後滑。再調骨盆下沉、肩髖反向與擺臂。
- **跳躍**　在離地前下蹲，推地時伸腿。用根節點畫拋物線，`air` 只負責空中姿勢。先伸腳接地，再讓膝髖吸收衝擊。障礙物要同時看前腳、後腳和道具的淨空。
- **舞蹈**　先標重拍和收尾，骨盆換重心，肩線與頭部稍晚跟上。用短時間的平滑曲線漸入、漸出。把左右節拍錯開，留停頓給視線或手勢，避免所有通道同時滿幅。
- **持物**　保留原握姿，用 `lift` 抬持物手、`wave` 揮空手。收起道具時選用遮擋或切鏡，`noProps` 會即時切換可見性。交換道具要另排雙手接觸與交接時刻。先核對腕部相對位置，再看指尖和袖口。

需要多人避讓、對打、回擊與壓軸出場時交給 `$vrm-action-choreography`。相機、場景、聲音及成片交給 `$vrm-animation-director`。本技能輸出可重用的逐幀姿勢與檢查結果，未提供 VRMA 烘焙器。

## 驗收與交付

- [verify.js](scripts/verify.js) 以小咪實際模型量測一個跑步循環、平板收放、左手握持和亂序回放。換角色、換速度或改鏡頭後，再檢查實際演出。
- 固定正面和側面，逐格看起跳前、離地、最高點、接地與回穩。近看持物手，轉至斜側面確認指尖沒有穿插，手臂未穿胸或遮臉。連播兩輪，再倒帶至同一格比較。若交付互動預覽，操作其暫停、拖曳、播放及道具切換。
- 留下可重跑的場景檔、角色與站姿來源、命令、關鍵時間和實際預覽路徑。說明量測結果、目視觀察與未驗收處。若只做數值測試，明記尚未確認畫面。
