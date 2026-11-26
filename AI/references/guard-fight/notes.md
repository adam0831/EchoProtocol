# Visible guard response in the Windows game

| Reference | Behavior to evaluate |
|---|---|
| [Bodycam publisher footage](https://store.steampowered.com/app/2406770/) | The player should be able to see which character caused the feedback. |
| [Unreal Lyra abilities](https://dev.epicgames.com/documentation/unreal-engine/abilities-in-lyra-in-unreal-engine?lang=en-US) | Keep the action that triggers the feedback separate from whether it reaches the target. |
| [Unreal Animation in Lyra](https://dev.epicgames.com/documentation/unreal-engine/animation-in-lyra-sample-game-in-unreal-engine) | Present a readable change of pose before playing the feedback. |
| [Unreal Physics Driven Animation](https://dev.epicgames.com/documentation/unreal-engine/physics-driven-animation-in-unreal-engine?lang=en-US) | Keep the pose and character actor in sync. |
| [Unreal Pawn TakeDamage](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/APawn/TakeDamage) | Use the player character's existing damage events so that armor and mission results still work. |

The comparison should show the same part of the mansion with a clear path to the guard and with a wall in between. Test visible animation, one game damage event, no repeated damage behind a wall, and the return to the patrol pose.
