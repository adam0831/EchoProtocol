# ControlledVestibule shell

The room now has a fitted slab, solid boundaries and a ceiling. The walkthrough crosses from the upper service hall, visits the interior edges and returns through the same frame. The approved frame offers 90 cm of measured clearance.

| Piece | Actor | Job |
|---|---|---|
| Floor | `SM_Mansion_MudroomCeiling` | One shared surface closes both adjoining rooms. |
| North | `SM_Mansion_ControlledVestibuleNorth` | Fits this room’s plan and joins the existing slabs. |
| East | `SM_Mansion_ControlledVestibuleEast` | Fits this room’s plan and joins the existing slabs. |
| South | `SM_Mansion_UpperServiceHallNorth`, `SM_Mansion_UpperWalls` | Fits this room’s plan and joins the existing slabs. |
| West | `SM_Mansion_UpperLiftEast` | Fits this room’s plan and joins the existing slabs. |
| Ceiling | `SM_Mansion_ControlledVestibuleCeiling` | Fits this room’s plan and joins the existing slabs. |

| Step | Fresh runs | Checks per run | Walking points per run | Unexpected gaps |
|---|---:|---:|---:|---:|
| [study](../../test_runs/mansion_room_safe_hall_study.md) | 5 / 5 | 0 | 3 | 0 |
| [floor](../../test_runs/mansion_room_safe_hall_floor.md) | 5 / 5 | 559 | 14 | 0 |
| [north](../../test_runs/mansion_room_safe_hall_north.md) | 5 / 5 | 1,069 | 14 | 0 |
| [east](../../test_runs/mansion_room_safe_hall_east.md) | 5 / 5 | 1,639 | 14 | 0 |
| [south](../../test_runs/mansion_room_safe_hall_south.md) | 5 / 5 | 2,149 | 14 | 0 |
| [west](../../test_runs/mansion_room_safe_hall_west.md) | 5 / 5 | 2,719 | 14 | 0 |
| [ceiling](../../test_runs/mansion_room_safe_hall_ceiling.md) | 5 / 5 | 3,317 | 14 | 0 |
| [edgefloor](../../test_runs/mansion_room_safe_hall_edgefloor.md) | 5 / 5 | 3,691 | 14 | 0 |
| [edgewalls](../../test_runs/mansion_room_safe_hall_edgewalls.md) | 5 / 5 | 3,839 | 14 | 0 |
| [edgetop](../../test_runs/mansion_room_safe_hall_edgetop.md) | 5 / 5 | 4,171 | 14 | 0 |
| [door](../../test_runs/mansion_room_safe_hall_door.md) | 5 / 5 | 4,179 | 14 | 0 |
| [walk](../../test_runs/mansion_room_safe_hall_walk.md) | 5 / 5 | 4,179 | 14 | 0 |

The upper vestibule provides a clear approach from the bedroom hallway. The north connection stays solid until the adjoining room is fitted. The fitted east window is a separate step. [Before and after with reference photographs](compare_01.png) · [Reference notes](notes.md) · [Photo credits](sources.json)
