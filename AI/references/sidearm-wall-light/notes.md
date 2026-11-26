# Light from the sidearm in the game

| Reference | Application in the mansion |
|---|---|
| [Bodycam, Reissad Studio](https://store.steampowered.com/app/2406770/) | Compare the dark interior and bright action frames in the publisher's footage. Keep the change local to the nearby wall. |
| [Lyra fire feedback](https://dev.epicgames.com/documentation/unreal-engine/abilities-in-lyra-in-unreal-engine?lang=en-US) | Tie the visual feedback to an accepted shot. A rejected click has no effect. |
| [Unreal Point Lights](https://dev.epicgames.com/documentation/en-us/unreal-engine/point-lights-in-unreal-engine) | Limit the light to the nearby surface. Use the same light for repeated clicks. |
| [Unreal light mobility](https://dev.epicgames.com/documentation/en-us/unreal-engine/light-types-and-their-mobility-in-unreal-engine) | Use a movable light so the flash can come and go without changing the resting light. |
| [Unreal lighting units](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-physical-lighting-units-in-unreal-engine) | Tune intensity and radius from the same fixed camera. Check the wall with the light on and off. |

The comparison uses one accepted click and repeat views in the mansion. Watch the wall and the light level after the flash. Check that the light turns off before a second click can be accepted.
