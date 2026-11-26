# Guard response in the front hall

| Test | Runs | Player health before | After being seen | Wall checked |
|---|---:|---:|---:|---|
| [reference](../../test_runs/echo_game_guard_fight_reference.json) | 5 | 100 | 100 |  |
| [build](../../test_runs/echo_game_guard_fight_build.json) | 5 | 100 | 88 | True |
| [compare](../../test_runs/echo_game_guard_fight_compare.json) | 5 | 100 | 88 | True |
| [release](../../test_runs/echo_game_guard_fight_release.json) | 5 | 100 | 88 | True |

The guard keeps its original patrol and shows the held sidearm when it can see the player. It lowers it when the player steps out of view. The player stops taking hits behind the wall.

[Old guard response](reference_player.png) · [Guard with the sidearm](compare_player.png)
