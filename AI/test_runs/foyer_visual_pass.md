# Windows foyer graphics pass

The before and after frames use the same first-person camera positions in Attack. The reference study compared daylight transitions, material response and doorframe depth with official Bodycam images. The fitted oak trim is specific to the mansion. [All four matched views](../references/foyer-visual-pass/all_views_before_after.jpg) · [Earlier Bodycam study](../references/bodycam-regression/notes.md) · [Bodycam official gallery](https://store.steampowered.com/app/2406770/Bodycam/)

| Step | Change | Checks |
|---|---|---|
| Baseline | Captured the front approach, foyer, gallery opening and study opening. The renderer logged 70 missing-usage warnings and 12 shadow overflows during the run. | [Five rendered baseline runs](foyer_visual_baseline.md) |
| Materials | Saved Nanite support for each of the 70 named materials or material instances. The asset paths and texture assignments stayed in place. | [Five checks](foyer_visual_materials.md) · [All 70 repaired assets](foyer_nanite_material_repair.json) |
| Shadows | Shortened 91 overly broad fixture ranges and stopped 16 older fill lights from casting redundant shadows. Enabled Nanite on 128 large opaque meshes while keeping full-resolution fallback geometry and their collision settings. The wider standalone view still triggered a local-light overflow at the 16-light limit, so the Windows configuration now reserves capacity for up to 32 filtered local shadows per pixel. | [Five rendered runs with zero overflows](foyer_visual_shadows.md) · [Lights and meshes](foyer_shadow_repair.json) · [Standalone results](foyer_visual_attack.md) |
| Foyer lighting | Reduced the intensity and amber cast of the pendants and spill from the adjoining rooms. Turned off two duplicate foyer fills. Retuned the scanned stone and plaster roughness and fine detail. | [Five checks](foyer_visual_lighting.md) · [Exact light and surface changes](foyer_lighting_repair.json) |
| Doorframes | Replaced the thin segmented trims with fitted jambs, mitered oak heads, eased edges and recessed metal stops. The gallery remains 175 × 210 cm clear and the study 90 × 210 cm. Both thresholds remain flush. | [Five checks with 18 traces per run](foyer_visual_frames.md) · [Actors and asset paths](foyer_doorframe_repair.json) |
| Sidearm glare | Applied a minimum roughness to the existing metal finish while preserving the source texture maps. The white reflection in the gallery frame became softer and the surface detail is still visible. | [Five checks](foyer_visual_glare.md) |
| Attack handoff | Added a Windows launch option that goes straight into Attack at the front entrance. The unflagged launch still follows the existing briefing flow. | [Five fresh standalone runs](foyer_visual_attack.md) |

The same select area of the foyer wall shifted from average RGB 151/125/94 to 143/122/97. In a fixed 1,710-pixel crop of the sidearm reflection, pixels with all three channels at least 245 fell from 144 to zero between the frame and glare steps. These are measurements of the saved images.

The final source audit checked 1,129 visible mesh entries and reported zero flags. The full estate traversal reached all 329 points in every one of five runs after the shadow and doorframe changes. [Traversal runs](mansion_foyer_current_regression.md) · [Source audit](mansion_final_asset_audit.json)

The graphics runs covered four fixed viewpoints and Attack startup. Standalone timing covers the stationary starting view on this Windows workstation. The foyer still has fewer signs of everyday use than the Bodycam references.
