# 菲特 VRM 重建

從專案根目錄執行，使用 Python 3.10 以上、NumPy 和專案內的 `scripts/hayama/`。造型見[菲特設定稿](../../docs/feite/avatar_prompt.md)。

```powershell
python scripts/feite/make.py
python scripts/feite/check_grip.py
Get-FileHash output/feite-build/feite.vrm -Algorithm SHA256
```

預設輸出到 `output/feite-build/feite.vrm`。可用 `python scripts/feite/make.py --output "$env:TEMP/feite.vrm"` 指定其他路徑。重建會取代指定的檔案，程式禁止直接寫入工房的 `models/`。

驗收版含 19 根人形骨、120 個網格、325,482 個三角形。Windows 上以 Python 3.14.10 與 NumPy 2.5.5 重建得到 12,138,388 bytes，SHA256 為 `5F3C46076E90704E0D36901031F5EC5E8C2F1A1710D92221D9BAB3798FDE2ACD`。其他環境可能因浮點運算差異而得到不同雜湊值。

表情有 `blink`、`happy` 和 `aa`。握柄可掛在 `leftGripSocket` 或 `rightGripSocket`，沿局部 Z 軸。以左手為例，從張掌依序在 `leftGrip25`、`leftGrip50`、`leftGrip75`、`leftGrip` 間做相鄰兩段的權重交叉淡化。握柄測試逐手檢查併掌與拇指，每段取 16 個樣本，確認三角面未進入半徑 18.5 mm 的握柄。
