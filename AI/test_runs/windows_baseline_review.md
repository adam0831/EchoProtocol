# Echo Protocol Windows bug review

24 November 2026. Reviewed the current mansion from the first checklist section, starting with fresh startup, Shift movement and the stairs. Followed with the main route and source checks, then the Attack experience. These checks cover the current build and the listed routes. They do not verify every historical checklist step, seam, or unimplemented mission.

## Test results

| Check | Fresh results | Evidence |
|---|---|---|
| Windows startup | 5/5. The default map loaded with the walking player. | [Startup log](mansion_windows_default_map.md) |
| Keyboard movement | 5/5. Walk 2.70 m/s, Shift 7.50 m/s, release 2.70 m/s, crouch 2.35 m/s. | [Movement runs](echo_walk_sprint_compare.md) |
| Main mansion routes | 5/5. All 329 waypoints reached in each run. The route includes upstairs, basement, the drain, lift landings and the roof stairs. | [Route runs](mansion_current_regression.md) |
| Map asset sources | 5/5. Zero source flags across 1,129 visible mesh entries and 394 distinct materials. This is a map audit. The guards are spawned when Attack starts. | [Source runs](windows_baseline_source_runs.md) |
| Attack and aim | 5/5. Attack deployed, the sidearm was visible, and the camera returned to the original field of view after release. | [Aim runs](echo_game_arms_aim_release.json) |
| Guard search | 5/5. Attack deployed, the guard checked three search points and resumed its route. | [Guard runs](echo_game_guard_search_release.json) |
| Guard material repair | 5/5 rendered Attack sessions. The guard retained its masked material with skeletal usage enabled, and its fallback warning was absent. | [Rendered checks](echo_game_arms_regression_face.json) · [Foyer capture](../references/weapon-regression/face_player.png) |

## Findings, highest impact first

1. **The normal launch hides combat.** The standalone game opens in free exploration with no immediate route to Attack shown. Enter also gives no feedback before an entrance is selected. Reproduced without changing the map. Opening `M`, choosing `A`, choosing `1` on the top row, then pressing `Enter` deployed at the front entrance with the sidearm and two guards visible. A clear Attack entry on opening the game, plus feedback when no entrance is selected, would address the launch confusion.
2. **Fixed the guard fallback material.** The renderer logged that `M_EstateGuardMasked` lacked skeletal-mesh usage and substituted the default material. I backed up the asset, saved the usage flag in Unreal, and added a regression assertion. Five rendered Attack sessions passed. Windows needed the standalone game closed once to release the file.
3. **Other assets still use fallback materials.** The fresh standalone startup logged 70 unique materials missing Nanite usage. These include the changing-room bench and the lift rungs. The source audit verifies asset origin. It cannot detect a rendering fallback. Verify each affected material's parent and mesh requirements before changing usage, and check again in standalone Windows.
4. **The shadow budget overflows during real play.** Unreal logged `One Pass Projection max lights overflow` and `Non-Nanite Marking Job Queue overflow`. The first points to overlapping lights. The second is a separate shadow-marking workload. Profile the front threshold and foyer before assigning a cause to any particular fixture or mesh. The automated movement and route runs use a renderer-free test mode, so they cannot verify shadow quality or GPU time. [Epic Virtual Shadow Maps guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-shadow-maps-in-unreal-engine)
5. **Guard startup logs a perception warning.** The runtime reports a listener without a valid ID during configuration. The five search runs still passed. This is evidence of an initialization issue to investigate, with no reproduced search failure in the checks above. [Current guard test log](../../Saved/Logs/echo_game_guard_search_release.log)
6. **The last recoil build check failed.** It recorded zero model movement against a nonzero expected value. The earlier failed receipt still exists, and recoil was outside this review. The current equipment checks verify visibility and aim. [Earlier recoil failure](echo_game_arms_feedback_build.json)

## Bodycam comparison

The foyer is the best first graphics target. Repair the shadow workload, then balance daylight and practical fixtures so the guards, corners and sidearm remain readable. Check the frame at the opening and improve material scale and reflections before tuning more camera effects. [Side-by-side sheet](../references/bodycam-regression/compare_01.jpg) · [Ranked graphics review](../references/bodycam-regression/notes.md) · [Bodycam official gallery](https://store.steampowered.com/app/2406770/Bodycam/)
