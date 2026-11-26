# noise references

| Reference | What to compare |
|---|---|
| [Valve replayable game design talk](https://cdn.fastly.steamstatic.com/apps/valve/2009/GDC2009_ReplayableCooperativeGameDesign_Left4Dead.pdf) | Measure what happens before using it to drive changes in pacing. |
| [Epic AI Perception](https://dev.epicgames.com/documentation/en-us/unreal-engine/ai-perception-in-unreal-engine) | A noise stimulus can be supplied directly by the gameplay system. |
| [Epic hearing event](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/AIModule/Perception/UAISense_Hearing/ReportNoiseEvent?application_version=5.5) | Sound events carry a game intensity, source and tag. |
| [Epic character setup](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-a-character-in-unreal-engine) | Use the character movement component as the owner of movement limits. |
| [Epic traces](https://dev.epicgames.com/documentation/en-us/unreal-engine/traces-in-unreal-engine---overview) | Use a world trace to verify line of sight and grounded placement. |

Measure in-game noise from movement and interactions. Use a normalized score and Unreal hearing events.
