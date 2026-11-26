# Windows guard behavior comparison

A visible guard follows multiple points inside the mansion, reverses without skipping waypoints, and keeps the entrance clear.

| Measure | Before | After |
|---|---|---|
| guards | 0 | 1 |
| reached waypoints |  | 3 |
| walked cm |  | 1670.2 |
| range x cm |  | 756.4 1915.2 |
| nav | @{hall=System.Object[]; gallery=System.Object[]; study=System.Object[]; basement=System.Object[]; first=System.Object[]} | @{hall=System.Object[]; gallery=System.Object[]; study=System.Object[]; basement=System.Object[]; first=System.Object[]} |
| mesh and advancing animation |  | True |
| facing dot |  | 1 |

[Before](reference_player.png) · [After](compare_player.png)

[Original trials](../../test_runs/echo_game_guard_patrol_reference.json) · [Build trials](../../test_runs/echo_game_guard_patrol_build.json) · [Final trials](../../test_runs/echo_game_guard_patrol_compare.json)
