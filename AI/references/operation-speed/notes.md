# speed references

| Reference | What to compare |
|---|---|
| [Valve replayable game design talk](https://cdn.fastly.steamstatic.com/apps/valve/2009/GDC2009_ReplayableCooperativeGameDesign_Left4Dead.pdf) | Measure what happens before using it to drive changes in pacing. |
| [Epic gameplay framework](https://dev.epicgames.com/documentation/unreal-engine/gameplay-framework-in-unreal-engine) | Controllers and components hold state that should not live inside the HUD. |
| [Epic character setup](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-a-character-in-unreal-engine) | Use the character movement component as the owner of movement limits. |
| [Epic gameplay attributes and effects](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-attributes-and-gameplay-effects-for-the-gameplay-ability-system?application_version=5.2) | Keep health and tuning data separate from presentation. |
| [Epic input overview](https://dev.epicgames.com/documentation/en-us/unreal-engine/input-overview-in-unreal-engine) | Route actions through the active player controller. |

Sample real movement over five-second windows and distinguish stillness, walking and sprinting.
