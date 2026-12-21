# 量接觸點，再排走位

## 姿勢輸入

`fight(actor, t, opts)` 用角色的腿長和臂長解膝、肘及拳頭方向。除了 `side`，各控制量都是 0 到 1 的權重。用平滑曲線銜接，別把整段攻防設為滿值。

| 控制量 | 使用方式 |
| --- | --- |
| `side` | `-1` 或 `'right'` 是本人右側，也是預設值。左側用 `1` 或 `'left'`。 |
| `guard`、`block` | `guard: 1` 保持預備架勢，再以 `block` 抬臂格擋。 |
| `punch`、`upper` | 直拳或上勾拳。主動手伸出時另一手收回保護。 |
| `chamber`、`kick`、`spinKick` | 先收膝再展腿。旋踢另排根節點轉向，接觸時讓腳尖走過目標。 |
| `dodge`、`hit`、`fall` | 側閃、受擊後仰、失衡。位移與倒地角度另排，避免同時播出閃過和被擊中。 |

回傳的 `fist`、`foot`、`head` 和 `contact` 是角色局部座標的骨節估計，適合取景及追蹤。要換算到場景中可用 `actor.root.localToWorld(point.clone())`。手套、拳面、鞋尖與骨節會有距離，特效落點要看網格。

## 在場景初始化時校正

以下片段使用導演腳本的瀏覽器 import map。假設角色直接掛在未變形的場景根層，世界單位為公尺。先將攻方朝世界 +X，守方朝 −X，設定與接觸幀相同的高度和 Z 位置，保留演出時真正會顯示的配件。

```js
import { loadActor } from '@3wa/actor'
import { fight } from '@3wa/fight'
import { measureContact } from '@3wa/contact'

const [wei, damin] = await Promise.all([loadActor('MsWei'), loadActor('Damin')])
const t = 1.5
wei.root.rotation.y = Math.PI / 2
damin.root.rotation.y = -Math.PI / 2
for (const actor of [wei, damin]) actor.update(t, { noProps: true })
fight(wei, t, { side: -1, guard: 1, punch: 1 })
fight(damin, t, { side: 1, guard: 1, block: 1 })

const hit = measureContact(wei, damin)
if (!hit) throw Error('兩人沒有共同的 YZ 樣點，檢查站位或安排落空')
wei.root.position.x = -hit.distance / 2
damin.root.position.x = wei.root.position.x + hit.distance
const impact = [wei.root.position.x + hit.reach, hit.y, hit.z]
console.log(t, hit.attackerMesh, hit.defenderMesh, impact)
```

`distance` 是沿 X 從遠到近時首個接觸的兩原點間距。既有 X 間隔不影響量測，Y、Z 和姿勢會影響。固定姿勢下，用現有的「右方 X − 左方 X − distance」估計餘隙。正值表示仍有空間，負值表示已越過首次接觸。把測出的站距當成該幀走位目標，向前後平滑銜接，避免每幀硬貼。

大閔從畫面右側反擊時，保持兩人站位和朝向，重設雙方姿勢，再給大閔 `{ side: -1, guard: 1, kick: 1 }`、魏小姐 `{ side: -1, guard: 1, block: 1 }`。沿用 `measureContact(wei, damin)`，因為第一個參數固定是朝 +X 的左方。此時 `reach` 從魏小姐算起，`attackerMesh` 對應她的格擋手。戰術上的攻守交換不會改變幾何軸。斜向交手可先在沿 X 排列的共同群組內校正，再將整組和特效點一起轉到場景方向。

## 讀取量測結果

腳本把可見的變形三角形投到同一個 YZ 格，每格只保留兩邊朝對方最突出的點，找深度和最大的共同樣點。預設每公尺 225 格，細小配件可加測 `{ samplesPerMeter: 450 }`。兩軸都以相同的每公尺格數換回世界座標。若面積過大，先查模型比例再降低密度。

- `null` 表示沒有共同樣點，可能是兩人錯開、模型被隱藏，或細節小於格距。先檢查姿勢與可見性，再依需要提高密度。勿把它換成零距離。
- 若首碰網格是手錶或眼鏡，先確認畫面意圖。換左右手、抬臂高度或站位後重測。只移動火花會留下穿模。
- 全身網格的首碰可能發生在頭髮、鞋或衣服。即使有數值也要看兩側和前後幀。這項量測只處理當下姿勢沿 X 的接近，無法替代整段軌跡的碰撞檢查。
