# Echo Protocol Windows checkpoint

The Game checklist reached **114 of 378 steps (30.2%)** at this checkpoint. Each row below links to the studies, original behavior, implementation checks, and final comparison.

| Feature | Reference | Build | Final | Comparison |
|---|---:|---:|---:|---|
| attack | 5/5 | 5/5 | 5/5 | [Before and after](../references/operation-attack/compare_01.md) |
| service | 5/5 | 5/5 | 5/5 | [Before and after](../references/operation-service/compare_01.md) |
| drain | 5/5 | 5/5 | 5/5 | [Before and after](../references/operation-drain/compare_01.md) |
| objective | 5/5 | 5/5 | 5/5 | [Before and after](../references/operation-objective/compare_01.md) |
| exit | 5/5 | 5/5 | 5/5 | [Before and after](../references/operation-exit/compare_01.md) |
| result | 5/5 | 5/5 | 5/5 | [Before and after](../references/operation-result/compare_01.md) |
| armor | 5/5 | 5/5 | 5/5 | [Before and after](../references/operation-armor/compare_01.md) |
| light | 5/5 | 5/5 | 5/5 | [Before and after](../references/operation-light/compare_01.md) |
| heavy | 5/5 | 5/5 | 5/5 | [Before and after](../references/operation-heavy/compare_01.md) |
| down | 5/5 | 5/5 | 5/5 | [Before and after](../references/operation-down/compare_01.md) |
| death | 5/5 | 5/5 | 5/5 | [Before and after](../references/operation-death/compare_01.md) |
| shake | 5/5 | 5/5 | 5/5 | [Before and after](../references/operation-shake/compare_01.md) |
| speed | 5/5 | 5/5 | 5/5 | [Before and after](../references/operation-speed/compare_01.md) |
| noise | 5/5 | 5/5 | 5/5 | [Before and after](../references/operation-noise/compare_01.md) |
| power | 5/5 | 5/5 | 5/5 | [Before and after](../references/operation-power/compare_01.md) |
| night | 5/5 | 5/5 | 5/5 | [Before and after](../references/operation-night/compare_01.md) |
| tool | 5/5 | 5/5 | 5/5 | [Before and after](../references/operation-tool/compare_01.md) |
| backup | 5/5 | 5/5 | 5/5 | [Before and after](../references/operation-backup/compare_01.md) |
| shaft | 5/5 | 5/5 | 5/5 | [Before and after](../references/operation-shaft/compare_01.md) |

For the isolated pickup, exit and result checks, the test placed the character at the corresponding fixture. The time in that results screenshot measures the isolated test.

## Integrated Windows checks

- The storm-drain operation completed five times with real movement, document use, and confirmation at the drain exit. Slowest time was 26.8 seconds with no guards running in this version. [Run measurements](echo_game_op_loop_compare.json) · [Full route debrief](../references/operation-loop/compare_player.png)
- All three entry-specific documents could be taken when in reach and in view. [Pickup checks](echo_game_op_targets_compare.json)
- Five estate walks reached all 329 points. [Estate route](echo_game_30_estate_regression.json)
- Five stationary 1080p samples averaged between 106.37 and 112.12 FPS. The worst 95th-percentile frame time was 11.264 ms. [Timing](../references/windows-performance-game30/compare_01.md)
