# Faultline greybox builder

`CreateXinyiGreybox.py` creates `/Game/Maps/L_Xinyi_CivicPlaza` in the UE 5.8 Editor. It lays out broad fictionalized plaza streets and tower silhouettes, an insertion point, three named mission beats, and static sun/sky placeholders. The map uses simple engine cubes; it is a blockout for validating routes and scale, not final Taipei geometry or final mobile lighting.

## Run in Unreal Editor

1. Open `Faultline.uproject` with Unreal Engine 5.8 and let shaders/assets finish loading.
2. In the Editor, choose **Tools → Execute Python Script** (or **File → Execute Python Script**, depending on the menu layout).
3. Select `Faultline/Tools/CreateXinyiGreybox.py`.
4. When the script reports success, save the new map. It is written under `Content/Maps`.
5. Open the map and use **World Settings → GameMode Override** to select `BP_FirstPersonGameMode` if the template mode is not already active. Once it opens and plays correctly, set it as the project startup/default map.

Run the builder once on a new map; running it again currently adds another set of greybox actors. UE Editor Python is an editor-only workflow; it does not add Python as a runtime dependency.
