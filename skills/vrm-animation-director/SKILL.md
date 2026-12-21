---
name: vrm-animation-director
description: 將已有 VRM 角色與動作拍成原創短片。用於跑酷運動會、多人動作戲、運鏡與剪接、逐格預覽、配樂音效、輸出 PNG 或有聲 MP4 及成片驗收。單人骨架動作交給 vrm-character-animation，多人攻防接觸交給 vrm-action-choreography。
---

# VRM 動畫導演

先用一句話寫出觀眾要看到的轉折，再列出每鏡的秒數、主角、動作、機位、聲音與切點。先拍幾個關鍵格讓人看懂故事，確定方向再做整段。

## 準備拍攝

在 `my_vrm_mascot` 根目錄執行。三個技能目錄要放在同一層。使用 Node.js 20 以上、npm、Chrome、Python 3.10 以上及 PATH 中的 FFmpeg、FFprobe。依鎖檔安裝一次，工具從本機讀模型與動作，不啟動網路伺服器。

```powershell
npm ci --prefix skills/vrm-animation-director/scripts --ignore-scripts --no-audit --no-fund
node skills/vrm-animation-director/scripts/render.mjs --verify all
node skills/vrm-animation-director/scripts/render.mjs --scene action --at 1.5 --out output/contact.png
```

- 使用 [角色動畫](../vrm-character-animation/SKILL.md) 取得每位演員的站姿、重心和握姿。用 [多人攻防](../vrm-action-choreography/SKILL.md) 決定出招、接觸與回收的時間。不要以搖鏡掩蓋穿模或打空。
- 由 [跨欄跟拍](scripts/motion.js) 或 [雙人攻防](scripts/action.js) 複製一份到新場景檔，沿用 [共用舞台](scripts/stage.js)。[拍攝指令與自訂場景](references/render.md) 說明如何換演員、機位、畫幅和輸出位置。

## 排鏡與剪接

1. **空間**　先用全景交代行進方向和終點。分組拍十人時，上一鏡的落點可引出下一鏡的起跑者。保持前後景錯位，讓角色的剪影、身高與道具可辨。
2. **視線**　先看再動。跟拍在前方留空間，鏡頭跟著重心走。起跳前留地面、最高點留頭頂、落地時留鞋底。換方向要拍到轉身或正面過渡。兩人對打先確立畫面左右，接觸時讓拳、腳和格擋手同框。
3. **節奏**　每鏡採絕對時間。用硬切換機位，演員維持全片時間，鏡內運鏡用相對時間。出手前短暫蓄力，接觸後讓觀眾看到反應。壓軸人物要有獨立入場與改變局勢的一拍。
4. **聲音**　用 [配樂與音效](references/sound.md) 對齊落腳、接觸和收尾。可以抽取參考片的運鏡原理，另做角色表演、構圖和原創聲音。保留配樂與音效分軌，方便重剪。

## 成片驗收

- 固定相機先檢查腳滑、握持、遮擋、穿插。再用實際機位看切鏡前後各一格、動作最高點、接觸點及回穩，特別確認預覽與成片同秒一致。
- 先靜音看一遍，確認看得出誰帶動下一人。再實聽混音，檢查聲畫、爆音與片尾。編碼器會核對幀數、時長、聲軌及完整解碼。這些數值無法判定構圖與表演。
- 交付播放檔、場景原始碼、使用的角色與動作版本、重跑命令和關鍵秒數。標明已實測的環境、目視／聽檢範圍和已知限制。
