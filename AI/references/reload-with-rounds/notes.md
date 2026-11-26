# Echo Protocol reload study

Both actions use motion already authored for the licensed first-person rig. The visible hand and magazine animation gives the player feedback, with ammo accounting tied to the end of the animation.

| Reference | What to use in the game |
|---|---|
| [DJMaesen's licensed animated model](https://sketchfab.com/3d-models/heavy-pistol-animated-b7c78c533ced40cd986c44594b778ed6) | The existing approved rig provides separate ready-to-ready motion clips. The prepared file has a 1.83 s partial clip and a 2.71 s empty clip. |
| [Reissad's Bodycam](https://www.reissad.com/bodycam) | Keep the equipment action visible in the first-person camera. Use the on-screen model to communicate the action without a floating ammo counter. |
| [Epic Lyra reload ability](https://dev.epicgames.com/documentation/en-us/unreal-engine/abilities-in-lyra-in-unreal-engine) | Gate a reload on available reserve and room in the magazine. Keep ammo in the original state while the animation runs. |
| [Epic Animation Sequences](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-sequences-in-unreal-engine) | Keep each variant as its own clip on the established rig so the correct motion plays once. |
| [Epic Animation Notifies](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-notifies-in-unreal-engine) | Check the relationship between animation time and gameplay state. Keep an interrupted reload from transferring ammo. |

The partial and empty clips are gameplay references. The comparison uses real Attack sessions and checks the hand and magazine pose, reload duration, and ammo totals.
