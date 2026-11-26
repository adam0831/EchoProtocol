# 專案規則（給 AI 的常駐說明）

## 引擎與單位
- Unreal Engine 5.x，C++ ＋ Blueprint。
- **Unreal 單位：1 uu = 1 公分。** 門高約 210、人物身高約 180、牆厚約 20、樓層高約 300。
- 擺放物件前先查素材的 `size_cm`，不可以把素材縮放超過 ±10% 來「湊尺寸」，尺寸不對就換素材。

## 素材使用規則（最重要）
1. 素材清單在 `AI/asset_manifest.json`。**場景、武器、道具只能使用清單裡的素材**，用 `path` 引用。
2. 不可以用 Cube、Cylinder 等基本形狀或程式產生的幾何代替正式素材。
   例外：關卡排版階段可用 `/Game/Blockout/` 底下的方塊，並在 Actor 的 Tags 加上 `TODO:<要替換的素材 id 或需求>`。
3. 挑素材時依序比對：`tags` → `desc` → `size_cm` → 命名。
4. 清單裡找不到合適素材時，**不要自己做**，把需求寫進 `AI/missing_assets.md`：
   用途、建議尺寸（cm）、風格參考、優先順序。
5. 素材清單過期時（找不到 path），提醒我重新執行 `AI/export_asset_manifest.py`，不要猜路徑。

## 命名規則（新增檔案時遵守）
| 前綴 | 類型 | 例子 |
|---|---|---|
| SM_ | Static Mesh | SM_House_Brick_2F_01 |
| SK_ | Skeletal Mesh | SK_Rifle_Generic_A |
| M_ / MI_ | Material / Material Instance | MI_Concrete_Wall_04 |
| T_ | Texture（後綴 _D 顏色、_N 法線、_ORM 遮蔽/粗糙/金屬） | T_Concrete_Wall_04_N |
| BP_ | Blueprint | BP_Weapon_Rifle |
| DT_ / DA_ | Data Table / Data Asset | DT_Weapons |

## 武器與資料
- 武器數值（傷害、射速、彈匣、後座力）一律放在 `DT_Weapons` Data Table，程式只讀表格，不寫死數值。
- 素材在表格裡用 Soft Object Reference，避免一次載入全部模型。
- 武器使用虛構型號名稱，不使用真實槍枝的商標名稱。

## 視覺檢查
- 完成一個區域後，用 MCP 截圖（或請我截圖）檢查：比例、穿模、浮空、光線、貼圖拉伸。
- 發現問題先修再回報，回報時附上截圖說明改了什麼。
 
## Checklist and Windows handoff

- Before each project task, write `AI/CHECKLIST.md` with one ordered, checkable line per task, grouped by the user’s sections. Show the checklist before development starts.
- Update it during the task. Use `[x]` for work completed and verified, `[ ]` for pending checks, and `[!]` for a blocker with its reason. At handoff, every line must show `[x]` or `[!]`.
- Save changed levels and assets and compile the Windows target. Start the active map with Windows UnrealEditor in game mode at 1920×1080 windowed, with the real player at Player Start. Verify launch and leave the game running. Include the finished checklist and any blockers in the handoff.

## User supplied Meshy files
- The user-approved Meshy inbox is AI/meshy. On interactive editor launch and while it is open, import completed FBX/GLB/ZIP files into /Game/Assets/Meshy/Inbox. Keep the original files. Do not place an imported asset automatically unless the user requests it. Record provenance and verify licensing before distribution.

