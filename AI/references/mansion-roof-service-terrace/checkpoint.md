# Service terrace on the roof

The rooftop walk now continues around the back stair enclosure from the family terrace. Old ceiling faces beneath the service rooms form the structural deck. The paved top surfaces share the same 1.8 m scan repeat. The protection stays continuous on the other three sides. The 1.8 m opening leads into the terrace at the same height as the family roof.

| Parts | Work checked |
|---|---|
| `SM_Mansion_UpperLaundryCeiling`, `SM_Mansion_HousekeepingCeiling`, `SM_Mansion_UpperServiceGalleryCeiling` | Reused the existing slabs. Trimmed the gallery slab back to X2800 cm to remove the 10 cm overlap with the other two top faces. Retained the wall bearing under the seam. |
| `SM_Mansion_ServiceRoofTerraceSill` | Filled the 15 cm gap to the adjoining roof edge with supported structure. Probed the doorway and both sides of the new joint. |
| `SM_Mansion_ServiceRoofTerracePerimeter`, `SM_Mansion_FamilyRoofTerracePerimeter` | Installed the terrace perimeter before opening its entrance. Confirmed the retained protection on both sides of the crossing. |

| Step | Runs passed | Probes per run | Walking points |
|---|---:|---:|---:|
| [study](../../test_runs/mansion_room_r_deck_study.md) | 5 / 5 | 266 | 5 |
| [pave](../../test_runs/mansion_room_r_deck_pave.md) | 5 / 5 | 1,208 | 6 |
| [edge](../../test_runs/mansion_room_r_deck_edge.md) | 5 / 5 | 1,586 | 6 |
| [walk](../../test_runs/mansion_room_r_deck_walk.md) | 5 / 5 | 1,586 | 8 |

The new roof surfaces also passed five ceiling-join regression checks in each room below them. The continuous player route reached all 285 stops in five runs. The east roof branch retains its own work. [Full Windows route](../../test_runs/mansion_service_roof_circulation.md) · [Comparison and screenshots](comparison.jpg) · [Reference notes](notes.md)
