# East roof terrace

The existing roof guarded the end of the service terrace. The first grid survey found two roof heights within the planned deck. The south portion rested on the safe room. The north portion was 3.25 m above the lower patio, with no roof between them.

| Actors | Problem | Fitted change |
|---|---|---|
| `SM_Mansion_EastPatioCanopy`, `SM_Mansion_EastPatioFrame` | The lower patio was open beneath the future deck. | Three beams connect the gallery wall to three columns at the patio edge. Their feet land on the existing slab. |
| `SM_Mansion_UpperServiceGalleryCeiling`, `SM_Mansion_UpperSafeRoomCeiling` | The new span has two joins to older slabs. | Matched the elevations and kept the joining faces square at the seams. |
| `SM_Mansion_EastRoofTerraceDeck` | The east terrace had no level walking surface. | Fitted a supported deck at Z740 cm and reused the CC0 Poly Haven pavers at their 1.8 m repeat. |
| `SM_Mansion_EastRoofTerracePerimeter`, `SM_Mansion_ServiceRoofTerracePerimeter` | The east terrace needed fall protection and a flush route. The first imported crossing sat 30 cm from the planned opening. | Installed 105 cm guards and matched the shared guard's original placement before opening the 180 cm crossing. |

| Step | Windows runs passed | Probes per run | Points reached per run |
|---|---:|---:|---:|
| [study](../../test_runs/mansion_room_r_east_study.md) | 5 / 5 | 180 | 5 |
| [bearing](../../test_runs/mansion_room_r_east_bearing.md) | 5 / 5 | 1,098 | 7 |
| [pave](../../test_runs/mansion_room_r_east_pave.md) | 5 / 5 | 1,442 | 7 |
| [edge](../../test_runs/mansion_room_r_east_edge.md) | 5 / 5 | 1,769 | 7 |
| [walk](../../test_runs/mansion_room_r_east_walk.md) | 5 / 5 | 1,769 | 9 |

The upstairs patio and its adjacent service roof both passed five repeat checks after the canopy and crossing were fitted. The lower patio is visibly dark under the new overhang. Fitted lights and exterior finish details remain on the checklist.

| Priority | Real terraces | Current game | Next change |
|---:|---|---|---|
| 1 | Shaded walks and textured planting beyond the guard | Deep shadow under the canopy and sparse distant grounds | Fit lights under the canopy and continue the estate planting pass. |
| 2 | Matte paving with a subdued surface and visible drainage | Strong highlights, repeating pavers and a clear crossing | Check diffuse daylight, drainage joints and paving variation in the exterior finish pass. |
| 3 | Coping or a finished metal and glass edge | Continuous solid concrete guards | Fit coping and service details at the existing safe height. |

[Reference notes](notes.md) · [Comparison and screenshots](comparison.jpg) · [Patio check](../../test_runs/mansion_room_ter_e_walk_regression.md) · [Service roof check](../../test_runs/mansion_room_r_deck_walk_regression.md)
