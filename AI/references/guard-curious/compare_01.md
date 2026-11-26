# Windows guard behavior comparison

A noise event should make a guard walk to the last noise point and then resume the original routine.

| Measure | Before | After |
|---|---|---|
| heard | 1 | 1 |
| investigated | False | True |
| nearest to noise cm | 223.6 | 24.1 |
| returned to post mode | True | True |

[Original trials](../../test_runs/echo_game_guard_curious_reference.json) · [Build trials](../../test_runs/echo_game_guard_curious_build.json) · [Final trials](../../test_runs/echo_game_guard_curious_compare.json)
