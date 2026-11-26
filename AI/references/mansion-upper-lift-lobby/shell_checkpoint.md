# UpperLiftLanding shell

The room now has a fitted slab, solid boundaries and a ceiling. The walkthrough crosses from the upper service hall, visits the interior edges and returns through the same frame. The approved frame offers 90 cm of measured clearance.

| Piece | Actor | Job |
|---|---|---|
| Floor | `SM_Mansion_GroundLiftCeiling` | Fits this room’s plan and joins the existing slabs. |
| North | `SM_Mansion_UpperLiftNorth` | Fits this room’s plan and joins the existing slabs. |
| East | `SM_Mansion_UpperLiftEast` | Fits this room’s plan and joins the existing slabs. |
| South | `SM_Mansion_UpperServiceHallNorth`, `SM_Mansion_UpperWalls` | Fits this room’s plan and joins the existing slabs. |
| West | `SM_Mansion_UpstairsServiceStairEast`, `SM_Mansion_GroundServiceStairEast` | One shared surface closes both adjoining rooms. |
| Ceiling | `SM_Mansion_UpperLiftCeiling` | Fits this room’s plan and joins the existing slabs. |

| Step | Fresh runs | Checks per run | Walking points per run | Unexpected gaps |
|---|---:|---:|---:|---:|
| [study](../../test_runs/mansion_room_f1_lift_study.md) | 5 / 5 | 0 | 3 | 0 |
| [floor](../../test_runs/mansion_room_f1_lift_floor.md) | 5 / 5 | 544 | 13 | 0 |
| [north](../../test_runs/mansion_room_f1_lift_north.md) | 5 / 5 | 143 | 13 | 0 |
| [east](../../test_runs/mansion_room_f1_lift_east.md) | 5 / 5 | 273 | 13 | 0 |
| [south](../../test_runs/mansion_room_f1_lift_south.md) | 5 / 5 | 143 | 13 | 0 |
| [west](../../test_runs/mansion_room_f1_lift_west.md) | 5 / 5 | 273 | 13 | 0 |
| [ceiling](../../test_runs/mansion_room_f1_lift_ceiling.md) | 5 / 5 | 263 | 13 | 0 |
| [edgefloor](../../test_runs/mansion_room_f1_lift_edgefloor.md) | 5 / 5 | 544 | 13 | 0 |
| [edgewalls](../../test_runs/mansion_room_f1_lift_edgewalls.md) | 5 / 5 | 52 | 13 | 0 |
| [edgetop](../../test_runs/mansion_room_f1_lift_edgetop.md) | 5 / 5 | 149 | 13 | 0 |
| [door](../../test_runs/mansion_room_f1_lift_door.md) | 5 / 5 | 12 | 13 | 0 |
| [walk](../../test_runs/mansion_room_f1_lift_walk.md) | 5 / 5 | 12 | 13 | 0 |

The guard keeps the shaft separate from the passage between the upstairs hall and rear service gallery. The shaft and ladder have their own checklist steps. [Before and after with reference photographs](compare_01.png) · [Reference notes](notes.md) · [Photo credits](sources.json)
