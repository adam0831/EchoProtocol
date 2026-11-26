# Guest gallery paint and lighting checkpoint

The gallery has separate matte wall and ceiling instances using the existing Poly Haven White Plaster 02 scan. The large dark mottling and coarse normal relief are reduced. Eight native-size provider fittings supply shadow-casting light. Fixed exposure and reduced close-range haze retain detail through the openings.

[Before and after](finishes_before_after.jpg) · [Reference comparison](compare_03.jpg) · [Research and source choice](finish_study.md) · [Five rendered checks](../../test_runs/mansion_gallery_lighting_views.md)

| Step | Fresh runs passed | Probes in each final run | Waypoints reached | Gaps |
| --- | ---: | ---: | ---: | ---: |
| ceilingfinish | 5/5 | 8038 | 47 | 0 |
| wallfinish | 5/5 | 8038 | 47 | 0 |
| lighting | 5/5 | 8046 | 47 | 0 |

All runs use the real 180 cm walking character, pass through the eight frames in both directions, and check the existing floor, wall and ceiling joints. Material tests read the saved source textures, colour spaces, instance controls and master defaults. Light runs check eight fixtures, ceiling contact, light output, shadows and manual exposure. Five independently rendered sets are archived under lighting_runs/.

| View | White clipping before | White clipping after |
| --- | ---: | ---: |
| west | 0.99% | 0.00% |
| east | 6.29% | 0.00% |
| connection | 0.99% | 0.00% |
| return | 14.00% | 0.00% |

White clipping means all three 8-bit channels are at least 250. This measures the saved rendered images, not scene-referred luminance or every possible player view. The two gallery floor samples must remain between 45 and 235 in mean brightness, with under 1% clipped floor pixels. Both main views pass.

## What changed

- Ceiling colour contrast 0.10 and normal strength 0.08. Wall colour contrast 0.16 and normal strength 0.13. Fine scan variation remains visible up close. Matte roughness means are 0.86 and 0.80.
- Existing M_Surface_Master now has exposed finish controls. Their defaults are 1.0, preserving existing instances. Only the gallery and its shared front hall partition use the new tuned paint instances.
- Eight 91.22 cm Poly Haven linear fixtures, scale 1.0, touch the ceiling. Each has a downward 4000 lumen, 4000 K rect light with shadows. No luminous placeholder meshes were added.
- Fixed exposure uses ISO 800, 1/60 s, f/4, EV100 about 6.91. Bloom is 0.10. Daylight is 4000 lux with a softer source. Haze density is 0.001 and starts at 40 m.
- The first lighting preview recovered exterior detail but made the gallery too dark. It failed the image checks before any clean lighting run was counted. Preserved that trial, then increased fixture output and adjusted exposure before restarting. See AI/test_runs/mansion_gallery_lighting_attempts.md.

## Remaining differences from the photos

| Rank | Current difference | Next work |
| ---: | --- | --- |
| 1 | Gallery is empty, while the reference homes have purposeful furniture or display groups. | Add the planned main furniture group without obstructing circulation. |
| 2 | Side openings still lead to unfinished adjoining rooms, and door leaves are pending. | Continue the adjoining rooms and their working doors. |
| 3 | Frame surfaces are more weathered than the quiet reference joinery, and finishing details remain sparse. | Refine those surfaces and fitted details in the next room-detail pass. |
| 4 | The surrounding estate and other rooms are still under construction. | Continue their existing checklist tasks. |

No current account or missing-asset blocker. This finishes the requested gallery paint and lighting pass. It does not complete the full mansion or establish a frame-rate guarantee.
