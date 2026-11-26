# First-person action feedback

| Reference | Design observation |
|---|---|
| [Epic Games, Camera Shakes](https://dev.epicgames.com/documentation/unreal-engine/camera-shakes-in-unreal-engine) | Apply a short camera-local motion and return to the player's view. |
| [Epic Games, Camera Shake Base](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UCameraShakeBase) | Keep the camera response separate from the input. |
| [Epic Games, Animation Montage Editor](https://dev.epicgames.com/documentation/unreal-engine/animation-montage-editor-in-unreal-engine) | Trigger a brief equipment motion without interrupting traversal. |
| [Epic Games, Lyra gameplay abilities](https://dev.epicgames.com/documentation/unreal-engine/abilities-in-lyra-in-unreal-engine) | Send gameplay input and cosmetic feedback through separate mechanisms. |
| [Epic Games, Gameplay Ability System](https://dev.epicgames.com/documentation/unreal-engine/understanding-the-unreal-engine-gameplay-ability-system) | Cosmetic cues should come from a successful action and leave the operation state in sync. |

Measure the first-person camera offset and the visual movement when the player clicks once and then lets it settle. The effect only applies in an active mission. The virtual operation should have no persistent camera change after the effect settles.
