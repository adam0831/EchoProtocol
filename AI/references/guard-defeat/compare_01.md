# A guard can be stopped by player hits

| Test | Runs | Wall blocked the hit | Guard stopped fighting | Floor gap | Walk past the guard |
|---|---:|---|---|---:|---:|
| [reference](../../test_runs/echo_game_guard_defeat_reference.json) | 5 | True | False | — | 0 cm |
| [build](../../test_runs/echo_game_guard_defeat_build.json) | 5 | True | True | 0.3 cm | 428.6 cm |
| [compare](../../test_runs/echo_game_guard_defeat_compare.json) | 5 | True | True | 0.3 cm | 432 cm |
| [release](../../test_runs/echo_game_guard_defeat_release.json) | 5 | True | True | 0.3 cm | 428.6 cm |

The check used actual accepted clicks. The guard stays on the floor and no longer blocks the walking character.

[Old result](reference_player.png) · [New result](compare_player.png)
