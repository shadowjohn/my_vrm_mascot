# 3WA 長身版演出陣容

[十人站姿和 Q 版對照](index.html) · [七人表情表](Faces.html) · [羽山的比讚短片](Hayama/Hayama-Greeting.mp4) · [魏小姐 1v9・天台再戰](../mswei/Rematch/README.md)

完整取回專案後，用 Chrome 開啟 `index.html`，點人物可進入離線展示台。表情表可並排比較微笑、大笑、認真與眨眼。若只需要單人互動，可直接下載該角色的展示頁。

![全員長身站姿](Tall-Lineup.png)

## 新收錄的七位 V1

| 角色 | 造型 | 模型與可攜母檔 | 動作 |
| --- | --- | --- | --- |
| [羽山](Hayama/Hayama-Multiview.html) | 藍色工作服、胸袋扳手 | [VRM](../../models/hayama-tall-v1.vrm) · [Blender](Hayama/Hayama-Multiview.blend) | [站姿](../../motions/poses/standing/hayama-tall-relax.vrma) · [攤掌](../../motions/poses/standing/hayama-tall-palms.vrma) · [揮手與比讚](../../motions/gestures/hayama-tall-wave.vrma) |
| [大閔](Damin/Damin-Multiview.html) | 黃襯衫、方框眼鏡與手錶 | [VRM](../../models/damin-tall-v1.vrm) · [Blender](Damin/Damin-Multiview.blend) | [站姿](../../motions/poses/standing/damin-tall-relax.vrma) · [攤掌](../../motions/poses/standing/damin-tall-palms.vrma) |
| [小閔](Xiaomin/Xiaomin-Multiview.html) | 薄荷色帽衫與圓框眼鏡 | [VRM](../../models/xiaomin-tall-v1.vrm) · [Blender](Xiaomin/Xiaomin-Multiview.blend) | [站姿](../../motions/poses/standing/xiaomin-tall-relax.vrma) · [攤掌](../../motions/poses/standing/xiaomin-tall-palms.vrma) |
| [小黑](Xiaohei/Xiaohei-Multiview.html) | 針織帽、短鬍與斜背包 | [VRM](../../models/xiaohei-tall-v1.vrm) · [Blender](Xiaohei/Xiaohei-Multiview.blend) | [站姿](../../motions/poses/standing/xiaohei-tall-relax.vrma) · [攤掌](../../motions/poses/standing/xiaohei-tall-palms.vrma) |
| [正偉](Zhengwei/Zhengwei-Multiview.html) | 綠帽、紅衫與胸前相機 | [VRM](../../models/zhengwei-tall-v1.vrm) · [Blender](Zhengwei/Zhengwei-Multiview.blend) | [站姿](../../motions/poses/standing/zhengwei-tall-relax.vrma) · [攤掌](../../motions/poses/standing/zhengwei-tall-palms.vrma) |
| [二世](Second/Second-Multiview.html) | 挑眉、墨綠連帽外套與橘色口袋 | [VRM](../../models/second-tall-v1.vrm) · [Blender](Second/Second-Multiview.blend) | [站姿](../../motions/poses/standing/second-tall-relax.vrma) · [攤掌](../../motions/poses/standing/second-tall-palms.vrma) |
| [二世之一](SecondOne/SecondOne-Multiview.html) | 捲髮、紫黃插肩上衣 | [VRM](../../models/second-one-tall-v1.vrm) · [Blender](SecondOne/SecondOne-Multiview.blend) | [站姿](../../motions/poses/standing/second-one-tall-relax.vrma) · [攤掌](../../motions/poses/standing/second-one-tall-palms.vrma) |

其餘三位沿用[阿寶 V2.1](../abao/Greeting/README.md)、[魏小姐 V1](../mswei/Greeting/README.md)與[小咪 V10](../xiaomi/Pawstep/V10/README.md)。[十人模型與站姿](sources.json)列出本次拍片用的路徑及 SHA-256。工房和先前的圖鑑維持既有選角。

## 製作和重驗

- 七人各自用正、側、背 T 字姿勢圖進行 Hunyuan3D-2mv 建模，再校正貼圖、接掌和綁手指骨。[原稿與白模雜湊](inputs.json)供核對來源。各角色的 `readback.json` 記錄 Blender 5.3.1 重匯結果，每人 52 根人形骨，其中 30 根指骨。[母檔對照](BLEND-ORIGINS.json)列出原始與可攜複本的雜湊。收錄的複本已內嵌貼圖並改用相對路徑。
- 表情使用 VRM 的 `textureTransformBinds`，第三方播放器需支援該項功能。小黑和正偉的彈簧骨用在背包和相機，另五位用在髮尖。[背帶檢查](straps.json)只涵蓋指定接點。部分側後髮片與肩線近看仍有貼圖拉伸。
- [重建七人展示頁和 15 個動作](../../scripts/tall-cast-v1/README.md)後，可從專案根目錄執行 `node scripts/tall-cast-v1/gallery-check.cjs`，核對模型與動作雜湊、離線連結、表情切換和影片入口。
