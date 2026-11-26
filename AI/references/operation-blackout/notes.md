# Director power response and solo night vision

| Source | How it informs the game |
|---|---|
| [Echo Protocol power reference](../operation-power/notes.md) | Reuse the tested plant room circuit and physical interaction. |
| [Ubisoft Splinter Cell retrospective](https://news.ubisoft.com/en-us/article/7yvU4vBWsOC830SG76Ub9u/this-week-at-ubisoft-splinter-cell-team-celebrates-20th-anniversary-the-crew-2-launches-new-season) | A dark room creates another way to play while leaving a clear route. |
| [Epic Gameplay Framework](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-framework-in-unreal-engine) | The Director owns the mission's state. The room fixtures reflect the result. |
| [Epic Post Process Effects](https://dev.epicgames.com/documentation/en-us/unreal-engine/post-process-effects-in-unreal-engine) | Keep the night view with the player camera and restore the standard image on exit. |
| [Epic Automation Framework](https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine) | Compare an idle sample, an active sample, the dark room and a manual restoration in a repeatable run. |

The sample first leaves the room alone. After the configured burst of accepted virtual actions, the Director cuts only the tagged plant circuit once. The player can turn on the existing night view or restore the lights at the panel.
