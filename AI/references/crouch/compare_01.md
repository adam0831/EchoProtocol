# Crouch comparison 01

| What | Reference | Original | This build |
|---|---|---|---|
| Lowering the head | People bend through multiple joints as they duck. | The camera drops 67 cm in one sample. | The largest lowering sample is 13.94 cm at 60 Hz and 7.38 cm at 120 Hz. |
| Clearance | The head and body move under the top of the obstacle. | Capsule could already fit. | The camera collision keeps the view below the head of the crawlspace. Releasing Ctrl restores standing after there is clearance. |

[References](notes.md) · [Baseline](../../test_runs/echo_game_crouch_reference.json) · [60 Hz](../../test_runs/echo_game_crouch_build.json) · [120 Hz](../../test_runs/echo_game_crouch_compare.json)
