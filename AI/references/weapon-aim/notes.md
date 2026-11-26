# Aiming with the first-person camera

| Reference | What to study |
|---|---|
| [Epic Games, First Person Rendering](https://dev.epicgames.com/documentation/unreal-engine/first-person-rendering) | First-person geometry has its own projection and depth controls. Framing should stay consistent beside a wall. |
| [Epic Games, Animation Blueprint Linking](https://dev.epicgames.com/documentation/unreal-engine/animation-blueprint-linking-in-unreal-engine) | Keep state changes in the equipped item so the character's movement stays reusable. |
| [Epic Games, Input Overview](https://dev.epicgames.com/documentation/unreal-engine/input-overview-in-unreal-engine) | Treat press and release as separate events for a held action. |
| [Ubisoft, Aim Down Sights Sensitivity](https://www.ubisoft.com/en-us/help/rainbow-six-siege/gameplay/article/adjusting-aim-down-sights-sensitivity-in-rainbow-six-siege/000101246) | Aiming deserves a distinct view state with a predictable way back to the regular view. |
| [Reissad Studio, Bodycam gameplay](https://store.steampowered.com/app/2406770/Bodycam/) | Read the object in the camera frame and leave the centre free of a separate aiming indicator. |

Compare the camera when right mouse is held and after it is released. There should be a smooth blend, a clear centre and no residual zoom after release. Measure the game camera's field of view and whether the hand mesh has returned to its regular pose. These are presentation settings for the fictional game.
