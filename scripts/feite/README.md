# 菲特 VRM 重建

從專案根目錄執行，使用 Python 3.10 以上、NumPy 和專案內的 `scripts/hayama/`。預設重建[深藍制服](../../docs/feite/avatar_prompt-navy.md)，加上 `--style white` 重建[正式白色連身服](../../docs/feite/avatar_prompt.md)。

```powershell
python scripts/feite/make.py
python scripts/feite/make.py --style white
python scripts/feite/check_grip.py
Get-FileHash output/feite-build/feite*.vrm -Algorithm SHA256
python -m unittest scratch.test_feite_outfits
```

兩版分別輸出至 `output/feite-build/feite.vrm` 與 `output/feite-build/feite-white.vrm`。可用 `python scripts/feite/make.py --output "$env:TEMP/feite.vrm"` 指定其他路徑。重建會取代指定的檔案，程式禁止直接寫入工房的 `models/`。

`check_grip.py` 檢查兩種掌形的幾何。`scratch.test_feite_outfits` 讀取工房 `models/` 內的成品，驗證兩套骨架、握柄、表情與白服特徵。

深藍制服版含 19 根人形骨、120 個網格、325,482 個三角形。Windows 上以 Python 3.14.10 與 NumPy 2.5.5 重建得到 12,138,388 bytes，SHA256 為 `5F3C46076E90704E0D36901031F5EC5E8C2F1A1710D92221D9BAB3798FDE2ACD`。其他環境可能因浮點運算差異而得到不同雜湊值。

白色連身服版含 19 根人形骨、54 個網格、260,788 個三角形。相同環境重建得到 10,377,664 bytes，SHA256 為 `CEDE2B2A5EA92B8D8BEDF492BF36D08555E0A99B1978936B70F6CB23C5616E3E`。新片使用 `loadFeite('white')`，舊片的 `loadFeite()` 保留深藍版。

兩版都有 `blink`、`happy` 和 `aa`。白色版另有 `blinkLeft`、`blinkRight` 和 `relaxed`，工房用後三者搭配 `aa` 組成眨眼與開心表情。握柄可掛在 `leftGripSocket` 或 `rightGripSocket`，沿局部 Z 軸。以左手為例，從張掌依序在 `leftGrip25`、`leftGrip50`、`leftGrip75`、`leftGrip` 間做相鄰兩段的權重交叉淡化。握柄測試逐手檢查併掌與拇指，每段取 16 個樣本，確認三角面未進入半徑 18.5 mm 的握柄。
