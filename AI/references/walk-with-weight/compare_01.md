# Walking comparison 01

The same entrance-hall path and W, Shift and Ctrl inputs were used before and after. Each column shows the first of five real Unreal play sessions. All five measurements from each set are linked below.

| Measurement | Original, 60 Hz | Weighted, 60 Hz | Weighted, 120 Hz |
|---|---:|---:|---:|
| Top walk speed (m/s) | 5 | 2.7 | 2.7 |
| Seconds to first measured movement from the key command | 0.05 | 0.05 | 0.025 |
| Seconds to 90% of walk speed | 0.2667 | 0.3833 | 0.3583 |
| Walk speed after about 0.1 s (m/s) | 1.3653 | 0.48 | 0.6 |
| Sprint speed (m/s) | 7.5 | 7.5 | 7.5 |
| Crouch speed (m/s) | 2.35 | 2.35 | 2.35 |
| Seconds to stop after releasing W | 0.1 | 0.0833 | 0.075 |
| Distance after releasing W (cm) | 20.26 | 9.15 | 8.42 |

| Priority | References | Original game | Result and remaining work |
|---:|---|---|---|
| 1 | Controlled walking is distinctly slower than fast forward movement. | The keyboard walk reaches 5 m/s. | Capped walking at 2.7 m/s. This is a brisk game pace chosen to keep the house easy to cross and preserve the already measured crouch route. |
| 2 | Starting gait develops forward momentum across an initial step. | 90% of the walk pace arrives around 0.27 s. | 90% now arrives around 0.38 s at 60 Hz, with first movement measured at the same time as before. |
| 3 | Human movement has a distinct stopping transition. | The original game stops quickly when W is released. | The new pace still stops quickly. The next movement checklist item covers stopping. |
| 4 | Head and body-camera movement changes as pace develops. | Movement is shown from a steady first-person view. | Camera motion has its own checklist item. |

Five complete mansion walks still reached all 329 route points per run.

[Reference notes](notes.md) · [Original runs](../../test_runs/echo_walk_baseline.md) · [60 Hz runs](../../test_runs/echo_walk_weighted.md) · [120 Hz runs](../../test_runs/echo_walk_comparison.md) · [Estate route](../../test_runs/echo_walk_estate_regression.md)
