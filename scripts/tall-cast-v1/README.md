# 長身版七人展示台重建

從專案根目錄執行，需要 Node.js 20.9 以上與 Python 3。已裝好相同版本的套件時可跳過前兩行。

```powershell
npm ci --prefix skills/vrm-animation-director/scripts --ignore-scripts --no-audit --no-fund
npm install --prefix output/tall-tools --ignore-scripts --no-save --no-package-lock --no-audit --no-fund esbuild@0.28.2 sharp@0.35.5
node scripts/tall-cast-v1/build.cjs
```

單獨重建可用 `node scripts/tall-cast-v1/build.cjs Hayama SecondOne`。另可指定 `Damin`、`Xiaomin`、`Xiaohei`、`Zhengwei`、`Second`。

共用入口讀取 `models/*-tall-v1.vrm`，在 `output/rebuild-tall-cast-v1/<角色>/` 產生離線展示頁、動作和雜湊清單。羽山含揮手比讚，使用 `hayama/` 版型。其餘六人共用 `six/` 版型。每人都有放鬆站姿與攤掌。

程式檢查模型與動作的骨架和手指，並將七份 HTML 及十五份 VRMA 的 SHA-256 分別與 [展示頁](../../docs/tall-cast-v1/)、[站姿](../../motions/poses/standing/) 和 [揮手](../../motions/gestures/hayama-tall-wave.vrma) 比對。失配時會停止並指出檔案，原始交付檔保持不變。
