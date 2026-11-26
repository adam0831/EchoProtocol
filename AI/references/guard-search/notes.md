# Guard search references

| Reference | Observation |
|---|---|
| [IO Interactive patch notes](https://ioi.dk/hitman/patch-notes/2023/hitman-woa-may-patch-notes) | A game guard can react to a player and later return to routine. |
| [Arkane Dishonored manual](https://assets.ctfassets.net/rporu91m20dc/6oDTjOvvIAku40eaOIMEiY/afe953ee06caf5b1efc19df2a969c751/manual_dishonored-goty_pc_en-int.pdf) | Visible alert states communicate whether an enemy is aware. |
| [Epic AI Perception](https://dev.epicgames.com/documentation/en-us/unreal-engine/ai-perception-in-unreal-engine) | Sight and hearing produce separate game events with position and age. |
| [Epic behavior-tree guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/behavior-tree-in-unreal-engine---quick-start-guide) | Separate a regular route from the response to a player. |
| [Epic environmental query guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/environment-query-system-quick-start-in-unreal-engine) | Search positions should be scored and reachable. |

After losing sight, the guard checks the last known location and nearby reachable points, then stops searching.
