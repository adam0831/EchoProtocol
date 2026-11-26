# Director objective change

| Reference | Decision for Echo Protocol |
|---|---|
| [Epic Gameplay Framework](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-framework-in-unreal-engine) | Keep the active objective with mission progress and update it at the existing sample. |
| [Epic Data Assets](https://dev.epicgames.com/documentation/en-us/unreal-engine/data-assets-in-unreal-engine) | Keep the list of valid rooms and the trigger in mission settings. |
| [Epic Gameplay Tags](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-tags-in-unreal-engine) | Use the mansion's established document markers in their reachable rooms. |
| [Epic event-driven UI updates](https://dev.epicgames.com/documentation/en-us/unreal-engine/driving-ui-updates-with-events-in-unreal-engine) | The briefing reads the live mission goal whenever the player opens it. |
| [Epic Automation Framework](https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine) | Verify the old spot, the changed marker, the rejected old interaction and recovery of the new document. |

The objective can change once before the document is collected. A qualifying Director sample selects a valid alternate from the existing plan. The mission continues to the normal extraction phase after recovery at the new spot.
