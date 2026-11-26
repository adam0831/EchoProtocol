# Guard face and uniform close-up

The source applies translucency to the entire character. On the Windows renderer, the eyes and parts of the face or collar drew over one another in the wrong order. The corrected material uses the source atlas for color and its alpha channel to cut out thin edges. The solid face and uniform now write depth. The guard still appears dark in the front hall lighting.

Five independent launches verified the corrected material on the active guard. The change preserves the rig, capsule, routes and AI behavior.

[Unreal material properties](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-material-properties) · [Blend modes](https://dev.epicgames.com/documentation/unreal-engine/material-blend-modes-in-unreal-engine) · [Material inputs](https://dev.epicgames.com/documentation/unreal-engine/material-inputs-in-unreal-engine) · [Unreal editor material library](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MaterialEditingLibrary) · [Khronos alpha comparison](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/AlphaBlendModeTest)

[Before](before.png) · [After](after.png) · [Five checks](../../test_runs/echo_game_arms_hold_face.json)
