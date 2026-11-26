# Windows guard behavior comparison

After losing sight, the guard checks the last known location and nearby reachable points, then stops searching.

| Measure | Before | After |
|---|---|---|
| search started | False | True |
| checked points | 0 | 3 |
| safely resumed | True | True |

[Original trials](../../test_runs/echo_game_guard_search_reference.json) · [Build trials](../../test_runs/echo_game_guard_search_build.json) · [Final trials](../../test_runs/echo_game_guard_search_compare.json)
