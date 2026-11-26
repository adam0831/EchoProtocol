# Quiet Attack route verification

The game route enters from the drain, collects the document, and exits through the same passage. The current Director can react to recorded hits and activity, so this route explicitly verifies that a quiet run still works.

| Source | What to check |
|---|---|
| [Echo Protocol map hooks](../../../docs/MAP_HOOKS.md) | Follow the intended entrance, basement document, and return exit. |
| [Ubisoft Splinter Cell retrospective](https://news.ubisoft.com/en-us/article/7yvU4vBWsOC830SG76Ub9u/this-week-at-ubisoft-splinter-cell-team-celebrates-20th-anniversary-the-crew-2-launches-new-season) | A quiet route can be a complete mission path alongside other playstyles. |
| [Epic AI Perception](https://dev.epicgames.com/documentation/en-us/unreal-engine/ai-perception-in-unreal-engine) | Check the mission's actual noise signal. |
| [Epic Functional Testing](https://dev.epicgames.com/documentation/en-us/unreal-engine/functional-testing-in-unreal-engine) | Drive the real player through a complete route. |
| [Epic Automation Framework](https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine) | Repeat the route at two fixed simulation rates and compare the result. |

The measured route traverses all 25 waypoints and completes in under 40 seconds without activating the blackout or objective move.
