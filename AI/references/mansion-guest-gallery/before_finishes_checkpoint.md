# Guest gallery ceiling and door frames

The 25 cm ceiling slab is fitted with a soffit at Z355 and an upper surface at Z380. It overlaps the four supporting walls and joins the existing entry bridge. Eight CC0 Poly Haven door frames are installed at actor scale 1.0.

[Matched before and after](enclosure_before_after.jpg) · [Joint and frame views](ceiling_joints.jpg) · [Reference comparison](compare_02.jpg)

| Step | Fresh runs passed | Probes per final run | Waypoints | Unexpected gaps |
| --- | ---: | ---: | ---: | ---: |
| ceiling | 5/5 | 6918 | 26 | 0 |
| joins | 5/5 | 6918 | 26 | 0 |
| frames | 5/5 | 8038 | 47 | 0 |

Every run checks 212 ceiling-edge locations, the slab grid, all wall bases and corners, and the connection to the hall. Frame runs also check all eight inside clearances and jamb/head contact and walk through every frame in both directions. Wall tests ignore the ceiling and frames so added collision cannot hide a wall gap. Ceiling tests ignore the walls when proving the slab extends into its bearings.

| Opening | Minimum measured clear width (cm) |
| --- | ---: |
| WC_G | 90.0 |
| COAT | 90.0 |
| LIB | 110.0 |
| SERVICE | 130.0 |
| GUEST | 90.0 |
| LIVING | 170.0 |
| DINING | 165.0 |
| FOY | 175.0 |

## Differences still visible

| Rank | Real references | Current game | Next work |
| ---: | --- | --- | --- |
| 1 | Restrained plaster without a heavy mottled pattern. | The inherited plaster is too heavily mottled on the walls and soffit. | Finish the ceiling and wall material instances with the same approved scans. |
| 2 | Balanced indoor daylight and discreet fixtures. | The geometry is enclosed, but existing exterior fog and light make the empty gallery hazy and bright at openings. | Fit the planned interior lights and tune the room lighting in their checklist steps. |
| 3 | Frames lead into finished rooms with doors as needed. | The frames are fitted. Adjoining rooms and door leaves are pending. | Continue those rooms and their door interaction steps. |
| 4 | A few purposeful furniture groups and details. | This pass contains the requested structure and frames. | Continue furnishing and finishing steps after enclosure and light. |

No account or missing-asset blocker. The complete mansion and final visual finish remain unfinished. The first ceiling save was rejected by the old game preview file lock. That preview was closed and the save retried successfully. Frame attempt 1 found the provider frame's 2 cm sill at X930 Y995. Removed that separate sill from the gallery copies. Attempt 2 found a test-script error using editor-only metadata during play; source and license are now verified before play, with runtime package matching. Attempt 3 found 30 directional collision misses at the service frame; enabled two-sided collision on the gallery copies and added seam checks in both directions. Restarted all five runs after each correction. Failure evidence is preserved in AI/test_runs/mansion_gallery_frames_attempts.md and the three attempt_NN_fail.json receipts. Only fresh clean runs were counted.

[Earlier floor-and-wall checkpoint](before_enclosure_checkpoint.md)
