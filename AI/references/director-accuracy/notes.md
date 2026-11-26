# Shot accuracy for the game Director

| Reference | Gameplay decision |
|---|---|
| [Lyra weapon abilities](https://dev.epicgames.com/documentation/en-us/unreal-engine/abilities-in-lyra-in-unreal-engine) | Count a shot after its action is accepted. Equipment feedback and hit detection remain separate. |
| [Epic scene queries](https://dev.epicgames.com/documentation/en-us/unreal-engine/traces-with-raycasts-in-unreal-engine) | Use the player camera and a single blocking scene query. |
| [Epic single line trace example](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-a-single-line-trace-raycast-by-channel-in-unreal-engine) | Take the first surface or game actor that blocks the query. |
| [Epic collision responses](https://dev.epicgames.com/documentation/en-us/unreal-engine/collision-response-reference-in-unreal-engine) | Make guard hit detection deliberate and verify that the installed walls occlude it. |
| [Epic automation tests](https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine) | Compare a controlled hit, miss and blocked shot in the actual playable map. |

Use the existing five-second Director sample and retain the count alongside the ratio so the system can distinguish zero shots from zero hits.
