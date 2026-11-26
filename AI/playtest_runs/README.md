# Echo Protocol Windows play-test

The last two Windows runs reached every planned waypoint with zero findings. Each checked the stock Echo player capsule, room and corridor perimeter routes, entries and exits, stair flights in both directions, and the game's two ladders. The ladder movement uses the game's climbing system. The screenshots use the same saved map at the end of the test.

| Run | Waypoints reached | Joint samples | Structural capsule sweeps | Findings |
| --- | ---: | ---: | ---: | ---: |
| [01](run_01.md) | 81/131 | 8942 | – | 5554 |
| [02](run_02.md) | 160/165 | 9795 | – | 20 |
| [03](run_03.md) | 70/165 | 9793 | – | 174 |
| [04](run_04.md) | 82/177 | 9793 | – | 173 |
| [05](run_05.md) | 176/177 | 9793 | – | 2 |
| [06](run_06.md) | 177/177 | 9793 | 199 | 0 |
| [07](run_07.md) | 202/202 | 9793 | 199 | 0 |
| [08](run_08.md) | 201/202 | 9793 | 199 | 1 |
| [09](run_09.md) | 202/202 | 9793 | 199 | 0 |
| [10](run_10.md) | 202/202 | 9773 | 199 | 0 |

The early counts include repeated reports from the first floor-support detector and failed routes while Unreal had no usable navigation tiles. The contact checks use 25 cm samples along identified structural joints. The sweep checks cover their identified structural walls and slabs. The inspection checks exact duplicate static meshes and support for selected floor-mounted props. General mesh intersections still need triangle-level verification.

## Map repairs

- [Run 01 fixes](run_01_fixes.json) — Extended the utility-tunnel floor under both walls, connected the ceiling to the basement entrance and removed three superseded hidden proxies.
- [Run 02 fixes](run_02_fixes.json) and [Run 03 fixes](run_03_fixes.json) — Closed stair-landing edges at the existing level height and adjusted the navigation grid and bounds.
- [Run 04 navigation rebuild](run_04_navigation_rebuild.json) — Rebuilt navigation after Unreal finished asynchronous asset loading. The test then reached the server hall and storm tunnel.
- [Run 05 fixes](run_05_fixes.json) — Connected the front threshold and fire-escape discharge for AI and removed 242 retired hidden treads. The blocking stair ramps remain in place.
- [Package reference review](unused_packages.json) — Reviewed 198 Echo blockout meshes, quarantined six unused meshes, passed the facility test, then removed those six and reran the test.
- [Run 08 visual fixes](run_08_visual_fixes.json) — The screenshots showed tunnel hangers stopping short of the crown. Corrected 66 hanger connections and seated the skirting. Adjusted the test driver to wait for the character to stand before trying to attach at the elevator ladder after a randomized crouch.
- [Run 09 visual fixes](run_09_visual_fixes.json) — Offset coincident exterior facade faces at slab lines and between floors. Preserved wall-to-slab contact and the inside doorway dimensions.

## Final screenshots

[Overview](screenshots/Overview.jpg)

- [Basement Corridor](screenshots/Basement-Corridor.png)
- [Basement Drain Tunnel](screenshots/Basement-Drain-Tunnel.png)
- [Basement Emergency Stair](screenshots/Basement-Emergency-Stair.png)
- [Basement Main Stair](screenshots/Basement-Main-Stair.png)
- [Basement North East](screenshots/Basement-North-East.png)
- [Basement North Middle](screenshots/Basement-North-Middle.png)
- [Basement North West](screenshots/Basement-North-West.png)
- [Basement South Room 1](screenshots/Basement-South-Room-1.png)
- [Basement South Room 2](screenshots/Basement-South-Room-2.png)
- [Basement South Room 3](screenshots/Basement-South-Room-3.png)
- [Basement West Core](screenshots/Basement-West-Core.png)
- [Elevator Ladder](screenshots/Elevator-Ladder.png)
- [Fire Escape Exit](screenshots/Fire-Escape-Exit.png)
- [Front Entry](screenshots/Front-Entry.png)
- [Level 2 Corridor](screenshots/Level-2-Corridor.png)
- [Level 2 Emergency Stair](screenshots/Level-2-Emergency-Stair.png)
- [Level 2 Main Stair](screenshots/Level-2-Main-Stair.png)
- [Level 2 North East](screenshots/Level-2-North-East.png)
- [Level 2 North Middle](screenshots/Level-2-North-Middle.png)
- [Level 2 North West](screenshots/Level-2-North-West.png)
- [Level 2 Open Office](screenshots/Level-2-Open-Office.png)
- [Level 2 West Core](screenshots/Level-2-West-Core.png)
- [Level 3 Corridor](screenshots/Level-3-Corridor.png)
- [Level 3 Emergency Stair](screenshots/Level-3-Emergency-Stair.png)
- [Level 3 Main Stair](screenshots/Level-3-Main-Stair.png)
- [Level 3 North East](screenshots/Level-3-North-East.png)
- [Level 3 North Middle](screenshots/Level-3-North-Middle.png)
- [Level 3 North West](screenshots/Level-3-North-West.png)
- [Level 3 Server Hall](screenshots/Level-3-Server-Hall.png)
- [Level 3 South Room 1](screenshots/Level-3-South-Room-1.png)
- [Level 3 South Room 2](screenshots/Level-3-South-Room-2.png)
- [Level 3 South Room 3](screenshots/Level-3-South-Room-3.png)
- [Level 3 West Core](screenshots/Level-3-West-Core.png)
- [Loading Entry](screenshots/Loading-Entry.png)
- [Lobby Corridor](screenshots/Lobby-Corridor.png)
- [Lobby Emergency Stair](screenshots/Lobby-Emergency-Stair.png)
- [Lobby Loading Area](screenshots/Lobby-Loading-Area.png)
- [Lobby Main Stair](screenshots/Lobby-Main-Stair.png)
- [Lobby North East](screenshots/Lobby-North-East.png)
- [Lobby North Middle](screenshots/Lobby-North-Middle.png)
- [Lobby North West](screenshots/Lobby-North-West.png)
- [Lobby Reception](screenshots/Lobby-Reception.png)
- [Lobby West Core](screenshots/Lobby-West-Core.png)
- [Roof Helipad](screenshots/Roof-Helipad.png)
- [Roof Ladder](screenshots/Roof-Ladder.png)

## Verification after removing the automation

The temporary C++ test, editor-only dependency entry, helper scripts and test logs were removed. The test ran against the existing map without saving any test actors or creating a test map or assets. Windows Development Editor rebuilt successfully. The project was opened again and the ordinary player character passed its movement and collision smoke test.

[Runtime check](post_cleanup_runtime.json) — EchoTraversalCharacter, 42 cm radius, 180 cm capsule height, 45.0 cm jump, 116.0 cm crouched height, 246 structural collision probes with zero misses.
