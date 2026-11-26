# Bodycam graphics pass

## Iteration 00 pending capture

- The local Faultline project contains /Game/Maps/11. Its saved package contains House_A, House_B and SampleLayout, which match the brief and the Starter Kit JSON. The larger L_Xinyi_ShopStreet has different geometry.
- The local Windows project directory has no Git metadata. No branch or commits were created.
- The Mac reports Apple M2 Ultra (arm64), macOS 26.5 and UE 5.8. Epic lists software Lumen on M1+ and Virtual Shadow Maps on M2+ with beta support. Render features and performance in this project still require an actual Mac run. [Epic macOS requirements](https://dev.epicgames.com/documentation/unreal-engine/macos-development-requirements-for-unreal-engine)
- No Unreal MCP server is connected. Run AI/scripts/00_capture_baseline.py from the existing sample level in the Mac editor. The script prepares the six hidden cameras and captures each at 1920 × 1080 through Unreal AutomationLibrary.
- Awaiting six PNGs and the Shot_01 Mac stats. No image review, performance result, content edits or render setting changes have been recorded.

## Initial script review

| File and line | Symptom | Cause | Status |
| --- | --- | --- | --- |
| Tools/replace_todo_actors.py:32 | A material path in a TODO rule is rejected | The loader accepts only StaticMesh | Add support for MaterialInterface after baseline |
| Tools/replace_todo_actors.py:72 | The replacement group needs one Undo | The active local implementation already uses ScopedEditorTransaction | Verify against the Mac copy and the material path |
| Starter Kit/import_blockout_kit.py:38 | The importer can select an unintended package if names share a substring | Its fallback searches by substring and returns the first StaticMesh match | Validate the 13 actual mesh paths and metadata in the sample |
| Starter Kit/build_sample_layout.py:34 | A partial level can be created when an input mesh cannot be found | The script resolves assets during placement and skips missing items | Review preflight after baseline |
| AI/export_asset_manifest.py:28 | Mesh sizes are exported from actual bounds | Bounds are measured in centimetres and redirectors are skipped | Re-run on Mac at the end |

Floor overlaps, roof/column contact, window sills, actual door clearance and the House_B stair-to-roof transition are pending in-editor validation. No geometry fixes have been applied.

## Material previews

The proposed sources and verified API download URLs are recorded in AI/polyhaven_sources.json. The 4K selections are candidates for close-up uses in Shots 02, 04 and 05. Other placements will use the 2K versions when assigned.

## Playable Xinyi Shop Street baseline (Windows)

All six 1920 × 1080 images in AI/screenshots/shopstreet/iter_00 were opened and reviewed in order. The starter sample baseline above is a separate map.

| Shot | Visible problems |
| --- | --- |
| Shot_01 | Tall thin cover slabs dominate the street; repeat bands on their faces; abrupt paving transition; protruding generic shop frames; sharp crate silhouette. |
| Shot_02 | Bare square door jamb and lintel, blown-out interior plaster, repeated stains, hard floor and ceiling contact lines, sparse interior. |
| Shot_03 | Near-blank light roof slabs, razor-sharp roof perimeter, repeated identical bays and hard horizontal banding; black horizon beyond the map. |
| Shot_04 | Crate reads as a dark geometric box; concrete cover has straight unchipped edges and regular stains; smooth flooring and opaque window panels. |
| Shot_05 | Hard vertical joint, repetitive low-frequency wall pattern, blank render on the facade infill, little separation at the wall base. |
| Shot_06 | Repeated rectangular building massing, unbroken roof planes, sparse rear elevations, hard cut to the black exterior. |
 
No distinct blockout grid was visible in this contact sheet. The slab silhouettes and bare junctions still give the blockout away. The baseline uses the previously saved game map; no scene-wide material reassignment has been approved by visual comparison yet.

## Surface candidates and validation

- Candidate master: distance-faded eight-layer height-map march, packed AO/roughness/metal, world-space macro variation, low-height and AO grime, AO-based wear, optional wetness (0 by default), and a distance-faded Poly Haven detail normal. Instances use red_brick, grey_plaster, concrete_floor, asphalt_02, and wood_planks. No settings were promoted to the playable map.
- Iterations 01–02: opened all six images from both iterations. The first short-delay frame showed checker materials. Runtime logs in iteration 01 also identified Nanite usage failures for imported facade and lamp materials. The preview uses conventional mesh rendering in iteration 02. Shot_01 still showed transient checker materials even though the six final runtime logs had no shader-compile or Nanite usage errors.
- Iteration 03: increased the screenshot warm-up to 90 frames. Shot_01 shows the candidate materials without checker fallback. The trial wood box is still visibly a rectangular proxy, and the tall concrete slabs still read as blockout.
- Windows standalone DX12 at Shot_01, 1920 × 1080, 180 steady-state frames: baseline 4.47 ms median / 6.82 ms p95, 1.61 ms median GPU, 163 median draw calls. Corrected surface preview 2.25 ms median / 2.54 ms p95, 1.33 ms median GPU, 224 median draw calls. These runs do not validate Mac or iPhone performance, or the cost of the camera effect.
- M_PP_Bodycam and MI_PP_Bodycam were built as separate assets. The editor build recorded no shader errors or warnings for the post-process candidate. Player-camera binding, runtime visual validation, shader complexity, and cost have yet to pass.

### Iteration 03 decision

Opened all six warmed captures. Shot_01 and Shot_04 show the Poly Haven wood grain, but the test crate silhouette is worse than the previous detailed mesh. Shot_02 still has an overexposed right wall and a bare door edge. Shot_03 still has a blank-looking roof and a hard black horizon. Shot_05 still shows repetitive wall staining and sharp joints. Shot_06 still exposes the repeating roof and cover geometry. Reject promotion of this iteration to the playable map. Keep the candidate assets and captures for further development. No final six-shot acceptance, camera-effect performance test or shader complexity pass was recorded.

## Shop Street structural and actor audit

Actor inventory: 1014 rows. 40 explicitly open location rationales.

### Corrections applied

| Actor | Problem | Change | Real-world reason |
| --- | --- | --- | --- |
| North_Shop_1_Wall_400x300_08 | 10 cm side-wall overlap at facade/rear wall | Y 3600.0 → 3605.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_1_Wall_400x300_12 | 10 cm side-wall overlap at facade/rear wall | Y 5200.0 → 5195.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_1_Wall_400x300_13 | 10 cm side-wall overlap at facade/rear wall | Y 3600.0 → 3605.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_1_Wall_400x300_17 | 10 cm side-wall overlap at facade/rear wall | Y 5200.0 → 5195.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_1_Wall_400x300_25 | 10 cm side-wall overlap at facade/rear wall | Y 3600.0 → 3605.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_1_Wall_400x300_29 | 10 cm side-wall overlap at facade/rear wall | Y 5200.0 → 5195.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_1_Wall_400x300_30 | 10 cm side-wall overlap at facade/rear wall | Y 3600.0 → 3605.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_1_Wall_400x300_34 | 10 cm side-wall overlap at facade/rear wall | Y 5200.0 → 5195.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_2_Wall_400x300_41 | 10 cm side-wall overlap at facade/rear wall | Y 3600.0 → 3605.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_2_Wall_400x300_45 | 10 cm side-wall overlap at facade/rear wall | Y 5200.0 → 5195.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_2_Wall_400x300_46 | 10 cm side-wall overlap at facade/rear wall | Y 3600.0 → 3605.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_2_Wall_400x300_50 | 10 cm side-wall overlap at facade/rear wall | Y 5200.0 → 5195.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_2_Wall_400x300_58 | 10 cm side-wall overlap at facade/rear wall | Y 3600.0 → 3605.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_2_Wall_400x300_62 | 10 cm side-wall overlap at facade/rear wall | Y 5200.0 → 5195.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_2_Wall_400x300_63 | 10 cm side-wall overlap at facade/rear wall | Y 3600.0 → 3605.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_2_Wall_400x300_67 | 10 cm side-wall overlap at facade/rear wall | Y 5200.0 → 5195.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_3_Wall_400x300_75 | 10 cm side-wall overlap at facade/rear wall | Y 3600.0 → 3605.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_3_Wall_400x300_79 | 10 cm side-wall overlap at facade/rear wall | Y 5200.0 → 5195.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_3_Wall_400x300_80 | 10 cm side-wall overlap at facade/rear wall | Y 3600.0 → 3605.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_3_Wall_400x300_84 | 10 cm side-wall overlap at facade/rear wall | Y 5200.0 → 5195.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_3_Wall_400x300_92 | 10 cm side-wall overlap at facade/rear wall | Y 3600.0 → 3605.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_3_Wall_400x300_96 | 10 cm side-wall overlap at facade/rear wall | Y 5200.0 → 5195.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_3_Wall_400x300_97 | 10 cm side-wall overlap at facade/rear wall | Y 3600.0 → 3605.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| North_Shop_3_Wall_400x300_101 | 10 cm side-wall overlap at facade/rear wall | Y 5200.0 → 5195.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_1_Wall_400x300_109 | 10 cm side-wall overlap at facade/rear wall | Y 2400.0 → 2395.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_1_Wall_400x300_113 | 10 cm side-wall overlap at facade/rear wall | Y 800.0 → 805.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_1_Wall_400x300_114 | 10 cm side-wall overlap at facade/rear wall | Y 2400.0 → 2395.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_1_Wall_400x300_118 | 10 cm side-wall overlap at facade/rear wall | Y 800.0 → 805.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_1_Wall_400x300_126 | 10 cm side-wall overlap at facade/rear wall | Y 2400.0 → 2395.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_1_Wall_400x300_130 | 10 cm side-wall overlap at facade/rear wall | Y 800.0 → 805.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_1_Wall_400x300_131 | 10 cm side-wall overlap at facade/rear wall | Y 2400.0 → 2395.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_1_Wall_400x300_135 | 10 cm side-wall overlap at facade/rear wall | Y 800.0 → 805.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_2_Wall_400x300_142 | 10 cm side-wall overlap at facade/rear wall | Y 2400.0 → 2395.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_2_Wall_400x300_146 | 10 cm side-wall overlap at facade/rear wall | Y 800.0 → 805.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_2_Wall_400x300_147 | 10 cm side-wall overlap at facade/rear wall | Y 2400.0 → 2395.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_2_Wall_400x300_151 | 10 cm side-wall overlap at facade/rear wall | Y 800.0 → 805.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_2_Wall_400x300_159 | 10 cm side-wall overlap at facade/rear wall | Y 2400.0 → 2395.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_2_Wall_400x300_163 | 10 cm side-wall overlap at facade/rear wall | Y 800.0 → 805.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_2_Wall_400x300_164 | 10 cm side-wall overlap at facade/rear wall | Y 2400.0 → 2395.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_2_Wall_400x300_168 | 10 cm side-wall overlap at facade/rear wall | Y 800.0 → 805.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_3_Wall_400x300_176 | 10 cm side-wall overlap at facade/rear wall | Y 2400.0 → 2395.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_3_Wall_400x300_180 | 10 cm side-wall overlap at facade/rear wall | Y 800.0 → 805.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_3_Wall_400x300_181 | 10 cm side-wall overlap at facade/rear wall | Y 2400.0 → 2395.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_3_Wall_400x300_185 | 10 cm side-wall overlap at facade/rear wall | Y 800.0 → 805.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_3_Wall_400x300_193 | 10 cm side-wall overlap at facade/rear wall | Y 2400.0 → 2395.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_3_Wall_400x300_197 | 10 cm side-wall overlap at facade/rear wall | Y 800.0 → 805.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_3_Wall_400x300_198 | 10 cm side-wall overlap at facade/rear wall | Y 2400.0 → 2395.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |
| South_Shop_3_Wall_400x300_202 | 10 cm side-wall overlap at facade/rear wall | Y 800.0 → 805.0; local X scale 1 → 0.975 (400 → 390 cm) | The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |

### Every level actor

| Actor | Folder | Mesh | Position in cm | Scale | Why it exists here |
| --- | --- | --- | --- | --- | --- |
| Alley A connection | ShopStreet |  | 2400.0, 5900.0, 100.0 | 1.000, 1.000, 1.000 | Alley connection marker for checking pedestrian routes. |
| Alley B connection | ShopStreet |  | 5200.0, 100.0, 100.0 | 1.000, 1.000, 1.000 | Alley connection marker for checking pedestrian routes. |
| Daylight ／ fixed exposure | EnvironmentArt |  | 0.0, 0.0, 0.0 | 1.000, 1.000, 1.000 | Lighting or image simulation actor with no physical street object. |
| Interior ／ ceiling bounce | EnvironmentArt |  | 860.0, 3650.0, 258.0 | 1.000, 1.000, 1.000 | Provides light for the interior circulation; represents fixture bounce. |
| Interior ／ ceiling bounce | EnvironmentArt |  | 860.0, 4850.0, 258.0 | 1.000, 1.000, 1.000 | Provides light for the interior circulation; represents fixture bounce. |
| Interior ／ ceiling bounce | EnvironmentArt |  | 3660.0, 3650.0, 258.0 | 1.000, 1.000, 1.000 | Provides light for the interior circulation; represents fixture bounce. |
| Interior ／ ceiling bounce | EnvironmentArt |  | 3660.0, 4850.0, 258.0 | 1.000, 1.000, 1.000 | Provides light for the interior circulation; represents fixture bounce. |
| Interior ／ ceiling bounce | EnvironmentArt |  | 6460.0, 3650.0, 258.0 | 1.000, 1.000, 1.000 | Provides light for the interior circulation; represents fixture bounce. |
| Interior ／ ceiling bounce | EnvironmentArt |  | 6460.0, 4850.0, 258.0 | 1.000, 1.000, 1.000 | Provides light for the interior circulation; represents fixture bounce. |
| Interior ／ ceiling bounce | EnvironmentArt |  | 860.0, 2350.0, 258.0 | 1.000, 1.000, 1.000 | Provides light for the interior circulation; represents fixture bounce. |
| Interior ／ ceiling bounce | EnvironmentArt |  | 860.0, 1150.0, 258.0 | 1.000, 1.000, 1.000 | Provides light for the interior circulation; represents fixture bounce. |
| Interior ／ ceiling bounce | EnvironmentArt |  | 3660.0, 2350.0, 258.0 | 1.000, 1.000, 1.000 | Provides light for the interior circulation; represents fixture bounce. |
| Interior ／ ceiling bounce | EnvironmentArt |  | 3660.0, 1150.0, 258.0 | 1.000, 1.000, 1.000 | Provides light for the interior circulation; represents fixture bounce. |
| Interior ／ ceiling bounce | EnvironmentArt |  | 6460.0, 2350.0, 258.0 | 1.000, 1.000, 1.000 | Provides light for the interior circulation; represents fixture bounce. |
| Interior ／ ceiling bounce | EnvironmentArt |  | 6460.0, 1150.0, 258.0 | 1.000, 1.000, 1.000 | Provides light for the interior circulation; represents fixture bounce. |
| North_Shop_1_Floor_400x400_301 | North_Shop_1 | SM_BO_Floor_400x400 | 600.0, 3600.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_1_Floor_400x400_302 | North_Shop_1 | SM_BO_Floor_400x400 | 600.0, 3600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_1_Floor_400x400_303 | North_Shop_1 | SM_BO_Floor_400x400 | 600.0, 4000.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_1_Floor_400x400_304 | North_Shop_1 | SM_BO_Floor_400x400 | 600.0, 4000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_1_Floor_400x400_305 | North_Shop_1 | SM_BO_Floor_400x400 | 600.0, 4400.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_1_Floor_400x400_306 | North_Shop_1 | SM_BO_Floor_400x400 | 600.0, 4400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_1_Floor_400x400_307 | North_Shop_1 | SM_BO_Floor_400x400 | 600.0, 4800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_1_Floor_400x400_308 | North_Shop_1 | SM_BO_Floor_400x400 | 600.0, 4800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_1_Floor_400x400_309 | North_Shop_1 | SM_BO_Floor_400x400 | 600.0, 5200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_1_Floor_400x400_310 | North_Shop_1 | SM_BO_Floor_400x400 | 600.0, 5200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_1_Floor_400x400_311 | North_Shop_1 | SM_BO_Floor_400x400 | 1000.0, 3600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_1_Floor_400x400_312 | North_Shop_1 | SM_BO_Floor_400x400 | 1000.0, 4000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_1_Floor_400x400_313 | North_Shop_1 | SM_BO_Floor_400x400 | 1000.0, 4400.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_1_Floor_400x400_314 | North_Shop_1 | SM_BO_Floor_400x400 | 1000.0, 4400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_1_Floor_400x400_315 | North_Shop_1 | SM_BO_Floor_400x400 | 1000.0, 4800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_1_Floor_400x400_316 | North_Shop_1 | SM_BO_Floor_400x400 | 1000.0, 4800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_1_Floor_400x400_317 | North_Shop_1 | SM_BO_Floor_400x400 | 1000.0, 5200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_1_Floor_400x400_318 | North_Shop_1 | SM_BO_Floor_400x400 | 1000.0, 5200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_1_Floor_400x400_319 | North_Shop_1 | SM_BO_Floor_400x400 | 1400.0, 3600.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_1_Floor_400x400_320 | North_Shop_1 | SM_BO_Floor_400x400 | 1400.0, 3600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_1_Floor_400x400_321 | North_Shop_1 | SM_BO_Floor_400x400 | 1400.0, 4000.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_1_Floor_400x400_322 | North_Shop_1 | SM_BO_Floor_400x400 | 1400.0, 4000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_1_Floor_400x400_323 | North_Shop_1 | SM_BO_Floor_400x400 | 1400.0, 4400.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_1_Floor_400x400_324 | North_Shop_1 | SM_BO_Floor_400x400 | 1400.0, 4400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_1_Floor_400x400_325 | North_Shop_1 | SM_BO_Floor_400x400 | 1400.0, 4800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_1_Floor_400x400_326 | North_Shop_1 | SM_BO_Floor_400x400 | 1400.0, 4800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_1_Floor_400x400_327 | North_Shop_1 | SM_BO_Floor_400x400 | 1400.0, 5200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_1_Floor_400x400_328 | North_Shop_1 | SM_BO_Floor_400x400 | 1400.0, 5200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_1_Floor_400x400_329 | North_Shop_1 | SM_BO_Floor_400x400 | 1800.0, 3600.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_1_Floor_400x400_330 | North_Shop_1 | SM_BO_Floor_400x400 | 1800.0, 3600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_1_Floor_400x400_331 | North_Shop_1 | SM_BO_Floor_400x400 | 1800.0, 4000.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_1_Floor_400x400_332 | North_Shop_1 | SM_BO_Floor_400x400 | 1800.0, 4000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_1_Floor_400x400_333 | North_Shop_1 | SM_BO_Floor_400x400 | 1800.0, 4400.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_1_Floor_400x400_334 | North_Shop_1 | SM_BO_Floor_400x400 | 1800.0, 4400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_1_Floor_400x400_335 | North_Shop_1 | SM_BO_Floor_400x400 | 1800.0, 4800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_1_Floor_400x400_336 | North_Shop_1 | SM_BO_Floor_400x400 | 1800.0, 4800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_1_Floor_400x400_337 | North_Shop_1 | SM_BO_Floor_400x400 | 1800.0, 5200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_1_Floor_400x400_338 | North_Shop_1 | SM_BO_Floor_400x400 | 1800.0, 5200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_1_Stairs_120x300_01 | North_Shop_1 | SM_BO_Stairs_120x300 | 1000.0, 3976.0, 0.0 | 1.000, 1.000, 1.000 | Serves the occupied upper floor; the stair is indoors in this map. |
| North_Shop_1_Wall_400x300_01 | North_Shop_1 | SM_BO_Wall_400x300 | 600.0, 5400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_02 | North_Shop_1 | SM_BO_Wall_400x300 | 1000.0, 3400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_03 | North_Shop_1 | SM_BO_Wall_400x300 | 1000.0, 5400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_04 | North_Shop_1 | SM_BO_Wall_400x300 | 1400.0, 3400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_05 | North_Shop_1 | SM_BO_Wall_400x300 | 1400.0, 5400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_06 | North_Shop_1 | SM_BO_Wall_400x300 | 1800.0, 3400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_07 | North_Shop_1 | SM_BO_Wall_400x300 | 1800.0, 5400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_08 | North_Shop_1 | SM_BO_Wall_400x300 | 410.0, 3605.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_09 | North_Shop_1 | SM_BO_Wall_400x300 | 410.0, 4000.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_10 | North_Shop_1 | SM_BO_Wall_400x300 | 410.0, 4400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_11 | North_Shop_1 | SM_BO_Wall_400x300 | 410.0, 4800.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_12 | North_Shop_1 | SM_BO_Wall_400x300 | 410.0, 5195.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_13 | North_Shop_1 | SM_BO_Wall_400x300 | 1990.0, 3605.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_14 | North_Shop_1 | SM_BO_Wall_400x300 | 1990.0, 4000.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_15 | North_Shop_1 | SM_BO_Wall_400x300 | 1990.0, 4400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_16 | North_Shop_1 | SM_BO_Wall_400x300 | 1990.0, 4800.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_17 | North_Shop_1 | SM_BO_Wall_400x300 | 1990.0, 5195.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_18 | North_Shop_1 | SM_BO_Wall_400x300 | 600.0, 5400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_19 | North_Shop_1 | SM_BO_Wall_400x300 | 1000.0, 3400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_20 | North_Shop_1 | SM_BO_Wall_400x300 | 1000.0, 5400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_21 | North_Shop_1 | SM_BO_Wall_400x300 | 1400.0, 3400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_22 | North_Shop_1 | SM_BO_Wall_400x300 | 1400.0, 5400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_23 | North_Shop_1 | SM_BO_Wall_400x300 | 1800.0, 3400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_24 | North_Shop_1 | SM_BO_Wall_400x300 | 1800.0, 5400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_25 | North_Shop_1 | SM_BO_Wall_400x300 | 410.0, 3605.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_26 | North_Shop_1 | SM_BO_Wall_400x300 | 410.0, 4000.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_27 | North_Shop_1 | SM_BO_Wall_400x300 | 410.0, 4400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_28 | North_Shop_1 | SM_BO_Wall_400x300 | 410.0, 4800.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_29 | North_Shop_1 | SM_BO_Wall_400x300 | 410.0, 5195.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_30 | North_Shop_1 | SM_BO_Wall_400x300 | 1990.0, 3605.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_31 | North_Shop_1 | SM_BO_Wall_400x300 | 1990.0, 4000.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_32 | North_Shop_1 | SM_BO_Wall_400x300 | 1990.0, 4400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_33 | North_Shop_1 | SM_BO_Wall_400x300 | 1990.0, 4800.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_400x300_34 | North_Shop_1 | SM_BO_Wall_400x300 | 1990.0, 5195.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_1_Wall_Door_400x300_01 | North_Shop_1 | SM_BO_Wall_Door_400x300 | 600.0, 3400.0, 0.0 | 1.000, 1.000, 1.000 | Ground-level entry or service exit. A real frame and threshold are still needed. |
| North_Shop_1_Wall_Window_400x300_01 | North_Shop_1 | SM_BO_Wall_Window_400x300 | 600.0, 3400.0, 300.0 | 1.000, 1.000, 1.000 | Provides daylight at the upper facade; alignment with the applied facade needs checking. |
| North_Shop_2_Floor_400x400_339 | North_Shop_2 | SM_BO_Floor_400x400 | 3400.0, 3600.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_2_Floor_400x400_340 | North_Shop_2 | SM_BO_Floor_400x400 | 3400.0, 3600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_2_Floor_400x400_341 | North_Shop_2 | SM_BO_Floor_400x400 | 3400.0, 4000.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_2_Floor_400x400_342 | North_Shop_2 | SM_BO_Floor_400x400 | 3400.0, 4000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_2_Floor_400x400_343 | North_Shop_2 | SM_BO_Floor_400x400 | 3400.0, 4400.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_2_Floor_400x400_344 | North_Shop_2 | SM_BO_Floor_400x400 | 3400.0, 4400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_2_Floor_400x400_345 | North_Shop_2 | SM_BO_Floor_400x400 | 3400.0, 4800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_2_Floor_400x400_346 | North_Shop_2 | SM_BO_Floor_400x400 | 3400.0, 4800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_2_Floor_400x400_347 | North_Shop_2 | SM_BO_Floor_400x400 | 3400.0, 5200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_2_Floor_400x400_348 | North_Shop_2 | SM_BO_Floor_400x400 | 3400.0, 5200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_2_Floor_400x400_349 | North_Shop_2 | SM_BO_Floor_400x400 | 3800.0, 3600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_2_Floor_400x400_350 | North_Shop_2 | SM_BO_Floor_400x400 | 3800.0, 4000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_2_Floor_400x400_351 | North_Shop_2 | SM_BO_Floor_400x400 | 3800.0, 4400.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_2_Floor_400x400_352 | North_Shop_2 | SM_BO_Floor_400x400 | 3800.0, 4400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_2_Floor_400x400_353 | North_Shop_2 | SM_BO_Floor_400x400 | 3800.0, 4800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_2_Floor_400x400_354 | North_Shop_2 | SM_BO_Floor_400x400 | 3800.0, 4800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_2_Floor_400x400_355 | North_Shop_2 | SM_BO_Floor_400x400 | 3800.0, 5200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_2_Floor_400x400_356 | North_Shop_2 | SM_BO_Floor_400x400 | 3800.0, 5200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_2_Floor_400x400_357 | North_Shop_2 | SM_BO_Floor_400x400 | 4200.0, 3600.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_2_Floor_400x400_358 | North_Shop_2 | SM_BO_Floor_400x400 | 4200.0, 3600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_2_Floor_400x400_359 | North_Shop_2 | SM_BO_Floor_400x400 | 4200.0, 4000.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_2_Floor_400x400_360 | North_Shop_2 | SM_BO_Floor_400x400 | 4200.0, 4000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_2_Floor_400x400_361 | North_Shop_2 | SM_BO_Floor_400x400 | 4200.0, 4400.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_2_Floor_400x400_362 | North_Shop_2 | SM_BO_Floor_400x400 | 4200.0, 4400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_2_Floor_400x400_363 | North_Shop_2 | SM_BO_Floor_400x400 | 4200.0, 4800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_2_Floor_400x400_364 | North_Shop_2 | SM_BO_Floor_400x400 | 4200.0, 4800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_2_Floor_400x400_365 | North_Shop_2 | SM_BO_Floor_400x400 | 4200.0, 5200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_2_Floor_400x400_366 | North_Shop_2 | SM_BO_Floor_400x400 | 4200.0, 5200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_2_Floor_400x400_367 | North_Shop_2 | SM_BO_Floor_400x400 | 4600.0, 3600.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_2_Floor_400x400_368 | North_Shop_2 | SM_BO_Floor_400x400 | 4600.0, 3600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_2_Floor_400x400_369 | North_Shop_2 | SM_BO_Floor_400x400 | 4600.0, 4000.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_2_Floor_400x400_370 | North_Shop_2 | SM_BO_Floor_400x400 | 4600.0, 4000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_2_Floor_400x400_371 | North_Shop_2 | SM_BO_Floor_400x400 | 4600.0, 4400.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_2_Floor_400x400_372 | North_Shop_2 | SM_BO_Floor_400x400 | 4600.0, 4400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_2_Floor_400x400_373 | North_Shop_2 | SM_BO_Floor_400x400 | 4600.0, 4800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_2_Floor_400x400_374 | North_Shop_2 | SM_BO_Floor_400x400 | 4600.0, 4800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_2_Floor_400x400_375 | North_Shop_2 | SM_BO_Floor_400x400 | 4600.0, 5200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_2_Floor_400x400_376 | North_Shop_2 | SM_BO_Floor_400x400 | 4600.0, 5200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_2_Stairs_120x300_02 | North_Shop_2 | SM_BO_Stairs_120x300 | 3800.0, 3976.0, 0.0 | 1.000, 1.000, 1.000 | Serves the occupied upper floor; the stair is indoors in this map. |
| North_Shop_2_Wall_400x300_35 | North_Shop_2 | SM_BO_Wall_400x300 | 3400.0, 5400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_36 | North_Shop_2 | SM_BO_Wall_400x300 | 3800.0, 3400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_37 | North_Shop_2 | SM_BO_Wall_400x300 | 4200.0, 3400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_38 | North_Shop_2 | SM_BO_Wall_400x300 | 4200.0, 5400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_39 | North_Shop_2 | SM_BO_Wall_400x300 | 4600.0, 3400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_40 | North_Shop_2 | SM_BO_Wall_400x300 | 4600.0, 5400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_41 | North_Shop_2 | SM_BO_Wall_400x300 | 3210.0, 3605.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_42 | North_Shop_2 | SM_BO_Wall_400x300 | 3210.0, 4000.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_43 | North_Shop_2 | SM_BO_Wall_400x300 | 3210.0, 4400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_44 | North_Shop_2 | SM_BO_Wall_400x300 | 3210.0, 4800.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_45 | North_Shop_2 | SM_BO_Wall_400x300 | 3210.0, 5195.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_46 | North_Shop_2 | SM_BO_Wall_400x300 | 4790.0, 3605.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_47 | North_Shop_2 | SM_BO_Wall_400x300 | 4790.0, 4000.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_48 | North_Shop_2 | SM_BO_Wall_400x300 | 4790.0, 4400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_49 | North_Shop_2 | SM_BO_Wall_400x300 | 4790.0, 4800.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_50 | North_Shop_2 | SM_BO_Wall_400x300 | 4790.0, 5195.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_51 | North_Shop_2 | SM_BO_Wall_400x300 | 3400.0, 5400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_52 | North_Shop_2 | SM_BO_Wall_400x300 | 3800.0, 3400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_53 | North_Shop_2 | SM_BO_Wall_400x300 | 3800.0, 5400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_54 | North_Shop_2 | SM_BO_Wall_400x300 | 4200.0, 3400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_55 | North_Shop_2 | SM_BO_Wall_400x300 | 4200.0, 5400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_56 | North_Shop_2 | SM_BO_Wall_400x300 | 4600.0, 3400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_57 | North_Shop_2 | SM_BO_Wall_400x300 | 4600.0, 5400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_58 | North_Shop_2 | SM_BO_Wall_400x300 | 3210.0, 3605.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_59 | North_Shop_2 | SM_BO_Wall_400x300 | 3210.0, 4000.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_60 | North_Shop_2 | SM_BO_Wall_400x300 | 3210.0, 4400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_61 | North_Shop_2 | SM_BO_Wall_400x300 | 3210.0, 4800.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_62 | North_Shop_2 | SM_BO_Wall_400x300 | 3210.0, 5195.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_63 | North_Shop_2 | SM_BO_Wall_400x300 | 4790.0, 3605.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_64 | North_Shop_2 | SM_BO_Wall_400x300 | 4790.0, 4000.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_65 | North_Shop_2 | SM_BO_Wall_400x300 | 4790.0, 4400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_66 | North_Shop_2 | SM_BO_Wall_400x300 | 4790.0, 4800.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_400x300_67 | North_Shop_2 | SM_BO_Wall_400x300 | 4790.0, 5195.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_2_Wall_Door_400x300_02 | North_Shop_2 | SM_BO_Wall_Door_400x300 | 3400.0, 3400.0, 0.0 | 1.000, 1.000, 1.000 | Ground-level entry or service exit. A real frame and threshold are still needed. |
| North_Shop_2_Wall_Door_400x300_03 | North_Shop_2 | SM_BO_Wall_Door_400x300 | 3800.0, 5400.0, 0.0 | 1.000, 1.000, 1.000 | Ground-level entry or service exit. A real frame and threshold are still needed. |
| North_Shop_2_Wall_Window_400x300_02 | North_Shop_2 | SM_BO_Wall_Window_400x300 | 3400.0, 3400.0, 300.0 | 1.000, 1.000, 1.000 | Provides daylight at the upper facade; alignment with the applied facade needs checking. |
| North_Shop_3_Floor_400x400_377 | North_Shop_3 | SM_BO_Floor_400x400 | 6200.0, 3600.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_3_Floor_400x400_378 | North_Shop_3 | SM_BO_Floor_400x400 | 6200.0, 3600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_3_Floor_400x400_379 | North_Shop_3 | SM_BO_Floor_400x400 | 6200.0, 4000.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_3_Floor_400x400_380 | North_Shop_3 | SM_BO_Floor_400x400 | 6200.0, 4000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_3_Floor_400x400_381 | North_Shop_3 | SM_BO_Floor_400x400 | 6200.0, 4400.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_3_Floor_400x400_382 | North_Shop_3 | SM_BO_Floor_400x400 | 6200.0, 4400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_3_Floor_400x400_383 | North_Shop_3 | SM_BO_Floor_400x400 | 6200.0, 4800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_3_Floor_400x400_384 | North_Shop_3 | SM_BO_Floor_400x400 | 6200.0, 4800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_3_Floor_400x400_385 | North_Shop_3 | SM_BO_Floor_400x400 | 6200.0, 5200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_3_Floor_400x400_386 | North_Shop_3 | SM_BO_Floor_400x400 | 6200.0, 5200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_3_Floor_400x400_387 | North_Shop_3 | SM_BO_Floor_400x400 | 6600.0, 3600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_3_Floor_400x400_388 | North_Shop_3 | SM_BO_Floor_400x400 | 6600.0, 4000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_3_Floor_400x400_389 | North_Shop_3 | SM_BO_Floor_400x400 | 6600.0, 4400.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_3_Floor_400x400_390 | North_Shop_3 | SM_BO_Floor_400x400 | 6600.0, 4400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_3_Floor_400x400_391 | North_Shop_3 | SM_BO_Floor_400x400 | 6600.0, 4800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_3_Floor_400x400_392 | North_Shop_3 | SM_BO_Floor_400x400 | 6600.0, 4800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_3_Floor_400x400_393 | North_Shop_3 | SM_BO_Floor_400x400 | 6600.0, 5200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_3_Floor_400x400_394 | North_Shop_3 | SM_BO_Floor_400x400 | 6600.0, 5200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_3_Floor_400x400_395 | North_Shop_3 | SM_BO_Floor_400x400 | 7000.0, 3600.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_3_Floor_400x400_396 | North_Shop_3 | SM_BO_Floor_400x400 | 7000.0, 3600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_3_Floor_400x400_397 | North_Shop_3 | SM_BO_Floor_400x400 | 7000.0, 4000.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_3_Floor_400x400_398 | North_Shop_3 | SM_BO_Floor_400x400 | 7000.0, 4000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_3_Floor_400x400_399 | North_Shop_3 | SM_BO_Floor_400x400 | 7000.0, 4400.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_3_Floor_400x400_400 | North_Shop_3 | SM_BO_Floor_400x400 | 7000.0, 4400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_3_Floor_400x400_401 | North_Shop_3 | SM_BO_Floor_400x400 | 7000.0, 4800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_3_Floor_400x400_402 | North_Shop_3 | SM_BO_Floor_400x400 | 7000.0, 4800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_3_Floor_400x400_403 | North_Shop_3 | SM_BO_Floor_400x400 | 7000.0, 5200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_3_Floor_400x400_404 | North_Shop_3 | SM_BO_Floor_400x400 | 7000.0, 5200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_3_Floor_400x400_405 | North_Shop_3 | SM_BO_Floor_400x400 | 7400.0, 3600.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_3_Floor_400x400_406 | North_Shop_3 | SM_BO_Floor_400x400 | 7400.0, 3600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_3_Floor_400x400_407 | North_Shop_3 | SM_BO_Floor_400x400 | 7400.0, 4000.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_3_Floor_400x400_408 | North_Shop_3 | SM_BO_Floor_400x400 | 7400.0, 4000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_3_Floor_400x400_409 | North_Shop_3 | SM_BO_Floor_400x400 | 7400.0, 4400.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_3_Floor_400x400_410 | North_Shop_3 | SM_BO_Floor_400x400 | 7400.0, 4400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_3_Floor_400x400_411 | North_Shop_3 | SM_BO_Floor_400x400 | 7400.0, 4800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_3_Floor_400x400_412 | North_Shop_3 | SM_BO_Floor_400x400 | 7400.0, 4800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_3_Floor_400x400_413 | North_Shop_3 | SM_BO_Floor_400x400 | 7400.0, 5200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| North_Shop_3_Floor_400x400_414 | North_Shop_3 | SM_BO_Floor_400x400 | 7400.0, 5200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| North_Shop_3_Stairs_120x300_03 | North_Shop_3 | SM_BO_Stairs_120x300 | 6600.0, 3976.0, 0.0 | 1.000, 1.000, 1.000 | Serves the occupied upper floor; the stair is indoors in this map. |
| North_Shop_3_Wall_400x300_100 | North_Shop_3 | SM_BO_Wall_400x300 | 7590.0, 4800.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_101 | North_Shop_3 | SM_BO_Wall_400x300 | 7590.0, 5195.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_68 | North_Shop_3 | SM_BO_Wall_400x300 | 6200.0, 5400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_69 | North_Shop_3 | SM_BO_Wall_400x300 | 6600.0, 3400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_70 | North_Shop_3 | SM_BO_Wall_400x300 | 6600.0, 5400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_71 | North_Shop_3 | SM_BO_Wall_400x300 | 7000.0, 3400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_72 | North_Shop_3 | SM_BO_Wall_400x300 | 7000.0, 5400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_73 | North_Shop_3 | SM_BO_Wall_400x300 | 7400.0, 3400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_74 | North_Shop_3 | SM_BO_Wall_400x300 | 7400.0, 5400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_75 | North_Shop_3 | SM_BO_Wall_400x300 | 6010.0, 3605.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_76 | North_Shop_3 | SM_BO_Wall_400x300 | 6010.0, 4000.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_77 | North_Shop_3 | SM_BO_Wall_400x300 | 6010.0, 4400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_78 | North_Shop_3 | SM_BO_Wall_400x300 | 6010.0, 4800.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_79 | North_Shop_3 | SM_BO_Wall_400x300 | 6010.0, 5195.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_80 | North_Shop_3 | SM_BO_Wall_400x300 | 7590.0, 3605.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_81 | North_Shop_3 | SM_BO_Wall_400x300 | 7590.0, 4000.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_82 | North_Shop_3 | SM_BO_Wall_400x300 | 7590.0, 4400.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_83 | North_Shop_3 | SM_BO_Wall_400x300 | 7590.0, 4800.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_84 | North_Shop_3 | SM_BO_Wall_400x300 | 7590.0, 5195.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_85 | North_Shop_3 | SM_BO_Wall_400x300 | 6200.0, 5400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_86 | North_Shop_3 | SM_BO_Wall_400x300 | 6600.0, 3400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_87 | North_Shop_3 | SM_BO_Wall_400x300 | 6600.0, 5400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_88 | North_Shop_3 | SM_BO_Wall_400x300 | 7000.0, 3400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_89 | North_Shop_3 | SM_BO_Wall_400x300 | 7000.0, 5400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_90 | North_Shop_3 | SM_BO_Wall_400x300 | 7400.0, 3400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_91 | North_Shop_3 | SM_BO_Wall_400x300 | 7400.0, 5400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_92 | North_Shop_3 | SM_BO_Wall_400x300 | 6010.0, 3605.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_93 | North_Shop_3 | SM_BO_Wall_400x300 | 6010.0, 4000.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_94 | North_Shop_3 | SM_BO_Wall_400x300 | 6010.0, 4400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_95 | North_Shop_3 | SM_BO_Wall_400x300 | 6010.0, 4800.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_96 | North_Shop_3 | SM_BO_Wall_400x300 | 6010.0, 5195.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_97 | North_Shop_3 | SM_BO_Wall_400x300 | 7590.0, 3605.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_98 | North_Shop_3 | SM_BO_Wall_400x300 | 7590.0, 4000.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_400x300_99 | North_Shop_3 | SM_BO_Wall_400x300 | 7590.0, 4400.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| North_Shop_3_Wall_Door_400x300_04 | North_Shop_3 | SM_BO_Wall_Door_400x300 | 6200.0, 3400.0, 0.0 | 1.000, 1.000, 1.000 | Ground-level entry or service exit. A real frame and threshold are still needed. |
| North_Shop_3_Wall_Window_400x300_03 | North_Shop_3 | SM_BO_Wall_Window_400x300 | 6200.0, 3400.0, 300.0 | 1.000, 1.000, 1.000 | Provides daylight at the upper facade; alignment with the applied facade needs checking. |
| Overhead-01 | ShopStreet |  | 4000.0, 3000.0, 9400.0 | 1.000, 1.000, 1.000 | Reference camera for repeatable visual checks; no street object. |
| Overhead-02 | ShopStreet |  | 2400.0, 1550.0, 5100.0 | 1.000, 1.000, 1.000 | Reference camera for repeatable visual checks; no street object. |
| Overhead-03 | ShopStreet |  | 5600.0, 4500.0, 5100.0 | 1.000, 1.000, 1.000 | Reference camera for repeatable visual checks; no street object. |
| Player-01 | ShopStreet |  | 1120.0, 3000.0, 170.0 | 1.000, 1.000, 1.000 | Reference camera for repeatable visual checks; no street object. |
| Player-02 | ShopStreet |  | 5750.0, 3060.0, 170.0 | 1.000, 1.000, 1.000 | Reference camera for repeatable visual checks; no street object. |
| Player-03 | ShopStreet |  | 1000.0, 3620.0, 170.0 | 1.000, 1.000, 1.000 | Reference camera for repeatable visual checks; no street object. |
| Rear_Exits_Wall_400x300_220 | Rear_Exits | SM_BO_Wall_400x300 | 3800.0, 5690.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Rear_Exits_Wall_400x300_221 | Rear_Exits | SM_BO_Wall_400x300 | 3800.0, 310.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Rear_Street_Wall_400x300_214 | Rear_Street | SM_BO_Wall_400x300 | 2700.0, 5800.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Rear_Street_Wall_400x300_215 | Rear_Street | SM_BO_Wall_400x300 | 5540.0, 5610.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Rear_Street_Wall_400x300_216 | Rear_Street | SM_BO_Wall_400x300 | 6900.0, 5800.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Rear_Street_Wall_400x300_217 | Rear_Street | SM_BO_Wall_400x300 | 2700.0, 200.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Rear_Street_Wall_400x300_218 | Rear_Street | SM_BO_Wall_400x300 | 5540.0, 390.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Rear_Street_Wall_400x300_219 | Rear_Street | SM_BO_Wall_400x300 | 6900.0, 200.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Shop Street atmosphere | ShopStreet |  | 0.0, 0.0, 0.0 | 1.000, 1.000, 1.000 | Lighting or image simulation actor with no physical street object. |
| Shop Street exposure | ShopStreet |  | 0.0, 0.0, 0.0 | 1.000, 1.000, 1.000 | Lighting or image simulation actor with no physical street object. |
| Shop Street skylight | ShopStreet |  | 0.0, 0.0, 500.0 | 1.000, 1.000, 1.000 | Lighting or image simulation actor with no physical street object. |
| Shop Street start | ShopStreet |  | 170.0, 3230.0, 110.0 | 1.000, 1.000, 1.000 | Editor/game spawn marker with no visible street object. |
| Shop Street sun | ShopStreet |  | 0.0, 0.0, 5000.0 | 2.500, 2.500, 2.500 | Lighting or image simulation actor with no physical street object. |
| Shop Street ／ Wooden crate trial | PropTrial | SM_WoodenCrate01 | 1290.0, 3171.0, 44.1 | 1.000, 1.000, 1.000 | OPEN. A delivery crate is plausible beside a loading entrance; its current street location lacks that context. |
| Shop sign ／ BAKERY | EnvironmentArt |  | 600.0, 2624.0, 255.0 | 1.000, 1.000, 1.000 | Identifies the existing shop to pedestrians. |
| Shop sign ／ BOOKS | EnvironmentArt |  | 3400.0, 2624.0, 255.0 | 1.000, 1.000, 1.000 | Identifies the existing shop to pedestrians. |
| Shop sign ／ COFFEE | EnvironmentArt |  | 3400.0, 3376.0, 255.0 | 1.000, 1.000, 1.000 | Identifies the existing shop to pedestrians. |
| Shop sign ／ MARKET | EnvironmentArt |  | 600.0, 3376.0, 255.0 | 1.000, 1.000, 1.000 | Identifies the existing shop to pedestrians. |
| Shop sign ／ PHARMACY | EnvironmentArt |  | 6200.0, 3376.0, 255.0 | 1.000, 1.000, 1.000 | Identifies the existing shop to pedestrians. |
| Shop sign ／ TEA ROOM | EnvironmentArt |  | 6200.0, 2624.0, 255.0 | 1.000, 1.000, 1.000 | Identifies the existing shop to pedestrians. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | -50.0, 3382.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 250.0, 3382.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 550.0, 3382.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 850.0, 3382.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 2750.0, 3382.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 3050.0, 3382.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 3350.0, 3382.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 3650.0, 3382.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 5550.0, 3382.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 5850.0, 3382.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 6150.0, 3382.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 6450.0, 3382.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 1850.0, 2617.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 2150.0, 2617.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 2450.0, 2617.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 2750.0, 2617.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 4650.0, 2617.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 4950.0, 2617.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 5250.0, 2617.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 5550.0, 2617.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 7450.0, 2617.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 7750.0, 2617.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 8050.0, 2617.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ framed glass | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredLarge01 | 8350.0, 2617.5, -355.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | -50.0, 3389.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 250.0, 3389.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 550.0, 3389.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 850.0, 3389.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 2750.0, 3389.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 3050.0, 3389.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 3350.0, 3389.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 3650.0, 3389.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 5550.0, 3389.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 5850.0, 3389.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 6150.0, 3389.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 6450.0, 3389.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 1850.0, 2611.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 2150.0, 2611.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 2450.0, 2611.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 2750.0, 2611.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 4650.0, 2611.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 4950.0, 2611.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 5250.0, 2611.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 5550.0, 2611.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 7450.0, 2611.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 7750.0, 2611.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 8050.0, 2611.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ plaster surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredLarge01 | 8350.0, 2611.0, -400.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 750.0, 3386.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 1050.0, 3386.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 1350.0, 3386.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 1650.0, 3386.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 1950.0, 3386.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 3550.0, 3386.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 3850.0, 3386.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 4150.0, 3386.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 4450.0, 3386.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 4750.0, 3386.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 6350.0, 3386.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 6650.0, 3386.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 6950.0, 3386.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 7250.0, 3386.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 7550.0, 3386.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 450.0, 2614.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 750.0, 2614.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 1050.0, 2614.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 1350.0, 2614.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 1650.0, 2614.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 3250.0, 2614.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 3550.0, 2614.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 3850.0, 2614.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 4150.0, 2614.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 4450.0, 2614.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 6050.0, 2614.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 6350.0, 2614.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 6650.0, 2614.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 6950.0, 2614.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Shopfront ／ sill band | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 7250.0, 2614.0, -67.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| South_Shop_1_Floor_400x400_415 | South_Shop_1 | SM_BO_Floor_400x400 | 600.0, 2400.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_1_Floor_400x400_416 | South_Shop_1 | SM_BO_Floor_400x400 | 600.0, 2400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_1_Floor_400x400_417 | South_Shop_1 | SM_BO_Floor_400x400 | 600.0, 2000.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_1_Floor_400x400_418 | South_Shop_1 | SM_BO_Floor_400x400 | 600.0, 2000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_1_Floor_400x400_419 | South_Shop_1 | SM_BO_Floor_400x400 | 600.0, 1600.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_1_Floor_400x400_420 | South_Shop_1 | SM_BO_Floor_400x400 | 600.0, 1600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_1_Floor_400x400_421 | South_Shop_1 | SM_BO_Floor_400x400 | 600.0, 1200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_1_Floor_400x400_422 | South_Shop_1 | SM_BO_Floor_400x400 | 600.0, 1200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_1_Floor_400x400_423 | South_Shop_1 | SM_BO_Floor_400x400 | 600.0, 800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_1_Floor_400x400_424 | South_Shop_1 | SM_BO_Floor_400x400 | 600.0, 800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_1_Floor_400x400_425 | South_Shop_1 | SM_BO_Floor_400x400 | 1000.0, 2400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_1_Floor_400x400_426 | South_Shop_1 | SM_BO_Floor_400x400 | 1000.0, 2000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_1_Floor_400x400_427 | South_Shop_1 | SM_BO_Floor_400x400 | 1000.0, 1600.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_1_Floor_400x400_428 | South_Shop_1 | SM_BO_Floor_400x400 | 1000.0, 1600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_1_Floor_400x400_429 | South_Shop_1 | SM_BO_Floor_400x400 | 1000.0, 1200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_1_Floor_400x400_430 | South_Shop_1 | SM_BO_Floor_400x400 | 1000.0, 1200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_1_Floor_400x400_431 | South_Shop_1 | SM_BO_Floor_400x400 | 1000.0, 800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_1_Floor_400x400_432 | South_Shop_1 | SM_BO_Floor_400x400 | 1000.0, 800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_1_Floor_400x400_433 | South_Shop_1 | SM_BO_Floor_400x400 | 1400.0, 2400.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_1_Floor_400x400_434 | South_Shop_1 | SM_BO_Floor_400x400 | 1400.0, 2400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_1_Floor_400x400_435 | South_Shop_1 | SM_BO_Floor_400x400 | 1400.0, 2000.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_1_Floor_400x400_436 | South_Shop_1 | SM_BO_Floor_400x400 | 1400.0, 2000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_1_Floor_400x400_437 | South_Shop_1 | SM_BO_Floor_400x400 | 1400.0, 1600.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_1_Floor_400x400_438 | South_Shop_1 | SM_BO_Floor_400x400 | 1400.0, 1600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_1_Floor_400x400_439 | South_Shop_1 | SM_BO_Floor_400x400 | 1400.0, 1200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_1_Floor_400x400_440 | South_Shop_1 | SM_BO_Floor_400x400 | 1400.0, 1200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_1_Floor_400x400_441 | South_Shop_1 | SM_BO_Floor_400x400 | 1400.0, 800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_1_Floor_400x400_442 | South_Shop_1 | SM_BO_Floor_400x400 | 1400.0, 800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_1_Floor_400x400_443 | South_Shop_1 | SM_BO_Floor_400x400 | 1800.0, 2400.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_1_Floor_400x400_444 | South_Shop_1 | SM_BO_Floor_400x400 | 1800.0, 2400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_1_Floor_400x400_445 | South_Shop_1 | SM_BO_Floor_400x400 | 1800.0, 2000.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_1_Floor_400x400_446 | South_Shop_1 | SM_BO_Floor_400x400 | 1800.0, 2000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_1_Floor_400x400_447 | South_Shop_1 | SM_BO_Floor_400x400 | 1800.0, 1600.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_1_Floor_400x400_448 | South_Shop_1 | SM_BO_Floor_400x400 | 1800.0, 1600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_1_Floor_400x400_449 | South_Shop_1 | SM_BO_Floor_400x400 | 1800.0, 1200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_1_Floor_400x400_450 | South_Shop_1 | SM_BO_Floor_400x400 | 1800.0, 1200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_1_Floor_400x400_451 | South_Shop_1 | SM_BO_Floor_400x400 | 1800.0, 800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_1_Floor_400x400_452 | South_Shop_1 | SM_BO_Floor_400x400 | 1800.0, 800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_1_Stairs_120x300_04 | South_Shop_1 | SM_BO_Stairs_120x300 | 1000.0, 2024.0, 0.0 | 1.000, 1.000, 1.000 | Serves the occupied upper floor; the stair is indoors in this map. |
| South_Shop_1_Wall_400x300_102 | South_Shop_1 | SM_BO_Wall_400x300 | 600.0, 600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_103 | South_Shop_1 | SM_BO_Wall_400x300 | 1000.0, 2600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_104 | South_Shop_1 | SM_BO_Wall_400x300 | 1000.0, 600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_105 | South_Shop_1 | SM_BO_Wall_400x300 | 1400.0, 2600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_106 | South_Shop_1 | SM_BO_Wall_400x300 | 1400.0, 600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_107 | South_Shop_1 | SM_BO_Wall_400x300 | 1800.0, 2600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_108 | South_Shop_1 | SM_BO_Wall_400x300 | 1800.0, 600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_109 | South_Shop_1 | SM_BO_Wall_400x300 | 410.0, 2395.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_110 | South_Shop_1 | SM_BO_Wall_400x300 | 410.0, 2000.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_111 | South_Shop_1 | SM_BO_Wall_400x300 | 410.0, 1600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_112 | South_Shop_1 | SM_BO_Wall_400x300 | 410.0, 1200.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_113 | South_Shop_1 | SM_BO_Wall_400x300 | 410.0, 805.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_114 | South_Shop_1 | SM_BO_Wall_400x300 | 1990.0, 2395.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_115 | South_Shop_1 | SM_BO_Wall_400x300 | 1990.0, 2000.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_116 | South_Shop_1 | SM_BO_Wall_400x300 | 1990.0, 1600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_117 | South_Shop_1 | SM_BO_Wall_400x300 | 1990.0, 1200.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_118 | South_Shop_1 | SM_BO_Wall_400x300 | 1990.0, 805.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_119 | South_Shop_1 | SM_BO_Wall_400x300 | 600.0, 600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_120 | South_Shop_1 | SM_BO_Wall_400x300 | 1000.0, 2600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_121 | South_Shop_1 | SM_BO_Wall_400x300 | 1000.0, 600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_122 | South_Shop_1 | SM_BO_Wall_400x300 | 1400.0, 2600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_123 | South_Shop_1 | SM_BO_Wall_400x300 | 1400.0, 600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_124 | South_Shop_1 | SM_BO_Wall_400x300 | 1800.0, 2600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_125 | South_Shop_1 | SM_BO_Wall_400x300 | 1800.0, 600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_126 | South_Shop_1 | SM_BO_Wall_400x300 | 410.0, 2395.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_127 | South_Shop_1 | SM_BO_Wall_400x300 | 410.0, 2000.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_128 | South_Shop_1 | SM_BO_Wall_400x300 | 410.0, 1600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_129 | South_Shop_1 | SM_BO_Wall_400x300 | 410.0, 1200.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_130 | South_Shop_1 | SM_BO_Wall_400x300 | 410.0, 805.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_131 | South_Shop_1 | SM_BO_Wall_400x300 | 1990.0, 2395.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_132 | South_Shop_1 | SM_BO_Wall_400x300 | 1990.0, 2000.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_133 | South_Shop_1 | SM_BO_Wall_400x300 | 1990.0, 1600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_134 | South_Shop_1 | SM_BO_Wall_400x300 | 1990.0, 1200.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_400x300_135 | South_Shop_1 | SM_BO_Wall_400x300 | 1990.0, 805.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_1_Wall_Door_400x300_05 | South_Shop_1 | SM_BO_Wall_Door_400x300 | 600.0, 2600.0, 0.0 | 1.000, 1.000, 1.000 | Ground-level entry or service exit. A real frame and threshold are still needed. |
| South_Shop_1_Wall_Window_400x300_04 | South_Shop_1 | SM_BO_Wall_Window_400x300 | 600.0, 2600.0, 300.0 | 1.000, 1.000, 1.000 | Provides daylight at the upper facade; alignment with the applied facade needs checking. |
| South_Shop_2_Floor_400x400_453 | South_Shop_2 | SM_BO_Floor_400x400 | 3400.0, 2400.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_2_Floor_400x400_454 | South_Shop_2 | SM_BO_Floor_400x400 | 3400.0, 2400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_2_Floor_400x400_455 | South_Shop_2 | SM_BO_Floor_400x400 | 3400.0, 2000.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_2_Floor_400x400_456 | South_Shop_2 | SM_BO_Floor_400x400 | 3400.0, 2000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_2_Floor_400x400_457 | South_Shop_2 | SM_BO_Floor_400x400 | 3400.0, 1600.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_2_Floor_400x400_458 | South_Shop_2 | SM_BO_Floor_400x400 | 3400.0, 1600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_2_Floor_400x400_459 | South_Shop_2 | SM_BO_Floor_400x400 | 3400.0, 1200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_2_Floor_400x400_460 | South_Shop_2 | SM_BO_Floor_400x400 | 3400.0, 1200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_2_Floor_400x400_461 | South_Shop_2 | SM_BO_Floor_400x400 | 3400.0, 800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_2_Floor_400x400_462 | South_Shop_2 | SM_BO_Floor_400x400 | 3400.0, 800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_2_Floor_400x400_463 | South_Shop_2 | SM_BO_Floor_400x400 | 3800.0, 2400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_2_Floor_400x400_464 | South_Shop_2 | SM_BO_Floor_400x400 | 3800.0, 2000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_2_Floor_400x400_465 | South_Shop_2 | SM_BO_Floor_400x400 | 3800.0, 1600.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_2_Floor_400x400_466 | South_Shop_2 | SM_BO_Floor_400x400 | 3800.0, 1600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_2_Floor_400x400_467 | South_Shop_2 | SM_BO_Floor_400x400 | 3800.0, 1200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_2_Floor_400x400_468 | South_Shop_2 | SM_BO_Floor_400x400 | 3800.0, 1200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_2_Floor_400x400_469 | South_Shop_2 | SM_BO_Floor_400x400 | 3800.0, 800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_2_Floor_400x400_470 | South_Shop_2 | SM_BO_Floor_400x400 | 3800.0, 800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_2_Floor_400x400_471 | South_Shop_2 | SM_BO_Floor_400x400 | 4200.0, 2400.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_2_Floor_400x400_472 | South_Shop_2 | SM_BO_Floor_400x400 | 4200.0, 2400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_2_Floor_400x400_473 | South_Shop_2 | SM_BO_Floor_400x400 | 4200.0, 2000.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_2_Floor_400x400_474 | South_Shop_2 | SM_BO_Floor_400x400 | 4200.0, 2000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_2_Floor_400x400_475 | South_Shop_2 | SM_BO_Floor_400x400 | 4200.0, 1600.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_2_Floor_400x400_476 | South_Shop_2 | SM_BO_Floor_400x400 | 4200.0, 1600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_2_Floor_400x400_477 | South_Shop_2 | SM_BO_Floor_400x400 | 4200.0, 1200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_2_Floor_400x400_478 | South_Shop_2 | SM_BO_Floor_400x400 | 4200.0, 1200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_2_Floor_400x400_479 | South_Shop_2 | SM_BO_Floor_400x400 | 4200.0, 800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_2_Floor_400x400_480 | South_Shop_2 | SM_BO_Floor_400x400 | 4200.0, 800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_2_Floor_400x400_481 | South_Shop_2 | SM_BO_Floor_400x400 | 4600.0, 2400.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_2_Floor_400x400_482 | South_Shop_2 | SM_BO_Floor_400x400 | 4600.0, 2400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_2_Floor_400x400_483 | South_Shop_2 | SM_BO_Floor_400x400 | 4600.0, 2000.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_2_Floor_400x400_484 | South_Shop_2 | SM_BO_Floor_400x400 | 4600.0, 2000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_2_Floor_400x400_485 | South_Shop_2 | SM_BO_Floor_400x400 | 4600.0, 1600.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_2_Floor_400x400_486 | South_Shop_2 | SM_BO_Floor_400x400 | 4600.0, 1600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_2_Floor_400x400_487 | South_Shop_2 | SM_BO_Floor_400x400 | 4600.0, 1200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_2_Floor_400x400_488 | South_Shop_2 | SM_BO_Floor_400x400 | 4600.0, 1200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_2_Floor_400x400_489 | South_Shop_2 | SM_BO_Floor_400x400 | 4600.0, 800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_2_Floor_400x400_490 | South_Shop_2 | SM_BO_Floor_400x400 | 4600.0, 800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_2_Stairs_120x300_05 | South_Shop_2 | SM_BO_Stairs_120x300 | 3800.0, 2024.0, 0.0 | 1.000, 1.000, 1.000 | Serves the occupied upper floor; the stair is indoors in this map. |
| South_Shop_2_Wall_400x300_136 | South_Shop_2 | SM_BO_Wall_400x300 | 3400.0, 600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_137 | South_Shop_2 | SM_BO_Wall_400x300 | 3800.0, 2600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_138 | South_Shop_2 | SM_BO_Wall_400x300 | 4200.0, 2600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_139 | South_Shop_2 | SM_BO_Wall_400x300 | 4200.0, 600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_140 | South_Shop_2 | SM_BO_Wall_400x300 | 4600.0, 2600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_141 | South_Shop_2 | SM_BO_Wall_400x300 | 4600.0, 600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_142 | South_Shop_2 | SM_BO_Wall_400x300 | 3210.0, 2395.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_143 | South_Shop_2 | SM_BO_Wall_400x300 | 3210.0, 2000.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_144 | South_Shop_2 | SM_BO_Wall_400x300 | 3210.0, 1600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_145 | South_Shop_2 | SM_BO_Wall_400x300 | 3210.0, 1200.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_146 | South_Shop_2 | SM_BO_Wall_400x300 | 3210.0, 805.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_147 | South_Shop_2 | SM_BO_Wall_400x300 | 4790.0, 2395.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_148 | South_Shop_2 | SM_BO_Wall_400x300 | 4790.0, 2000.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_149 | South_Shop_2 | SM_BO_Wall_400x300 | 4790.0, 1600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_150 | South_Shop_2 | SM_BO_Wall_400x300 | 4790.0, 1200.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_151 | South_Shop_2 | SM_BO_Wall_400x300 | 4790.0, 805.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_152 | South_Shop_2 | SM_BO_Wall_400x300 | 3400.0, 600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_153 | South_Shop_2 | SM_BO_Wall_400x300 | 3800.0, 2600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_154 | South_Shop_2 | SM_BO_Wall_400x300 | 3800.0, 600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_155 | South_Shop_2 | SM_BO_Wall_400x300 | 4200.0, 2600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_156 | South_Shop_2 | SM_BO_Wall_400x300 | 4200.0, 600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_157 | South_Shop_2 | SM_BO_Wall_400x300 | 4600.0, 2600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_158 | South_Shop_2 | SM_BO_Wall_400x300 | 4600.0, 600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_159 | South_Shop_2 | SM_BO_Wall_400x300 | 3210.0, 2395.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_160 | South_Shop_2 | SM_BO_Wall_400x300 | 3210.0, 2000.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_161 | South_Shop_2 | SM_BO_Wall_400x300 | 3210.0, 1600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_162 | South_Shop_2 | SM_BO_Wall_400x300 | 3210.0, 1200.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_163 | South_Shop_2 | SM_BO_Wall_400x300 | 3210.0, 805.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_164 | South_Shop_2 | SM_BO_Wall_400x300 | 4790.0, 2395.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_165 | South_Shop_2 | SM_BO_Wall_400x300 | 4790.0, 2000.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_166 | South_Shop_2 | SM_BO_Wall_400x300 | 4790.0, 1600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_167 | South_Shop_2 | SM_BO_Wall_400x300 | 4790.0, 1200.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_400x300_168 | South_Shop_2 | SM_BO_Wall_400x300 | 4790.0, 805.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_2_Wall_Door_400x300_06 | South_Shop_2 | SM_BO_Wall_Door_400x300 | 3400.0, 2600.0, 0.0 | 1.000, 1.000, 1.000 | Ground-level entry or service exit. A real frame and threshold are still needed. |
| South_Shop_2_Wall_Door_400x300_07 | South_Shop_2 | SM_BO_Wall_Door_400x300 | 3800.0, 600.0, 0.0 | 1.000, 1.000, 1.000 | Ground-level entry or service exit. A real frame and threshold are still needed. |
| South_Shop_2_Wall_Window_400x300_05 | South_Shop_2 | SM_BO_Wall_Window_400x300 | 3400.0, 2600.0, 300.0 | 1.000, 1.000, 1.000 | Provides daylight at the upper facade; alignment with the applied facade needs checking. |
| South_Shop_3_Floor_400x400_491 | South_Shop_3 | SM_BO_Floor_400x400 | 6200.0, 2400.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_3_Floor_400x400_492 | South_Shop_3 | SM_BO_Floor_400x400 | 6200.0, 2400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_3_Floor_400x400_493 | South_Shop_3 | SM_BO_Floor_400x400 | 6200.0, 2000.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_3_Floor_400x400_494 | South_Shop_3 | SM_BO_Floor_400x400 | 6200.0, 2000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_3_Floor_400x400_495 | South_Shop_3 | SM_BO_Floor_400x400 | 6200.0, 1600.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_3_Floor_400x400_496 | South_Shop_3 | SM_BO_Floor_400x400 | 6200.0, 1600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_3_Floor_400x400_497 | South_Shop_3 | SM_BO_Floor_400x400 | 6200.0, 1200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_3_Floor_400x400_498 | South_Shop_3 | SM_BO_Floor_400x400 | 6200.0, 1200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_3_Floor_400x400_499 | South_Shop_3 | SM_BO_Floor_400x400 | 6200.0, 800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_3_Floor_400x400_500 | South_Shop_3 | SM_BO_Floor_400x400 | 6200.0, 800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_3_Floor_400x400_501 | South_Shop_3 | SM_BO_Floor_400x400 | 6600.0, 2400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_3_Floor_400x400_502 | South_Shop_3 | SM_BO_Floor_400x400 | 6600.0, 2000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_3_Floor_400x400_503 | South_Shop_3 | SM_BO_Floor_400x400 | 6600.0, 1600.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_3_Floor_400x400_504 | South_Shop_3 | SM_BO_Floor_400x400 | 6600.0, 1600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_3_Floor_400x400_505 | South_Shop_3 | SM_BO_Floor_400x400 | 6600.0, 1200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_3_Floor_400x400_506 | South_Shop_3 | SM_BO_Floor_400x400 | 6600.0, 1200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_3_Floor_400x400_507 | South_Shop_3 | SM_BO_Floor_400x400 | 6600.0, 800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_3_Floor_400x400_508 | South_Shop_3 | SM_BO_Floor_400x400 | 6600.0, 800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_3_Floor_400x400_509 | South_Shop_3 | SM_BO_Floor_400x400 | 7000.0, 2400.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_3_Floor_400x400_510 | South_Shop_3 | SM_BO_Floor_400x400 | 7000.0, 2400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_3_Floor_400x400_511 | South_Shop_3 | SM_BO_Floor_400x400 | 7000.0, 2000.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_3_Floor_400x400_512 | South_Shop_3 | SM_BO_Floor_400x400 | 7000.0, 2000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_3_Floor_400x400_513 | South_Shop_3 | SM_BO_Floor_400x400 | 7000.0, 1600.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_3_Floor_400x400_514 | South_Shop_3 | SM_BO_Floor_400x400 | 7000.0, 1600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_3_Floor_400x400_515 | South_Shop_3 | SM_BO_Floor_400x400 | 7000.0, 1200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_3_Floor_400x400_516 | South_Shop_3 | SM_BO_Floor_400x400 | 7000.0, 1200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_3_Floor_400x400_517 | South_Shop_3 | SM_BO_Floor_400x400 | 7000.0, 800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_3_Floor_400x400_518 | South_Shop_3 | SM_BO_Floor_400x400 | 7000.0, 800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_3_Floor_400x400_519 | South_Shop_3 | SM_BO_Floor_400x400 | 7400.0, 2400.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_3_Floor_400x400_520 | South_Shop_3 | SM_BO_Floor_400x400 | 7400.0, 2400.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_3_Floor_400x400_521 | South_Shop_3 | SM_BO_Floor_400x400 | 7400.0, 2000.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_3_Floor_400x400_522 | South_Shop_3 | SM_BO_Floor_400x400 | 7400.0, 2000.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_3_Floor_400x400_523 | South_Shop_3 | SM_BO_Floor_400x400 | 7400.0, 1600.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_3_Floor_400x400_524 | South_Shop_3 | SM_BO_Floor_400x400 | 7400.0, 1600.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_3_Floor_400x400_525 | South_Shop_3 | SM_BO_Floor_400x400 | 7400.0, 1200.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_3_Floor_400x400_526 | South_Shop_3 | SM_BO_Floor_400x400 | 7400.0, 1200.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_3_Floor_400x400_527 | South_Shop_3 | SM_BO_Floor_400x400 | 7400.0, 800.0, 280.0 | 1.000, 1.000, 1.000 | Intermediate slab for the upper floor. |
| South_Shop_3_Floor_400x400_528 | South_Shop_3 | SM_BO_Floor_400x400 | 7400.0, 800.0, 600.0 | 1.000, 1.000, 1.000 | Weather deck bearing on the shop walls. |
| South_Shop_3_Stairs_120x300_06 | South_Shop_3 | SM_BO_Stairs_120x300 | 6600.0, 2024.0, 0.0 | 1.000, 1.000, 1.000 | Serves the occupied upper floor; the stair is indoors in this map. |
| South_Shop_3_Wall_400x300_169 | South_Shop_3 | SM_BO_Wall_400x300 | 6200.0, 600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_170 | South_Shop_3 | SM_BO_Wall_400x300 | 6600.0, 2600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_171 | South_Shop_3 | SM_BO_Wall_400x300 | 6600.0, 600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_172 | South_Shop_3 | SM_BO_Wall_400x300 | 7000.0, 2600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_173 | South_Shop_3 | SM_BO_Wall_400x300 | 7000.0, 600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_174 | South_Shop_3 | SM_BO_Wall_400x300 | 7400.0, 2600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_175 | South_Shop_3 | SM_BO_Wall_400x300 | 7400.0, 600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_176 | South_Shop_3 | SM_BO_Wall_400x300 | 6010.0, 2395.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_177 | South_Shop_3 | SM_BO_Wall_400x300 | 6010.0, 2000.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_178 | South_Shop_3 | SM_BO_Wall_400x300 | 6010.0, 1600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_179 | South_Shop_3 | SM_BO_Wall_400x300 | 6010.0, 1200.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_180 | South_Shop_3 | SM_BO_Wall_400x300 | 6010.0, 805.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_181 | South_Shop_3 | SM_BO_Wall_400x300 | 7590.0, 2395.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_182 | South_Shop_3 | SM_BO_Wall_400x300 | 7590.0, 2000.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_183 | South_Shop_3 | SM_BO_Wall_400x300 | 7590.0, 1600.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_184 | South_Shop_3 | SM_BO_Wall_400x300 | 7590.0, 1200.0, 0.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_185 | South_Shop_3 | SM_BO_Wall_400x300 | 7590.0, 805.0, 0.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_186 | South_Shop_3 | SM_BO_Wall_400x300 | 6200.0, 600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_187 | South_Shop_3 | SM_BO_Wall_400x300 | 6600.0, 2600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_188 | South_Shop_3 | SM_BO_Wall_400x300 | 6600.0, 600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_189 | South_Shop_3 | SM_BO_Wall_400x300 | 7000.0, 2600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_190 | South_Shop_3 | SM_BO_Wall_400x300 | 7000.0, 600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_191 | South_Shop_3 | SM_BO_Wall_400x300 | 7400.0, 2600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_192 | South_Shop_3 | SM_BO_Wall_400x300 | 7400.0, 600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_193 | South_Shop_3 | SM_BO_Wall_400x300 | 6010.0, 2395.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_194 | South_Shop_3 | SM_BO_Wall_400x300 | 6010.0, 2000.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_195 | South_Shop_3 | SM_BO_Wall_400x300 | 6010.0, 1600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_196 | South_Shop_3 | SM_BO_Wall_400x300 | 6010.0, 1200.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_197 | South_Shop_3 | SM_BO_Wall_400x300 | 6010.0, 805.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_198 | South_Shop_3 | SM_BO_Wall_400x300 | 7590.0, 2395.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_199 | South_Shop_3 | SM_BO_Wall_400x300 | 7590.0, 2000.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_200 | South_Shop_3 | SM_BO_Wall_400x300 | 7590.0, 1600.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_201 | South_Shop_3 | SM_BO_Wall_400x300 | 7590.0, 1200.0, 300.0 | 1.000, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_400x300_202 | South_Shop_3 | SM_BO_Wall_400x300 | 7590.0, 805.0, 300.0 | 0.975, 1.000, 1.000 | Encloses and supports the shop; sits on the slab or wall below. |
| South_Shop_3_Wall_Door_400x300_08 | South_Shop_3 | SM_BO_Wall_Door_400x300 | 6200.0, 2600.0, 0.0 | 1.000, 1.000, 1.000 | Ground-level entry or service exit. A real frame and threshold are still needed. |
| South_Shop_3_Wall_Window_400x300_06 | South_Shop_3 | SM_BO_Wall_Window_400x300 | 6200.0, 2600.0, 300.0 | 1.000, 1.000, 1.000 | Provides daylight at the upper facade; alignment with the applied facade needs checking. |
| Spawn_Screen_Wall_200x300_12 | Spawn_Screen | SM_BO_Wall_200x300 | 380.0, 3200.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Spawn_Screen_Wall_400x300_222 | Spawn_Screen | SM_BO_Wall_400x300 | 200.0, 2900.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Spawn_Screen_Wall_400x300_223 | Spawn_Screen | SM_BO_Wall_400x300 | 200.0, 3450.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street fixture ／ concrete barrier | EnvironmentArt | SM_ConcreteRoadBarrier02 | 810.7, 2749.3, 0.3 | 1.000, 1.000, 1.000 | Could protect a work zone; the current placement has no defined work zone or closure. OPEN. |
| Street fixture ／ concrete barrier | EnvironmentArt | SM_ConcreteRoadBarrier02 | 1510.7, 3259.3, 0.3 | 1.000, 1.000, 1.000 | Could protect a work zone; the current placement has no defined work zone or closure. OPEN. |
| Street fixture ／ concrete barrier | EnvironmentArt | SM_ConcreteRoadBarrier02 | 2910.7, 3239.3, 0.3 | 1.000, 1.000, 1.000 | Could protect a work zone; the current placement has no defined work zone or closure. OPEN. |
| Street fixture ／ concrete barrier | EnvironmentArt | SM_ConcreteRoadBarrier02 | 4310.7, 3219.3, 0.3 | 1.000, 1.000, 1.000 | Could protect a work zone; the current placement has no defined work zone or closure. OPEN. |
| Street fixture ／ concrete barrier | EnvironmentArt | SM_ConcreteRoadBarrier02 | 5710.7, 3189.3, 0.3 | 1.000, 1.000, 1.000 | Could protect a work zone; the current placement has no defined work zone or closure. OPEN. |
| Street fixture ／ concrete barrier | EnvironmentArt | SM_ConcreteRoadBarrier02 | 7110.7, 3179.3, 0.3 | 1.000, 1.000, 1.000 | Could protect a work zone; the current placement has no defined work zone or closure. OPEN. |
| Street fixture ／ seat | EnvironmentArt | SM_ModularStreetSeating_SeatBench | 2110.0, 3554.0, 2.5 | 1.000, 1.000, 1.000 | Pedestrian seating by the side of a shop. Support contact and collision still require review. |
| Street fixture ／ seat | EnvironmentArt | SM_ModularStreetSeating_SeatBench | 4910.0, 3554.0, 2.5 | 1.000, 1.000, 1.000 | Pedestrian seating by the side of a shop. Support contact and collision still require review. |
| Street fixture ／ seat | EnvironmentArt | SM_ModularStreetSeating_SeatBench | 7710.0, 3554.0, 2.5 | 1.000, 1.000, 1.000 | Pedestrian seating by the side of a shop. Support contact and collision still require review. |
| Street fixture ／ seat | EnvironmentArt | SM_ModularStreetSeating_SeatBench | 2110.0, 2234.0, 2.5 | 1.000, 1.000, 1.000 | Pedestrian seating by the side of a shop. Support contact and collision still require review. |
| Street fixture ／ seat | EnvironmentArt | SM_ModularStreetSeating_SeatBench | 4910.0, 2234.0, 2.5 | 1.000, 1.000, 1.000 | Pedestrian seating by the side of a shop. Support contact and collision still require review. |
| Street fixture ／ seat | EnvironmentArt | SM_ModularStreetSeating_SeatBench | 7710.0, 2234.0, 2.5 | 1.000, 1.000, 1.000 | Pedestrian seating by the side of a shop. Support contact and collision still require review. |
| Street fixture ／ seat support | EnvironmentArt | SM_ModularStreetSeating_LegsSingle | 2110.0, 3815.4, 0.0 | 1.000, 1.000, 1.000 | Pedestrian seating by the side of a shop. Support contact and collision still require review. |
| Street fixture ／ seat support | EnvironmentArt | SM_ModularStreetSeating_LegsSingle | 2110.0, 3963.4, 0.0 | 1.000, 1.000, 1.000 | Pedestrian seating by the side of a shop. Support contact and collision still require review. |
| Street fixture ／ seat support | EnvironmentArt | SM_ModularStreetSeating_LegsSingle | 4910.0, 3815.4, 0.0 | 1.000, 1.000, 1.000 | Pedestrian seating by the side of a shop. Support contact and collision still require review. |
| Street fixture ／ seat support | EnvironmentArt | SM_ModularStreetSeating_LegsSingle | 4910.0, 3963.4, 0.0 | 1.000, 1.000, 1.000 | Pedestrian seating by the side of a shop. Support contact and collision still require review. |
| Street fixture ／ seat support | EnvironmentArt | SM_ModularStreetSeating_LegsSingle | 7710.0, 3815.4, 0.0 | 1.000, 1.000, 1.000 | Pedestrian seating by the side of a shop. Support contact and collision still require review. |
| Street fixture ／ seat support | EnvironmentArt | SM_ModularStreetSeating_LegsSingle | 7710.0, 3963.4, 0.0 | 1.000, 1.000, 1.000 | Pedestrian seating by the side of a shop. Support contact and collision still require review. |
| Street fixture ／ seat support | EnvironmentArt | SM_ModularStreetSeating_LegsSingle | 2110.0, 2643.4, 0.0 | 1.000, 1.000, 1.000 | Pedestrian seating by the side of a shop. Support contact and collision still require review. |
| Street fixture ／ seat support | EnvironmentArt | SM_ModularStreetSeating_LegsSingle | 2110.0, 2495.4, 0.0 | 1.000, 1.000, 1.000 | Pedestrian seating by the side of a shop. Support contact and collision still require review. |
| Street fixture ／ seat support | EnvironmentArt | SM_ModularStreetSeating_LegsSingle | 4910.0, 2643.4, 0.0 | 1.000, 1.000, 1.000 | Pedestrian seating by the side of a shop. Support contact and collision still require review. |
| Street fixture ／ seat support | EnvironmentArt | SM_ModularStreetSeating_LegsSingle | 4910.0, 2495.4, 0.0 | 1.000, 1.000, 1.000 | Pedestrian seating by the side of a shop. Support contact and collision still require review. |
| Street fixture ／ seat support | EnvironmentArt | SM_ModularStreetSeating_LegsSingle | 7710.0, 2643.4, 0.0 | 1.000, 1.000, 1.000 | Pedestrian seating by the side of a shop. Support contact and collision still require review. |
| Street fixture ／ seat support | EnvironmentArt | SM_ModularStreetSeating_LegsSingle | 7710.0, 2495.4, 0.0 | 1.000, 1.000, 1.000 | Pedestrian seating by the side of a shop. Support contact and collision still require review. |
| Street fixture ／ wall lamp | EnvironmentArt | SM_StreetLamp02 | 743.0, 3326.7, 203.5 | 1.000, 1.000, 1.000 | Provides light by the storefront entrance. |
| Street fixture ／ wall lamp | EnvironmentArt | SM_StreetLamp02 | 3543.0, 3326.7, 203.5 | 1.000, 1.000, 1.000 | Provides light by the storefront entrance. |
| Street fixture ／ wall lamp | EnvironmentArt | SM_StreetLamp02 | 6343.0, 3326.7, 203.5 | 1.000, 1.000, 1.000 | Provides light by the storefront entrance. |
| Street fixture ／ wall lamp | EnvironmentArt | SM_StreetLamp02 | 743.0, 2673.3, 203.5 | 1.000, 1.000, 1.000 | Provides light by the storefront entrance. |
| Street fixture ／ wall lamp | EnvironmentArt | SM_StreetLamp02 | 3543.0, 2673.3, 203.5 | 1.000, 1.000, 1.000 | Provides light by the storefront entrance. |
| Street fixture ／ wall lamp | EnvironmentArt | SM_StreetLamp02 | 6343.0, 2673.3, 203.5 | 1.000, 1.000, 1.000 | Provides light by the storefront entrance. |
| Street_Cover_Wall_200x300_01 | Street_Cover | SM_BO_Wall_200x300 | 780.0, 3290.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Cover_Wall_200x300_02 | Street_Cover | SM_BO_Wall_200x300 | 1480.0, 2710.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Cover_Wall_200x300_03 | Street_Cover | SM_BO_Wall_200x300 | 2180.0, 3290.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Cover_Wall_200x300_04 | Street_Cover | SM_BO_Wall_200x300 | 2880.0, 2710.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Cover_Wall_200x300_05 | Street_Cover | SM_BO_Wall_200x300 | 3580.0, 3290.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Cover_Wall_200x300_06 | Street_Cover | SM_BO_Wall_200x300 | 4280.0, 2710.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Cover_Wall_200x300_07 | Street_Cover | SM_BO_Wall_200x300 | 4980.0, 3290.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Cover_Wall_200x300_08 | Street_Cover | SM_BO_Wall_200x300 | 5680.0, 2710.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Cover_Wall_200x300_09 | Street_Cover | SM_BO_Wall_200x300 | 6380.0, 3290.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Cover_Wall_200x300_10 | Street_Cover | SM_BO_Wall_200x300 | 7080.0, 2710.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Cover_Wall_200x300_11 | Street_Cover | SM_BO_Wall_200x300 | 7780.0, 3290.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Cover_Wall_400x300_203 | Street_Cover | SM_BO_Wall_400x300 | 780.0, 2810.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Cover_Wall_400x300_204 | Street_Cover | SM_BO_Wall_400x300 | 1480.0, 3190.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Cover_Wall_400x300_205 | Street_Cover | SM_BO_Wall_400x300 | 2180.0, 2810.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Cover_Wall_400x300_206 | Street_Cover | SM_BO_Wall_400x300 | 2880.0, 3190.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Cover_Wall_400x300_207 | Street_Cover | SM_BO_Wall_400x300 | 3580.0, 2810.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Cover_Wall_400x300_208 | Street_Cover | SM_BO_Wall_400x300 | 4280.0, 3190.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Cover_Wall_400x300_209 | Street_Cover | SM_BO_Wall_400x300 | 4980.0, 2810.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Cover_Wall_400x300_210 | Street_Cover | SM_BO_Wall_400x300 | 5680.0, 3190.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Cover_Wall_400x300_211 | Street_Cover | SM_BO_Wall_400x300 | 6380.0, 2810.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Cover_Wall_400x300_212 | Street_Cover | SM_BO_Wall_400x300 | 7080.0, 3190.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Cover_Wall_400x300_213 | Street_Cover | SM_BO_Wall_400x300 | 7780.0, 2810.0, 0.0 | 1.000, 1.000, 1.000 | OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement. |
| Street_Floor_400x400_01 | Street | SM_BO_Floor_400x400 | 200.0, 200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_02 | Street | SM_BO_Floor_400x400 | 200.0, 600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_03 | Street | SM_BO_Floor_400x400 | 200.0, 1000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_04 | Street | SM_BO_Floor_400x400 | 200.0, 1400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_05 | Street | SM_BO_Floor_400x400 | 200.0, 1800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_06 | Street | SM_BO_Floor_400x400 | 200.0, 2200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_07 | Street | SM_BO_Floor_400x400 | 200.0, 2600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_08 | Street | SM_BO_Floor_400x400 | 200.0, 3000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_09 | Street | SM_BO_Floor_400x400 | 200.0, 3400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_10 | Street | SM_BO_Floor_400x400 | 200.0, 3800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_100 | Street | SM_BO_Floor_400x400 | 2600.0, 3800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_101 | Street | SM_BO_Floor_400x400 | 2600.0, 4200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_102 | Street | SM_BO_Floor_400x400 | 2600.0, 4600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_103 | Street | SM_BO_Floor_400x400 | 2600.0, 5000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_104 | Street | SM_BO_Floor_400x400 | 2600.0, 5400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_105 | Street | SM_BO_Floor_400x400 | 2600.0, 5800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_106 | Street | SM_BO_Floor_400x400 | 3000.0, 200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_107 | Street | SM_BO_Floor_400x400 | 3000.0, 600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_108 | Street | SM_BO_Floor_400x400 | 3000.0, 1000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_109 | Street | SM_BO_Floor_400x400 | 3000.0, 1400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_11 | Street | SM_BO_Floor_400x400 | 200.0, 4200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_110 | Street | SM_BO_Floor_400x400 | 3000.0, 1800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_111 | Street | SM_BO_Floor_400x400 | 3000.0, 2200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_112 | Street | SM_BO_Floor_400x400 | 3000.0, 2600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_113 | Street | SM_BO_Floor_400x400 | 3000.0, 3000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_114 | Street | SM_BO_Floor_400x400 | 3000.0, 3400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_115 | Street | SM_BO_Floor_400x400 | 3000.0, 3800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_116 | Street | SM_BO_Floor_400x400 | 3000.0, 4200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_117 | Street | SM_BO_Floor_400x400 | 3000.0, 4600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_118 | Street | SM_BO_Floor_400x400 | 3000.0, 5000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_119 | Street | SM_BO_Floor_400x400 | 3000.0, 5400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_12 | Street | SM_BO_Floor_400x400 | 200.0, 4600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_120 | Street | SM_BO_Floor_400x400 | 3000.0, 5800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_121 | Street | SM_BO_Floor_400x400 | 3400.0, 200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_122 | Street | SM_BO_Floor_400x400 | 3400.0, 600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_123 | Street | SM_BO_Floor_400x400 | 3400.0, 1000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_124 | Street | SM_BO_Floor_400x400 | 3400.0, 1400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_125 | Street | SM_BO_Floor_400x400 | 3400.0, 1800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_126 | Street | SM_BO_Floor_400x400 | 3400.0, 2200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_127 | Street | SM_BO_Floor_400x400 | 3400.0, 2600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_128 | Street | SM_BO_Floor_400x400 | 3400.0, 3000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_129 | Street | SM_BO_Floor_400x400 | 3400.0, 3400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_13 | Street | SM_BO_Floor_400x400 | 200.0, 5000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_130 | Street | SM_BO_Floor_400x400 | 3400.0, 3800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_131 | Street | SM_BO_Floor_400x400 | 3400.0, 4200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_132 | Street | SM_BO_Floor_400x400 | 3400.0, 4600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_133 | Street | SM_BO_Floor_400x400 | 3400.0, 5000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_134 | Street | SM_BO_Floor_400x400 | 3400.0, 5400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_135 | Street | SM_BO_Floor_400x400 | 3400.0, 5800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_136 | Street | SM_BO_Floor_400x400 | 3800.0, 200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_137 | Street | SM_BO_Floor_400x400 | 3800.0, 600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_138 | Street | SM_BO_Floor_400x400 | 3800.0, 1000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_139 | Street | SM_BO_Floor_400x400 | 3800.0, 1400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_14 | Street | SM_BO_Floor_400x400 | 200.0, 5400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_140 | Street | SM_BO_Floor_400x400 | 3800.0, 1800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_141 | Street | SM_BO_Floor_400x400 | 3800.0, 2200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_142 | Street | SM_BO_Floor_400x400 | 3800.0, 2600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_143 | Street | SM_BO_Floor_400x400 | 3800.0, 3000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_144 | Street | SM_BO_Floor_400x400 | 3800.0, 3400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_145 | Street | SM_BO_Floor_400x400 | 3800.0, 3800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_146 | Street | SM_BO_Floor_400x400 | 3800.0, 4200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_147 | Street | SM_BO_Floor_400x400 | 3800.0, 4600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_148 | Street | SM_BO_Floor_400x400 | 3800.0, 5000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_149 | Street | SM_BO_Floor_400x400 | 3800.0, 5400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_15 | Street | SM_BO_Floor_400x400 | 200.0, 5800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_150 | Street | SM_BO_Floor_400x400 | 3800.0, 5800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_151 | Street | SM_BO_Floor_400x400 | 4200.0, 200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_152 | Street | SM_BO_Floor_400x400 | 4200.0, 600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_153 | Street | SM_BO_Floor_400x400 | 4200.0, 1000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_154 | Street | SM_BO_Floor_400x400 | 4200.0, 1400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_155 | Street | SM_BO_Floor_400x400 | 4200.0, 1800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_156 | Street | SM_BO_Floor_400x400 | 4200.0, 2200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_157 | Street | SM_BO_Floor_400x400 | 4200.0, 2600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_158 | Street | SM_BO_Floor_400x400 | 4200.0, 3000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_159 | Street | SM_BO_Floor_400x400 | 4200.0, 3400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_16 | Street | SM_BO_Floor_400x400 | 600.0, 200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_160 | Street | SM_BO_Floor_400x400 | 4200.0, 3800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_161 | Street | SM_BO_Floor_400x400 | 4200.0, 4200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_162 | Street | SM_BO_Floor_400x400 | 4200.0, 4600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_163 | Street | SM_BO_Floor_400x400 | 4200.0, 5000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_164 | Street | SM_BO_Floor_400x400 | 4200.0, 5400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_165 | Street | SM_BO_Floor_400x400 | 4200.0, 5800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_166 | Street | SM_BO_Floor_400x400 | 4600.0, 200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_167 | Street | SM_BO_Floor_400x400 | 4600.0, 600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_168 | Street | SM_BO_Floor_400x400 | 4600.0, 1000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_169 | Street | SM_BO_Floor_400x400 | 4600.0, 1400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_17 | Street | SM_BO_Floor_400x400 | 600.0, 600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_170 | Street | SM_BO_Floor_400x400 | 4600.0, 1800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_171 | Street | SM_BO_Floor_400x400 | 4600.0, 2200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_172 | Street | SM_BO_Floor_400x400 | 4600.0, 2600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_173 | Street | SM_BO_Floor_400x400 | 4600.0, 3000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_174 | Street | SM_BO_Floor_400x400 | 4600.0, 3400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_175 | Street | SM_BO_Floor_400x400 | 4600.0, 3800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_176 | Street | SM_BO_Floor_400x400 | 4600.0, 4200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_177 | Street | SM_BO_Floor_400x400 | 4600.0, 4600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_178 | Street | SM_BO_Floor_400x400 | 4600.0, 5000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_179 | Street | SM_BO_Floor_400x400 | 4600.0, 5400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_18 | Street | SM_BO_Floor_400x400 | 600.0, 1000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_180 | Street | SM_BO_Floor_400x400 | 4600.0, 5800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_181 | Street | SM_BO_Floor_400x400 | 5000.0, 200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_182 | Street | SM_BO_Floor_400x400 | 5000.0, 600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_183 | Street | SM_BO_Floor_400x400 | 5000.0, 1000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_184 | Street | SM_BO_Floor_400x400 | 5000.0, 1400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_185 | Street | SM_BO_Floor_400x400 | 5000.0, 1800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_186 | Street | SM_BO_Floor_400x400 | 5000.0, 2200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_187 | Street | SM_BO_Floor_400x400 | 5000.0, 2600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_188 | Street | SM_BO_Floor_400x400 | 5000.0, 3000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_189 | Street | SM_BO_Floor_400x400 | 5000.0, 3400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_19 | Street | SM_BO_Floor_400x400 | 600.0, 1400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_190 | Street | SM_BO_Floor_400x400 | 5000.0, 3800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_191 | Street | SM_BO_Floor_400x400 | 5000.0, 4200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_192 | Street | SM_BO_Floor_400x400 | 5000.0, 4600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_193 | Street | SM_BO_Floor_400x400 | 5000.0, 5000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_194 | Street | SM_BO_Floor_400x400 | 5000.0, 5400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_195 | Street | SM_BO_Floor_400x400 | 5000.0, 5800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_196 | Street | SM_BO_Floor_400x400 | 5400.0, 200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_197 | Street | SM_BO_Floor_400x400 | 5400.0, 600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_198 | Street | SM_BO_Floor_400x400 | 5400.0, 1000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_199 | Street | SM_BO_Floor_400x400 | 5400.0, 1400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_20 | Street | SM_BO_Floor_400x400 | 600.0, 1800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_200 | Street | SM_BO_Floor_400x400 | 5400.0, 1800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_201 | Street | SM_BO_Floor_400x400 | 5400.0, 2200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_202 | Street | SM_BO_Floor_400x400 | 5400.0, 2600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_203 | Street | SM_BO_Floor_400x400 | 5400.0, 3000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_204 | Street | SM_BO_Floor_400x400 | 5400.0, 3400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_205 | Street | SM_BO_Floor_400x400 | 5400.0, 3800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_206 | Street | SM_BO_Floor_400x400 | 5400.0, 4200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_207 | Street | SM_BO_Floor_400x400 | 5400.0, 4600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_208 | Street | SM_BO_Floor_400x400 | 5400.0, 5000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_209 | Street | SM_BO_Floor_400x400 | 5400.0, 5400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_21 | Street | SM_BO_Floor_400x400 | 600.0, 2200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_210 | Street | SM_BO_Floor_400x400 | 5400.0, 5800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_211 | Street | SM_BO_Floor_400x400 | 5800.0, 200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_212 | Street | SM_BO_Floor_400x400 | 5800.0, 600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_213 | Street | SM_BO_Floor_400x400 | 5800.0, 1000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_214 | Street | SM_BO_Floor_400x400 | 5800.0, 1400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_215 | Street | SM_BO_Floor_400x400 | 5800.0, 1800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_216 | Street | SM_BO_Floor_400x400 | 5800.0, 2200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_217 | Street | SM_BO_Floor_400x400 | 5800.0, 2600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_218 | Street | SM_BO_Floor_400x400 | 5800.0, 3000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_219 | Street | SM_BO_Floor_400x400 | 5800.0, 3400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_22 | Street | SM_BO_Floor_400x400 | 600.0, 2600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_220 | Street | SM_BO_Floor_400x400 | 5800.0, 3800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_221 | Street | SM_BO_Floor_400x400 | 5800.0, 4200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_222 | Street | SM_BO_Floor_400x400 | 5800.0, 4600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_223 | Street | SM_BO_Floor_400x400 | 5800.0, 5000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_224 | Street | SM_BO_Floor_400x400 | 5800.0, 5400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_225 | Street | SM_BO_Floor_400x400 | 5800.0, 5800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_226 | Street | SM_BO_Floor_400x400 | 6200.0, 200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_227 | Street | SM_BO_Floor_400x400 | 6200.0, 600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_228 | Street | SM_BO_Floor_400x400 | 6200.0, 1000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_229 | Street | SM_BO_Floor_400x400 | 6200.0, 1400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_23 | Street | SM_BO_Floor_400x400 | 600.0, 3000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_230 | Street | SM_BO_Floor_400x400 | 6200.0, 1800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_231 | Street | SM_BO_Floor_400x400 | 6200.0, 2200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_232 | Street | SM_BO_Floor_400x400 | 6200.0, 2600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_233 | Street | SM_BO_Floor_400x400 | 6200.0, 3000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_234 | Street | SM_BO_Floor_400x400 | 6200.0, 3400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_235 | Street | SM_BO_Floor_400x400 | 6200.0, 3800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_236 | Street | SM_BO_Floor_400x400 | 6200.0, 4200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_237 | Street | SM_BO_Floor_400x400 | 6200.0, 4600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_238 | Street | SM_BO_Floor_400x400 | 6200.0, 5000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_239 | Street | SM_BO_Floor_400x400 | 6200.0, 5400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_24 | Street | SM_BO_Floor_400x400 | 600.0, 3400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_240 | Street | SM_BO_Floor_400x400 | 6200.0, 5800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_241 | Street | SM_BO_Floor_400x400 | 6600.0, 200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_242 | Street | SM_BO_Floor_400x400 | 6600.0, 600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_243 | Street | SM_BO_Floor_400x400 | 6600.0, 1000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_244 | Street | SM_BO_Floor_400x400 | 6600.0, 1400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_245 | Street | SM_BO_Floor_400x400 | 6600.0, 1800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_246 | Street | SM_BO_Floor_400x400 | 6600.0, 2200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_247 | Street | SM_BO_Floor_400x400 | 6600.0, 2600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_248 | Street | SM_BO_Floor_400x400 | 6600.0, 3000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_249 | Street | SM_BO_Floor_400x400 | 6600.0, 3400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_25 | Street | SM_BO_Floor_400x400 | 600.0, 3800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_250 | Street | SM_BO_Floor_400x400 | 6600.0, 3800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_251 | Street | SM_BO_Floor_400x400 | 6600.0, 4200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_252 | Street | SM_BO_Floor_400x400 | 6600.0, 4600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_253 | Street | SM_BO_Floor_400x400 | 6600.0, 5000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_254 | Street | SM_BO_Floor_400x400 | 6600.0, 5400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_255 | Street | SM_BO_Floor_400x400 | 6600.0, 5800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_256 | Street | SM_BO_Floor_400x400 | 7000.0, 200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_257 | Street | SM_BO_Floor_400x400 | 7000.0, 600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_258 | Street | SM_BO_Floor_400x400 | 7000.0, 1000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_259 | Street | SM_BO_Floor_400x400 | 7000.0, 1400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_26 | Street | SM_BO_Floor_400x400 | 600.0, 4200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_260 | Street | SM_BO_Floor_400x400 | 7000.0, 1800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_261 | Street | SM_BO_Floor_400x400 | 7000.0, 2200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_262 | Street | SM_BO_Floor_400x400 | 7000.0, 2600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_263 | Street | SM_BO_Floor_400x400 | 7000.0, 3000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_264 | Street | SM_BO_Floor_400x400 | 7000.0, 3400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_265 | Street | SM_BO_Floor_400x400 | 7000.0, 3800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_266 | Street | SM_BO_Floor_400x400 | 7000.0, 4200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_267 | Street | SM_BO_Floor_400x400 | 7000.0, 4600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_268 | Street | SM_BO_Floor_400x400 | 7000.0, 5000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_269 | Street | SM_BO_Floor_400x400 | 7000.0, 5400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_27 | Street | SM_BO_Floor_400x400 | 600.0, 4600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_270 | Street | SM_BO_Floor_400x400 | 7000.0, 5800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_271 | Street | SM_BO_Floor_400x400 | 7400.0, 200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_272 | Street | SM_BO_Floor_400x400 | 7400.0, 600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_273 | Street | SM_BO_Floor_400x400 | 7400.0, 1000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_274 | Street | SM_BO_Floor_400x400 | 7400.0, 1400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_275 | Street | SM_BO_Floor_400x400 | 7400.0, 1800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_276 | Street | SM_BO_Floor_400x400 | 7400.0, 2200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_277 | Street | SM_BO_Floor_400x400 | 7400.0, 2600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_278 | Street | SM_BO_Floor_400x400 | 7400.0, 3000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_279 | Street | SM_BO_Floor_400x400 | 7400.0, 3400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_28 | Street | SM_BO_Floor_400x400 | 600.0, 5000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_280 | Street | SM_BO_Floor_400x400 | 7400.0, 3800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_281 | Street | SM_BO_Floor_400x400 | 7400.0, 4200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_282 | Street | SM_BO_Floor_400x400 | 7400.0, 4600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_283 | Street | SM_BO_Floor_400x400 | 7400.0, 5000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_284 | Street | SM_BO_Floor_400x400 | 7400.0, 5400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_285 | Street | SM_BO_Floor_400x400 | 7400.0, 5800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_286 | Street | SM_BO_Floor_400x400 | 7800.0, 200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_287 | Street | SM_BO_Floor_400x400 | 7800.0, 600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_288 | Street | SM_BO_Floor_400x400 | 7800.0, 1000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_289 | Street | SM_BO_Floor_400x400 | 7800.0, 1400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_29 | Street | SM_BO_Floor_400x400 | 600.0, 5400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_290 | Street | SM_BO_Floor_400x400 | 7800.0, 1800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_291 | Street | SM_BO_Floor_400x400 | 7800.0, 2200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_292 | Street | SM_BO_Floor_400x400 | 7800.0, 2600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_293 | Street | SM_BO_Floor_400x400 | 7800.0, 3000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_294 | Street | SM_BO_Floor_400x400 | 7800.0, 3400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_295 | Street | SM_BO_Floor_400x400 | 7800.0, 3800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_296 | Street | SM_BO_Floor_400x400 | 7800.0, 4200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_297 | Street | SM_BO_Floor_400x400 | 7800.0, 4600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_298 | Street | SM_BO_Floor_400x400 | 7800.0, 5000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_299 | Street | SM_BO_Floor_400x400 | 7800.0, 5400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_30 | Street | SM_BO_Floor_400x400 | 600.0, 5800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_300 | Street | SM_BO_Floor_400x400 | 7800.0, 5800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_31 | Street | SM_BO_Floor_400x400 | 1000.0, 200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_32 | Street | SM_BO_Floor_400x400 | 1000.0, 600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_33 | Street | SM_BO_Floor_400x400 | 1000.0, 1000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_34 | Street | SM_BO_Floor_400x400 | 1000.0, 1400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_35 | Street | SM_BO_Floor_400x400 | 1000.0, 1800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_36 | Street | SM_BO_Floor_400x400 | 1000.0, 2200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_37 | Street | SM_BO_Floor_400x400 | 1000.0, 2600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_38 | Street | SM_BO_Floor_400x400 | 1000.0, 3000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_39 | Street | SM_BO_Floor_400x400 | 1000.0, 3400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_40 | Street | SM_BO_Floor_400x400 | 1000.0, 3800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_41 | Street | SM_BO_Floor_400x400 | 1000.0, 4200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_42 | Street | SM_BO_Floor_400x400 | 1000.0, 4600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_43 | Street | SM_BO_Floor_400x400 | 1000.0, 5000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_44 | Street | SM_BO_Floor_400x400 | 1000.0, 5400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_45 | Street | SM_BO_Floor_400x400 | 1000.0, 5800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_46 | Street | SM_BO_Floor_400x400 | 1400.0, 200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_47 | Street | SM_BO_Floor_400x400 | 1400.0, 600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_48 | Street | SM_BO_Floor_400x400 | 1400.0, 1000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_49 | Street | SM_BO_Floor_400x400 | 1400.0, 1400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_50 | Street | SM_BO_Floor_400x400 | 1400.0, 1800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_51 | Street | SM_BO_Floor_400x400 | 1400.0, 2200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_52 | Street | SM_BO_Floor_400x400 | 1400.0, 2600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_53 | Street | SM_BO_Floor_400x400 | 1400.0, 3000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_54 | Street | SM_BO_Floor_400x400 | 1400.0, 3400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_55 | Street | SM_BO_Floor_400x400 | 1400.0, 3800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_56 | Street | SM_BO_Floor_400x400 | 1400.0, 4200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_57 | Street | SM_BO_Floor_400x400 | 1400.0, 4600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_58 | Street | SM_BO_Floor_400x400 | 1400.0, 5000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_59 | Street | SM_BO_Floor_400x400 | 1400.0, 5400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_60 | Street | SM_BO_Floor_400x400 | 1400.0, 5800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_61 | Street | SM_BO_Floor_400x400 | 1800.0, 200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_62 | Street | SM_BO_Floor_400x400 | 1800.0, 600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_63 | Street | SM_BO_Floor_400x400 | 1800.0, 1000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_64 | Street | SM_BO_Floor_400x400 | 1800.0, 1400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_65 | Street | SM_BO_Floor_400x400 | 1800.0, 1800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_66 | Street | SM_BO_Floor_400x400 | 1800.0, 2200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_67 | Street | SM_BO_Floor_400x400 | 1800.0, 2600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_68 | Street | SM_BO_Floor_400x400 | 1800.0, 3000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_69 | Street | SM_BO_Floor_400x400 | 1800.0, 3400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_70 | Street | SM_BO_Floor_400x400 | 1800.0, 3800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_71 | Street | SM_BO_Floor_400x400 | 1800.0, 4200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_72 | Street | SM_BO_Floor_400x400 | 1800.0, 4600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_73 | Street | SM_BO_Floor_400x400 | 1800.0, 5000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_74 | Street | SM_BO_Floor_400x400 | 1800.0, 5400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_75 | Street | SM_BO_Floor_400x400 | 1800.0, 5800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_76 | Street | SM_BO_Floor_400x400 | 2200.0, 200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_77 | Street | SM_BO_Floor_400x400 | 2200.0, 600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_78 | Street | SM_BO_Floor_400x400 | 2200.0, 1000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_79 | Street | SM_BO_Floor_400x400 | 2200.0, 1400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_80 | Street | SM_BO_Floor_400x400 | 2200.0, 1800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_81 | Street | SM_BO_Floor_400x400 | 2200.0, 2200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_82 | Street | SM_BO_Floor_400x400 | 2200.0, 2600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_83 | Street | SM_BO_Floor_400x400 | 2200.0, 3000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_84 | Street | SM_BO_Floor_400x400 | 2200.0, 3400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_85 | Street | SM_BO_Floor_400x400 | 2200.0, 3800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_86 | Street | SM_BO_Floor_400x400 | 2200.0, 4200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_87 | Street | SM_BO_Floor_400x400 | 2200.0, 4600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_88 | Street | SM_BO_Floor_400x400 | 2200.0, 5000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_89 | Street | SM_BO_Floor_400x400 | 2200.0, 5400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_90 | Street | SM_BO_Floor_400x400 | 2200.0, 5800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_91 | Street | SM_BO_Floor_400x400 | 2600.0, 200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_92 | Street | SM_BO_Floor_400x400 | 2600.0, 600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_93 | Street | SM_BO_Floor_400x400 | 2600.0, 1000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_94 | Street | SM_BO_Floor_400x400 | 2600.0, 1400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_95 | Street | SM_BO_Floor_400x400 | 2600.0, 1800.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_96 | Street | SM_BO_Floor_400x400 | 2600.0, 2200.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_97 | Street | SM_BO_Floor_400x400 | 2600.0, 2600.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_98 | Street | SM_BO_Floor_400x400 | 2600.0, 3000.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Street_Floor_400x400_99 | Street | SM_BO_Floor_400x400 | 2600.0, 3400.0, -20.0 | 1.000, 1.000, 1.000 | Carries foot or vehicle traffic and supports the building bases; curb separation is missing. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 750.0, 3386.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 1050.0, 3386.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 1350.0, 3386.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 1650.0, 3386.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 1950.0, 3386.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 3550.0, 3386.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 3850.0, 3386.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 4150.0, 3386.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 4450.0, 3386.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 4750.0, 3386.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 6350.0, 3386.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 6650.0, 3386.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 6950.0, 3386.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 7250.0, 3386.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 7550.0, 3386.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 450.0, 2614.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 750.0, 2614.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 1050.0, 2614.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 1350.0, 2614.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 1650.0, 2614.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 3250.0, 2614.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 3550.0, 2614.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 3850.0, 2614.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 4150.0, 2614.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 4450.0, 2614.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 6050.0, 2614.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 6350.0, 2614.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 6650.0, 2614.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 6950.0, 2614.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ cornice | EnvironmentArt | SM_UrbanApartmentsFacade_CorniceStandardStandard01 | 7250.0, 2614.0, 242.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | -1150.0, 3381.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | -850.0, 3381.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | -550.0, 3381.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | -250.0, 3381.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 50.0, 3381.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 1650.0, 3381.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 1950.0, 3381.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 2250.0, 3381.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 2550.0, 3381.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 2850.0, 3381.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 4450.0, 3381.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 4750.0, 3381.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 5050.0, 3381.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 5350.0, 3381.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 5650.0, 3381.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 2350.0, 2618.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 2650.0, 2618.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 2950.0, 2618.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 3250.0, 2618.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 3550.0, 2618.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 5150.0, 2618.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 5450.0, 2618.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 5750.0, 2618.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 6050.0, 2618.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 6350.0, 2618.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 7950.0, 2618.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 8250.0, 2618.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 8550.0, 2618.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 8850.0, 2618.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ framed window | EnvironmentArt | SM_UrbanApartmentsFacade_WindowCenteredDouble02 | 9150.0, 2618.5, -482.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | -1150.0, 3389.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | -850.0, 3389.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | -550.0, 3389.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | -250.0, 3389.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 50.0, 3389.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 1650.0, 3389.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 1950.0, 3389.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 2250.0, 3389.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 2550.0, 3389.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 2850.0, 3389.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 4450.0, 3389.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 4750.0, 3389.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 5050.0, 3389.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 5350.0, 3389.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 5650.0, 3389.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 2350.0, 2611.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 2650.0, 2611.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 2950.0, 2611.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 3250.0, 2611.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 3550.0, 2611.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 5150.0, 2611.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 5450.0, 2611.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 5750.0, 2611.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 6050.0, 2611.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 6350.0, 2611.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 7950.0, 2611.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 8250.0, 2611.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 8550.0, 2611.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 8850.0, 2611.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |
| Upper facade ／ window surround | EnvironmentArt | SM_UrbanApartmentsFacade_WallWindowCenteredDouble02 | 9150.0, 2611.0, -500.0 | 1.000, 1.000, 1.000 | Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review. |

### Structural verification and six-shot review

- Unreal measured 48 corrected wall ends within 0.15 cm of their target bearing faces. The 120 roof slabs are 20 cm thick and start at the 600 cm wall tops. All eight door openings cleared a 42 cm-radius standing capsule at both sampled elevations.
- In Play in Editor, all 13 routes passed: six front doors and stairways, both alleys, both rear exits, both spawn exits and the full street. The six existing concrete barriers still blocked Pawn and Projectile queries.
- Opened all six 1920 × 1080 views in AI/screenshots/shopstreet/iter_04_structure. Shot_01 still exposes freestanding panels and no curb height. Shot_02 shows the square unfinished door reveal and floor seam. Shot_03 shows the unprotected slab edge and repeated facade panels. Shot_04 still reads as a trial crate and slab. Shot_05 shows a hard facade junction and repeating marks. Shot_06 shows bare slab edges and visible cover panels across the site.
- Open: 33 tall wall covers (22 on the main street, six at the rear street, two at the rear exits and three at spawn), six low concrete barriers without a clearly defined closure, and one trial crate. The Poly Haven road barrier already in the manifest is 156.54 × 44.21 × 111.2 cm and cannot replace 300 cm cover at the same height. No cover was removed or relocated. The 160 cm Cover_High module exists in the kit, but the tall covers in this playable map are 300 cm wall modules.
- Open: continuous curb and sidewalk geometry, door frame/threshold details, window opening and sill alignment, parapets, and a full visual light-leak and duplicate check. This map has six indoor stairs leading to second-floor landings. The starter sample's outdoor stair and roof landing are on a different map. No roof access or new area was added.

## Echo Protocol M1 facility review

- Echowell Systems occupies a 48 × 32 m footprint over five levels at 400 cm intervals. The floor layout records store each generated mesh actor’s dimensions, location and purpose. The hook registry explains the gameplay role of each tagged location.
- Built three entry approaches, two interior stairs, exterior fire escape geometry, an elevator pit and ladder geometry, a raised server floor, a roof pickup zone and the server vent outlet. Door, grille, circuit, alarm and extinguisher tags reserve future behavior.
- The crawl ducts use a deliberate gameplay clearance of 90 × 90 cm. The server deck is 60 cm above Level 3. Its four transition steps rise 15 cm each to clear the short approach; the full stair flights rise approximately 18 cm per tread.
- Applied Poly Haven CC0 grey plaster, concrete, asphalt and red brick to the graybox. Inspected the five Unreal floor captures. Repeated wall texture and simple proxy silhouettes remain visible. Bodycam presentation and final art remain outside this review.
- The Flash Run collision test drove a player pawn from the storm drain through the server hall and main stair to the helipad at 500 cm/s. Box collision pass: 38.28 s. This test measures movement without gunfire, sensors, objective interaction or AI.
- Open for M1: full room/entry/extraction route matrix, climb/crawl links, emergency stair and exterior escape playthroughs, structural and visual inspection of the remaining hooks, and Apple Silicon rendering validation. See the navigation logs for the Recast build and PIE queries.

Saved-map retest: Unreal Map Check reported zero errors and warnings after the delayed Recast rebuild. The final Flash Run measured 38.30 s. Recast returned complete routes for 10 of 21 entry-to-destination combinations. Lobby and loading both reached the roof, elevator pit, fire escape discharge, secure room and control room. Neither reached the storm drain or server drive through navigation. All seven drain-start navigation queries failed. The pawn physically reached the server hall and roof from the drain, so the measured movement route and the AI navigation result differ. Recast also emitted an ensure during the Python query test. See Saved/Logs/EchoSavedNavigationQA.log.

### Echo Protocol cleanup verification

- Fixed the lobby atrium fall hazard, removed the overlapping ground-level fire escape landing, split the upper landings around the flights, and opened the 250 × 250 cm elevator shaft through the raised server floor. Added ladder support and moved the raised-floor guard to deck height. The actor-by-actor changes are in AI/echo_cleanup_fixes.json.
- Concrete now uses the module face UVs instead of a horizontal projection. Poly Haven steel and woven fabric cover the corresponding assemblies and player body. The unlit sky shell directly samples Poly Haven Urban Courtyard 02. The facility game mode currently spawns a player body without an equipped weapon, so this review has no weapon slots or firing effects.
- Unreal Map Check returned zero errors and warnings. The player pawn ran storm drain → server hall → helipad in 38.35 s.
- Review gaps: 10 of 21 AI navigation queries returned complete routes. The drain and server-drive endpoints remain unresolved. The exterior fire escape and shaft still need end-to-end traversal verification. The screenshots show repeated plaster, bright pools in the lobby and server hall, and simple proxy silhouettes on the stair guards and rack bodies. These are textured blockout assemblies and still require a visual finish pass.

### Approved-source art pass

- The strict baseline reported 1,076 flagged mesh components in PIE, including 1,073 SM_BO assets.
- Authored four Blender stair modules at the original dimensions. Eleven instances replace the visible treads and guard strips; the original actors are hidden and retain their collision. Added a modeled entry surround with a flush threshold and steel trims.
- Added Poly Haven reception desk, fluorescent fixtures, generator, security camera and two condensers. Applied ambientCG Leaking 001 to basement tunnel wall surfaces. Material graphs on directly imported props use their imported source maps. The approved source texture packages are under PolyHaven and AmbientCG.
- Remaining main gate: visible architecture and unmatched props still contain 344 SM_BO meshes; sky support and the player mesh are outside the approved folder set. The existing service and server proxies are a visible issue. Nanite is enabled on the authored meshes; displacement has not yet been wired or measured. Windows Map Check warns about Nanite with the project’s current non-VSM shadows.
- Sketchfab server rack candidate by Spellkaze is listed as CC Attribution. The official download API returned 401 without an authenticated account. This asset was not imported. City Sample and Megascans deliveries are still pending.

### Echo Protocol business-industrial district and lighting

- Front entry: visitor gate booth and raised barrier mark the authorized vehicle entrance. The fenced gate opening leaves the lobby route usable. Bollards shelter the doorway and prevent vehicle impact. The public curb and approach feed the lobby.
- Loading entry: the eastern service road aligns with the dock apron. A neighboring three-dimensional logistics warehouse establishes a freight district and gives the roof a defined sightline.
- Storm entry: open maintenance grate, channel invert and retaining walls trace storm runoff to the basement. Cable trays, pipe hangers and wall skirting explain how the tunnel is used.
- Fire escape: north-side curb and alley connect the existing stair discharge to the street. A fence gap reserves the extraction path.
- Roof: real office, warehouse and utility-building meshes surround the facility. The HDRI cubemap only lights the scene. The pad has a modeled H and fixture housings. An atmospheric sun and height fog replace the photographic skyline.
- The separate JSON logs list labels, object paths and purposes. Lumen GI and reflections, virtual shadow maps, shadow-casting fixtures, manual exposure and restrained bloom are enabled in the Windows project. The camera uses the existing bodycam instance. Darkness-dependent grain source was updated and awaits a shader rebuild.
- Audit after save: 504 visible mesh components in Play in Editor, 345 flagged, including 343 SM_BO meshes and two player components sharing the unapproved mannequin mesh. The audited material slots produced zero material-source flags. Shader complexity and complete route coverage were not verified.
- Open art: finish all interiors and the building facade, replace racks and other flagged proxies, add sourced vehicles and foliage, complete the structural stairwell enclosure, implement the remaining material and shader work and soften the remaining light hotspots.

Final exposure review: added seven shadowed rectangular lights for the lobby desk and entry, office workstations, ground stair, and three server-aisle positions. Adjusted the atmosphere sun, fixed exposure and white balance. See AI/echo_exposure_review_fixes.json. The timed Flash Run on the district layout passed in 38.34 s at 500 cm/s.

### Echo cleanup and modern commercial finishes

- Full project backup is D:/Projects/Faultline-backup-before-echo-cleanup-20261114. Robocopy completed without failures, and the project file, facility map and engine config matched the original SHA-256 hashes.
- Unreal inventoried eight maps and 1,122 asset packages with per-item KEEP or REMOVE decisions. The inventory records the loaded actors, including 1,387 in Echo. Before deletion, 222 packages moved into /Game/_ToDelete. The project opened with Map Check showing zero errors and warnings and the Flash Run completed in 38.32 s.
- The final reference pass deleted 216 unused packages and retained six. Seven legacy level candidates remain. Two use World Partition external actors and the other five hit Unreal's native map-rename confirmation in unattended mode. The old street and its referenced assets remain restorable and separate from Echo's startup paths.
- Imported 70 texture assets and HDRIs from the Poly Haven and ambientCG public catalogs. The detailed finish log maps each Unreal asset to its source and each changed actor to its assigned finish. Applied neutral commercial plaster, grey lobby tile, office carpet, hard server-area finishes and roof asphalt. The sky-light cubemap uses Hanger Exterior Cloudy.
- The Fab shopping list is in AI/fab_shopping_list.md. Servers still have proxy rack geometry. The operational lobby, doors, access-control hardware and safety fixtures need further detailing.

### Echo playability repair

- The prior standalone launch reused BugItGo. Unreal's BugItWorker calls Ghost before and after teleport. The playable launcher now starts at the lobby PlayerStart with no debug movement command.
- Native EchoTraversalMode and EchoTraversalCharacter compiled and were loaded by standalone and PIE. World Settings and project game mode use the native mode. The capsule sweeps reported zero misses on 238 sampled surfaces and the character jumped 45 cm and crouched to 116 cm. Added a -2000 cm Kill Z and restart behavior.
- Eleven ramp hulls replace individual hidden tread colliders. The visible stair assemblies use separate guard collision. Added ladder input and jump release, elevator and east roof anchors, and a lower roof service platform.
- Rebuilt the shared 916 cm deck seam to 920 cm across affected slabs, removed a coincident light fixture, corrected front frame collision, seated roof equipment and connected the front, loading and fire-escape approaches. The geometry report still identifies six unsupported-base checks and a non-unit roof ladder scale.
- Playability proof and per-actor changes are in the echo_playability_audit, echo_traversal_routes, echo_geometry_audit, echo_stair_collision_fixes, and echo_approach_geometry_fixes JSON files. Full commercial exterior, trucks, and completion of the geometry checklist remain open. Graphics work is paused.

### Structural joint repair

- Rebuilt 105 wall or initially wall-classified pieces with measured floor embeds and upper overlaps. Extended exterior corner returns and interior tee joints. Utility walls meet the tunnel floor and lid, and connect into the foundation.
- Added eight flush interior stair-to-landing closure strips. Restored five fire-escape walking slabs to their 20 cm profile after detecting that the first pass classified their facade labels as walls.
- Fresh PIE on the corrected map tested 17,077 points at 25 cm spacing across 258 classified structural pieces. Zero trace misses. Tests cover wall bases, wall tops, corner intersections, adjoining slabs, exterior landing-to-floor joints, and eight interior upper stair edges. This trace result does not prove every visible joint. Exterior upper ramp seams and the complete walk along every wall remain separate coverage gaps.
- Dark capture uses temporary exterior daylight, no interior lights, and suppresses emissive fluorescent lenses. Intentional openings into the roof stair shafts and exterior doors remain visible and should not be classified as seam failures.
