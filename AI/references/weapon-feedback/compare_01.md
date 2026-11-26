# Windows sidearm feedback

Each test used real Windows mission input and checked the camera view, the sidearm position, and the return to rest. The input aim stayed steady.

| Stage | Rate | Runs | Camera kick, ready / aimed | Model travel, ready / aimed |
|---|---:|---:|---:|---:|
| [reference](../../test_runs/echo_game_arms_feedback_reference.json) | 120 Hz | 5 | 0° / 0° | 0 cm / 0 cm |
| [build](../../test_runs/echo_game_arms_feedback_build.json) | 60 Hz | 5 | 0.953° / 0.953° | 2.251 cm / 2.251 cm |
| [compare](../../test_runs/echo_game_arms_feedback_compare.json) | 120 Hz | 5 | 1.025° / 1.025° | 2.423 cm / 2.423 cm |
| [release](../../test_runs/echo_game_arms_feedback_release.json) | 60 Hz | 5 | 0.953° / 0.953° | 2.251 cm / 2.251 cm |

The two captured views show part of a short impulse. The logs measure the full motion and verify that it settles while standing or aiming.

[Without feedback](reference_settled.png) · [During the kick](compare_kick.png) · [After settling](compare_settled.png) · [Five design references](notes.md) · [Bodycam studio reference](https://www.reissad.com/bodycam)
