# Windows guard behavior comparison

Footsteps on a real wooden floor generate game noise that a nearby guard can hear even when sight is blocked.

| Measure | Before | After |
|---|---|---|
| wood step detected | False | True |
| last noise | None | Echo.Step.Wood |
| saw player | False | False |
| actual walk cm | 150.8 | 372.9 |

[Original trials](../../test_runs/echo_game_guard_hearing_reference.json) · [Build trials](../../test_runs/echo_game_guard_hearing_build.json) · [Final trials](../../test_runs/echo_game_guard_hearing_compare.json)
