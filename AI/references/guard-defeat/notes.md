# Player shots can stop a guard in the game

| Reference | Behavior to check |
|---|---|
| [Lyra abilities and damage](https://dev.epicgames.com/documentation/unreal-engine/abilities-in-lyra-in-unreal-engine?lang=en-US) | Apply the game hit after the ray reaches the target. |
| [Unreal Pawn damage](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/APawn/TakeDamage) | Only the selected game character gets the response. |
| [Unreal Physics Asset](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UPhysicsAsset?application_version=5.8) | Reuse the licensed model's existing collision rig for the fall. |
| [Unreal physics animation](https://dev.epicgames.com/documentation/unreal-engine/physics-driven-animation-in-unreal-engine?lang=en-US) | Let the character contact the exhibited game floor. |
| [Bodycam publisher footage](https://store.steampowered.com/app/2406770/) | The change should be visible to the player without score pop-ups. |

Check a hit, a miss, and a wall in the way. Compare the visible game result once the guard is defeated. The defeated guard should stop acting, and its collision should let the player leave.

The rendered tests rejected an unstable physics fall and a clip that stretched part of the skin. The saved build moves the whole character down and measures contact on the rendered mesh.
