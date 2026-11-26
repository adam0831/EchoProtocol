# Faultline：UE 5.8 iOS 寫實 FPS 設定指南

適用專案：`Faultline.uproject`；畫質基準 iPhone 17，另支援 iPad。專案設定以 iOS Metal Mobile Renderer 為準。所有數字是第一輪起始值，必須用真機調整，不能視為 60/120 fps 保證。

## 1. Renderer 與影格預算

### 建議起點：Mobile Deferred Shading

信義商圈場景需要烘焙環境光、少量動態光、CSM、PBR 金屬與反射探針。先用 **Mobile Deferred**：iOS 使用 tile memory，複雜光照場景通常比 Forward 更合適，並可使用較多動態光和 Deferred Decals。它不能使用 MSAA，且靜態預計算光照時主要材質模型應維持 Default Lit/Unlit。若最後場景幾乎全是 Lightmass 靜態光、即時光很少，做一個同場景的 Mobile Forward 對照；Forward 的抗鋸齒選項較多、適合全烘焙場景，但動態光照支援較少。

專案目前已設定：

```ini
[/Script/Engine.RendererSettings]
r.Mobile.ShadingPath=1
r.MobileHDR=True
r.AllowStaticLighting=True
r.DynamicGlobalIlluminationMethod=0
r.GenerateMeshDistanceFields=False
r.Shadow.Virtual.Enable=0
r.ReflectionCaptureResolution=128
```

這裡的 `1` 是 Mobile Deferred；`r.AllowStaticLighting=True` 是讓 Lightmass 光照貼圖可用。HDR 開啟後才能使用所需的高光與後處理；仍須限制 Bloom、景深和透明效果的覆蓋面積。

### 60 / 120 fps 實際目標

- **60 fps：** 每幀 CPU 與 GPU 都要在 16.67 ms 內完成。
- **120 fps：** 每幀只有 8.33 ms；作為支援高更新率裝置上的可選模式，不當成所有 iPhone/iPad 的底線。
- 專案的 iOS 設定已開啟 `bEnableDynamicMaxFPS=True`、`bSupportHighRefreshRates=True` 並把 `FrameRateLock` 設為 `PUFRL_None`。遊戲啟動時先請求 60；只有裝置支援、效能穩定時才呼叫 `r.setframepace 120`。返回 60 時呼叫 `r.setframepace 60`。
- 先保持 60 fps 完整畫質基線，再替 120 模式降低內部渲染比例、陰影距離、特效數量和遠景角色更新率。連續遊玩至少 20 分鐘後仍要檢查熱降頻與影格時間。

UE 5.8 的 iOS 120 Hz 需啟用 Dynamic Max FPS；120 Hz 的可用性仍由裝置刷新率、iOS 和實際影格時間共同決定。[Mobile Frame Pacing](https://dev.epicgames.com/documentation/en-us/unreal-engine/frame-pacing-for-mobile-devices-in-unreal-engine)

## 2. Lightmass 烘焙流程

### 重要限制：GPU Lightmass 不會烘焙 AO

UE 5.8 的 GPU Lightmass 可烘焙直接光、間接反彈光和靜態物件陰影，但其功能表明 **Precomputed Ambient Occlusion 不支援**。因此，不能把 CPU Lightmass 的 `Use Ambient Occlusion` 勾選項當成 GPU Lightmass 的 AO 輸出。若必須把 AO 真正烘焙進 Lightmap，改用 CPU Lightmass 做最終 AO bake；否則用材質 AO 貼圖做細縫遮蔽，並在 Deferred 裝置上少量使用即時 SSAO。

GPU Lightmass 是 Windows 編輯器的離線烘焙器；它需要 DX12 與支援硬體光線追蹤的開發機 GPU。這只是**離線生產條件**；輸出仍是一般光照貼圖，可供 iOS Metal 執行，不代表遊戲執行時要使用硬體光追。若這台電腦的顯示卡不支援 GPU Lightmass，直接用 CPU Lightmass，無須改變 iOS renderer。

### GPU Lightmass 第一輪數值

在 Level Editor 選 **Build → GPU Lightmass**。這些值適合信義街區小型關卡先起步；場景愈大，愈應分關卡/分區烘焙，避免把整個街區塞入一次烘焙。

| GPU Lightmass 項目 | 快速預覽 | 最終烘焙起點 |
|---|---:|---:|
| Mode | Bake What You See | Full Bake |
| GI Samples | 64–128 | 256；仍有噪點再加到 512 |
| Stationary Light Shadow Samples | 8 | 16–32 |
| Denoise when | During Interactive Preview | On Completion |
| Compress Lightmaps | On | On；解除壓縮會大幅增加記憶體與檔案大小 |
| Use Irradiance Caching | 室外 Off | 室外 Off；室內窗光場景可試 On |
| Use First Bounce Ray Guiding | Off | 室外 Off；室內強窗光可搭配 Irradiance Caching 試用 |
| Volumetric Lightmap Detail Cell Size | 200 cm | 室外 150–200 cm；室內 100–150 cm |

GI Samples 的原則是使用「能得到無明顯噪點結果的最低值」，不是無條件拉高。Bake What You See 只會儲存鏡頭看得到的區域；正式關卡用 Full Bake。烘焙前每個 Static Mesh 都要有不重疊的 Lightmap UV，Lightmap Resolution 集中配置在玩家會近看的牆面、地面轉角和固定物件。

若改用 CPU Lightmass 才要設定 World Settings → Lightmass。可先用 `Static Lighting Level Scale=0.2`（正式品質 0.1）、`Num Indirect Lighting Bounces=3`、`Indirect Lighting Quality=2`、`Indirect Lighting Smoothness=0.75`。AO 起點用 `Use Ambient Occlusion=True`、`Max Occlusion Distance=100–150 cm`、`Fully Occluded Samples Fraction=0.8`、`Occlusion Exponent=1.0–1.2`。AO 的光照貼圖解析度要夠高；黑角過重時先縮短 Distance，不要用高 Exponent 硬壓黑。

GPU Lightmass 的 GPU/CPU 記憶體負載會隨場景幾何、Lightmap 和 Virtual Texture 增長。可在迭代時開啟 Virtual Texture Lightmaps 預覽，正式烘焙前關掉不需要的即時預覽以釋放 GPU 記憶體。[GPU Lightmass](https://dev.epicgames.com/documentation/unreal-engine/gpu-lightmass-global-illumination-in-unreal-engine)

## 3. 靜態場景與角色動態陰影

### 關卡光源配置

- 建築、路面、固定招牌和大型靜態燈具設為 **Static**，讓 Lightmass 負責其直接光、間接光和固定陰影。
- 每個戶外區域最多先放一盞 **Stationary Directional Light** 作太陽。它的靜態世界部分進 Lightmap，動態角色部分使用 CSM。
- 局部室內光優先用 Static；避免大量會投影的動態點光/聚光燈。槍口火焰用短暫亮度、粒子和音效做反饋，不要為每次開火新增有陰影的動態燈。
- 勾選 Project Settings → Rendering → Mobile Shader Permutation Reduction → **Support Combined Static and CSM Shadowing**，讓固定物件可同時接收 Lightmap 與 CSM。

### CSM 起始值

在主要 Stationary Directional Light 上先設：

- Dynamic Shadow Distance Stationary Light：`1800–2200 cm`
- Num Dynamic Shadow Cascades：`1`（120 fps 模式）；`2`（60 fps 模式實機足夠時）
- Shadow Resolution Scale：先 `1.0`；避免把所有級聯解析度直接拉滿
- 只有玩家、隊友、近處敵人和少量近景物件勾選 Cast/Receive CSM Shadow

CSM 可讓移動角色的影子和預烘焙世界陰影接合。CSM 距離太遠、級聯太多都會花成本；對本作先用一級聯的近景陰影，遠景依賴烘焙光照。

### Inset Shadows 只作近景補強

專案 iPhone 17 Device Profile 已開 `r.Mobile.SupportInsetShadows=1`，代表允許此功能；**不代表所有物件都要投 Inset Shadow**。Light 上的 `Inset Shadows for Movable Objects` 和角色/武器元件的 `Cast Inset Shadow` 先關閉。若持槍手臂貼近鏡頭時 CSM 陰影不足，再只對玩家手臂/武器開啟，並在 120 fps 模式比較 GPU 時間；隊友和整群敵人不要全開。Inset 是超出短 CSM 範圍時的單物件補影，物件多時成本會上升。Epic 的行動 CSM 範例也以 1 cascade、2000 cm、Inset 關閉作起始配置。[CSM on Mobile](https://dev.epicgames.com/documentation/unreal-engine/use-cascaded-shadows?application_version=4.27) · [Stationary Light](https://dev.epicgames.com/documentation/en-us/unreal-engine/stationary-light-mobility-in-unreal-engine)

## 4. Reflection Captures 與 PBR 材質

Reflection Capture 是靜態環境 Cubemap，成本低，適合行動裝置；它不會即時反射移動隊員、槍口火光，也不是精確的平面鏡。每個可玩區域放一個涵蓋整體環境的 Box/Sphere Capture，再在室內大廳、商場走道、路面雨水場景放較小的局部 Capture。Box 適合室內/街廓，Sphere 適合較開闊區域；相鄰 Capture 可重疊，但每個 Mesh 主要取最近的 Capture，所以大型建築網格要按空間分塊。場景改完後重新 Build/Recapture Reflection Captures。

- Reflection Capture Resolution：一般區域 `128`；若第一人稱槍身特寫仍糊，再對照 `256` 的記憶體/畫面成本。專案預設先設 `128`。
- 槍身導軌：金屬區 `Metallic=1`，磨亮刮痕用較低 Roughness（約 `0.18–0.30`），烤漆或粗糙金屬用較高 Roughness（約 `0.35–0.55`）。法線圖做微小刻痕，主要高光仍由 Reflection Capture 提供。
- 瞄具鏡片：用不透明或遮罩材質、低 Roughness（約 `0.08–0.18`）、簡單 Fresnel/反射色；避免透明折射和多層玻璃。
- 水泥路面：`Metallic=0`。乾區 Roughness 約 `0.75–0.9`；濕區用 Roughness 貼圖降至約 `0.25–0.4`，小水窪可局部更低並加上平緩 Normal。Reflection Capture 提供環境色，不會得到真正的即時地面鏡像。
- 若必須讓少量英雄場景水窪有準確即時倒影，再另做單區塊效能對照；一般路面只用 Capture + Roughness/Normal 貼圖。

### 材質取樣規範

第一人稱槍械高品質材質先限制為三張主要貼圖：**Base Color、Normal、ORM**。ORM 單張貼圖通道依序存 AO/Roughness/Metallic；遮罩使用非 sRGB。一般建築材質也採同一規格。近景英雄道具最多額外加一張細節貼圖；不要為每種刮痕都增加一層材質或取樣。

- 磨損用 Base Color / Roughness / Normal 的區域變化表現：塗裝掉落處讓 Metallic 由 0 過渡為 1，磨亮的邊緣降低 Roughness；不要把 AO 塗成整體黑邊。
- 濕水泥用低頻 Roughness 區塊加細微 Normal；水泥維持 Metallic 0。顆粒細節以貼圖呈現，不疊多個世界座標材質層。
- 一個 Master Material + Material Instances；避免多層 Blend、三平面投影、大量 `WorldAlignedTexture`、逐像素噪聲和透明層。
- 材質 Stats 檢查 Instruction Count；目標是保持簡單、少取樣，並用 Mobile Previewer 的 Shader Complexity 和 iPhone 真機剖析確認。
- 對主要不透明材質開啟 Normal Curvature to Roughness（若該材質在高頻法線下出現閃爍），用略微增加粗糙度抑制高光鋸齒。

UE 5.8 的 Mobile Deferred 支援 Box/Sphere Reflection Captures；Capture 是預先取樣的靜態反射。手機材質的取樣數與節點數都會增加像素成本。[Reflections](https://dev.epicgames.com/documentation/unreal-engine/reflections-environment-in-unreal-engine) · [Mobile Material Best Practices](https://dev.epicgames.com/documentation/en-us/unreal-engine/optimization-and-development-best-practices-for-mobile-projects-in-unreal-engine)

## 5. DefaultEngine.ini 與 Device Profiles

專案內已建立 `Config/DefaultEngine.ini` 和 `Config/DefaultDeviceProfiles.ini`。Texture Streaming 池以 MB 為單位，按 iOS 啟動時的記憶體桶分級：

| iOS Memory Bucket | Texture Pool 起始值 | Texture 更新暫存 |
|---|---:|---:|
| Largest | 1400 MB | 64 MB |
| Larger | 1200 MB | 56 MB |
| Default | 900 MB | 40 MB |
| Smaller | 700 MB | 32 MB |
| Smallest | 500 MB | 24 MB |
| Tiniest | 350 MB | 16 MB |

這些值是本專案初始預算，不是裝置實際可用 RAM。iOS 依啟動時可用記憶體選桶；在真機用 `stat streaming` / `stat RHI` 看 Pool Over Budget，再調小或調大。不要關閉 Texture Streaming，也不要用 `r.Streaming.UseAllMips=1` 發行。

`DefaultDeviceProfiles.ini` 已為 `iPhone17`、`iPhone17Pro/ProMax`、`iPadPro`、`iPadPro8_11/8_13`、`iPadAir7`、`iPadMini7` 設定解析度比例和品質起點。iPhone 先以 `r.MobileContentScaleFactor=2.0`；較大 iPad 先用 `1.5`，以免面板像素量暴增。依裝置熱狀態和影格時間再調整。Device Profile 是專案隔離的正確位置，不要改引擎安裝資料夾的 BaseDeviceProfiles.ini。

## 6. Enhanced Input 觸控操作架構

以 Blueprint 做第一版；專案已啟用 Enhanced Input 並指定 `EnhancedPlayerInput` / `EnhancedInputComponent`。Android/PC 鍵鼠以後可共用同一組 Input Actions，再使用不同 Mapping Context。

### Input Assets

| 資產 | Value Type | 用途 |
|---|---|---|
| `IA_Move` | Axis2D | 虛擬搖桿移動方向與幅度 |
| `IA_Look` | Axis2D | 右半部滑動鏡頭 |
| `IA_Sprint` | Bool | 衝刺狀態 |
| `IA_Fire` | Bool | 開火按住/放開 |
| `IA_ADSToggle` | Bool | 雙擊或 ADS 按鈕切換瞄準 |
| `IA_Reload` | Bool | 裝填 |
| `IA_SquadCommand` | Axis1D/Bool | 開啟小隊命令面板 |

建立 `IMC_Touch` 與 `IMC_Gamepad`。在 Player Controller BeginPlay 從 Enhanced Input Local Player Subsystem 加入目前平台的 Context。自訂 HUD 的觸控輸入用 Blueprint 節點 **Inject Input for Action** 注入對應的 `IA_`；搖桿與 Look 需在按住期間每幀更新，放開時注入零值。

### `WBP_TouchHUD` 版面與輸入流程

- **左半部動態搖桿：** Touch Start 位置作搖桿中心；半徑用該螢幕短邊的約 `12–16%`。以 `0.12–0.16` dead zone 去噪，超過 dead zone 後線性重映射至 0–1，對角輸入 Normalize。
- **衝刺：** 左搖桿往前且幅度大於 `0.88` 時送 `IA_Sprint=True`；放開、往後或開鏡時依玩法規則解除。保留可設定的獨立衝刺鍵作無障礙替代。
- **右側 Look 區：** 追蹤單一 touch pointer；按鈕區不接受鏡頭拖曳。把觸控位移除以 Viewport 短邊和 DPI Scale，讓不同尺寸 iPhone/iPad 的靈敏度接近，再套用靈敏度曲線。
- **阻尼：** 每幀對 Look 目標值做 `Alpha = 1 - exp(-Damping * DeltaSeconds)`；`Smoothed = Lerp(Smoothed, Target, Alpha)`。先用 Damping `14–20` 做起點，過低有拖泥帶水感，過高則接近原始手勢。Look 靈敏度由玩家選項調整，X/Y 分開儲存。
- **雙擊開鏡：** 只在自由 Look 區檢查；兩次 Touch Up 間隔 `<=0.28 s`，總移動小於 `24 dp` 視為雙擊並切換 ADS。若觸控落在開火/命令/裝填按鈕，不送雙擊事件。HUD 同時放一顆獨立 ADS 按鈕，供不便雙擊的玩家使用。
- **開火按鈕：** Touch Started 送 `IA_Fire=True`，Touch Ended/Cancelled 送 False。連發武器在 Weapon Component 依武器射速排程；單發武器每次 Started 才發射。按鈕在手指滑出範圍後仍維持 pointer capture，避免按住連發意外中斷。
- **多點觸控：** 分開保存移動搖桿、右側 Look、Fire 和 ADS 各自的 Pointer ID；每個 pointer 只更新自己的控制區，不互相搶輸入。

### 射擊回饋觸發順序

`IA_Fire Started/Triggered` → Weapon Component 檢查射速/彈藥 → 扣彈與產生射擊結果 → 發出 `OnWeaponFired` Event Dispatcher → 同一事件驅動音效、槍口火光、後座、輕微鏡頭震動和命中回饋。不要讓 HUD、角色和槍枝各自重複開火。

- **Camera Shake：** Player Camera Manager 播放短促、可取消的 `UCameraShakeBase`；先用 Scale `0.15–0.30`、長度 `0.08–0.14 s`。ADS 時降至 Hip Fire 的約 `40–60%`，避免連射畫面晃到無法操作。振幅提供選項。
- **槍枝骨架後座：** 以 AnimBP 的 Additive Recoil/短 Montage 疊在手臂與槍械上；事件傳入 Weapon Type、ADS 狀態和 Recoil Alpha。Curve 分為快速後跳與較慢回位；連射使用可疊加但有限制的 recoil accumulator，裝填/切槍時取消待播放後座。
- **平滑分工：** 鏡頭阻尼處理手指輸入；武器動畫處理槍械位移；Camera Shake 只作最後一層輕量觸覺回饋。不要用大的相機抖動代替槍械動畫。

## 7. 真實信義區參考資料界線

先用台北信義區街道尺度、街廓、天際線和公開地標做視覺參照，再以自製/授權 PBR 素材替換粗模。臺北市多維度測繪系統提供 3D 建物場景服務，國土測繪中心也發布 3D 建物模型；**公開可檢視不等於可以直接重製、商用或隨遊戲散佈**，導入前需確認資料授權和再散佈條款。實際建物內部、保安設施和戰術路徑採虛構布局。

資料參考：[臺北市多維度測繪管理系統](https://3d.land.gov.taipei/cadaster/Home/InformationService) · [國土測繪中心 3D Building Model](https://www.nlsc.gov.tw/En/NLSC_Content.aspx?n=2109&s=339862)

## 官方技術參考

- [UE 5.8 Mobile Shading Modes](https://dev.epicgames.com/documentation/en-us/unreal-engine/mobile-rendering-and-shading-modes-for-unreal-engine)
- [UE 5.8 Texture Streaming](https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-streaming-configuration-in-unreal-engine)
- [UE 5.8 Device Profiles](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-device-profiles-in-unreal-engine)
- [UE 5.8 GPU Lightmass](https://dev.epicgames.com/documentation/unreal-engine/gpu-lightmass-global-illumination-in-unreal-engine)
- [UE 5.8 Enhanced Input](https://dev.epicgames.com/documentation/unreal-engine/enhanced-input-in-unreal-engine)
- [UE 5.8 Inject Input for Action](https://dev.epicgames.com/documentation/unreal-engine/BlueprintAPI/Input/InjectInputforAction?lang=en-US)
- [UE 5.8 iOS Input](https://dev.epicgames.com/documentation/unreal-engine/working-with-ios-input-in-unreal-engine?lang=en-US)
