# Echo Protocol mansion build log

## Phase 1 · Cleanup

- The pre-cleanup backup verified 3,289 files. Unreal loaded nine maps and documented 5,675 placed or partitioned actors and 1,761 packages.
- Moved 82 meshes and materials in Unreal and verified the six remaining prior quarantine packages. Removed 88 after five passing runs. Five more fresh Unreal runs verified the package removals and the existing player.
- Recorded the legacy World Partition sets, native-class references and current map dependency in the cleanup log. Operations remains the verified Windows fallback while the mansion shell is built.

## Phase 2 · Research and schematic

- The Phase 2 backup verified 3,240 files. Copied the attached appendix byte-for-byte. SHA-256 d5442a4e22a717e809729ef1cf3dd1a28bf9158d326f23833cb28ca38bbffeb7.
- Saved seven original architectural reference files from five project sources. Drew four floor sheets and the grounds at 1 m grid scale. Revised the master-suite daylight and staff pantry access, split the server rack row around the door, and moved the staff lockers off their door swing.
- Scheduled 2,805.5 m². The 48.2 m stealth centreline yields a 36.1 s design estimate. The live timing test needs the Unreal mansion.
- Added shared map hook identifiers for G10 defense preparation, competing attack entries, VIP fallback and extraction. Gameplay implementation follows the map and G1 through G9.

[Cleanup inventory](cleanup_log.md) · [Plan study](references/mansion-floor-plans/notes.md) · [Mansion plans](../docs/BUILDING_REFERENCE.md)

## Fresh mansion map and facility retirement

The phase backup verified 3,266 files. Created /Game/Maps/L_EchoProtocol_Mansion as an empty world and set the real walking player and Kill Z to −1,000 cm. The drain marker remains a planned hook. The player starts at [5640.0, 1475.0, -43.17] cm after native-scale collision probes.

Imported Coast Rocks 02 and Coast Land Rocks 04 at 2K with matching Poly Haven file hashes. Used Coast Rocks 02 at scale 1.0. Placed two native trees and four native shrubs. The installed apartment wall panels measure 0 cm in depth. The structural kit is still missing.

Set both the game and editor start maps to the new level. Moved both former facility maps to quarantine through Unreal. Unreal's deletion command left the two files in place. A fresh editor verified that neither quarantine package had references. Removed the two exact verified files after matching their SHA-256 hashes and checking the five quarantine test results. Earlier archived copies remain available. Separate five-run logs cover the initial level, its default startup, pre-deletion and post-deletion. They verified 7 sourced meshes, walking, crouching, a 45 cm jump, landing and respawn.

The eye-height view shows the rock bank and open horizon. The full estate, culvert and house shell still need compatible structure. [Comparison](references/mansion-drainage/compare_01.png) · [Retirement receipt](mansion_retired_facility.json) · [Post-deletion checks](test_runs/mansion_fresh_deleted.md)

## East bank lighting and hillside

Saved the original map, asset list, game start settings, test scripts and credits in a verified backup before editing. Measured three existing window models against the plans. Five planned widths have matches. The wall interfaces, heights and weather seals require checks with an installed structural kit. [Window measurements](mansion_window_fit.md) · [Five Windows checks](test_runs/mansion_fresh_windows.md)

Lighting uses the original 2K Overcast Soil cubemap on the SkyLight at intensity 0.95, a directional light at 2.2 lux and 12° source angle, and distant haze starting at 1100 cm. Atmosphere renders the sky. [Sky source](https://polyhaven.com/a/overcast_soil_puresky) · [Five Windows checks](test_runs/mansion_fresh_sky.md)

- **East bank lower hillside** at [9400, 1750, -265] cm, yaw 0°, native [5461.18, 4296.42, 263.38] cm. Blocking collision follows the scan. [Original source](https://polyhaven.com/a/coast_line_01)
- **East hillside north shoulder** at [9580, 5450, -300] cm, yaw 180°, native [5461.18, 4296.42, 263.38] cm. Blocking collision follows the scan. [Original source](https://polyhaven.com/a/coast_line_01)
- **East hillside south shoulder** at [9220, -2050, -290] cm, yaw 180°, native [5461.18, 4296.42, 263.38] cm. Blocking collision follows the scan. [Original source](https://polyhaven.com/a/coast_line_01)
- **East bank distant ridge** at [10600, 1750, -735] cm, yaw 86°, native [9198.0, 1096.67, 1032.55] cm. Blocking collision follows the scan. [Original source](https://polyhaven.com/a/coastal_cliff_01)

Round 02 screenshots caught gaps under the ends of East bank distant ridge. Moved the ridge down 420 cm into the hillside, turned it 4° to break the flat silhouette, and added north and south scan shoulders so it meets lower ground at both ends. The 4° rotation follows natural bedrock. Both shoulders retain original scale and provide blocking collision. [First terrain fit](references/mansion-drainage/compare_02.png) · [Corrected terrain](references/mansion-drainage/compare_03.png)

Tested 110 collision samples beyond the player start in five sessions, including both ridge ends. The center placement survey used 100 points. Survey misses (cm): None. The checks also measured walking, crouching, jumping, landing and return after falling. The first walk check recorded zero movement. The script now starts each movement action from game time and grants the full action interval. The five-run sequence restarted from run 1. [First run](test_runs/mansion_fresh_hills_attempt_01.md) · [Ridge checks](test_runs/mansion_fresh_hills_fix.md) · [Full placement measurements](mansion_fresh_level.json)

## East hillside planting

Three established pines break up the ridge line. Six young pines trace the low slope where soil would collect around the bank. The import kept the supplier's variant offsets and some dead branch geometry below the trunks. The placement now uses the original trunk coordinates and Unreal terrain impacts, with 0.5 cm of overlap. The new plants are clear of the measured player start and walk. All trees are native-size Poly Haven assets.

- **East slope pine mature 1** at [9650, -500, -221.05] cm. Rooted on East hillside south shoulder. 701.16 cm tall at scale 1.0.
- **East slope pine mature 2** at [10830, 2850, 204.96] cm. Rooted on East bank distant ridge. 911.61 cm tall at scale 1.0.
- **East slope pine mature 3** at [9120, 3900, -287.0] cm. Rooted on East hillside north shoulder. 1149.31 cm tall at scale 1.0.
- **East slope pine young 1** at [7540, 1190, -186.67] cm. Rooted on East bank lower hillside. 96.13 cm tall at scale 1.0.
- **East slope pine young 2** at [7830, 2100, -182.99] cm. Rooted on East bank lower hillside. 104.56 cm tall at scale 1.0.
- **East slope pine young 3** at [8120, 850, -197.75] cm. Rooted on East bank lower hillside. 129.9 cm tall at scale 1.0.
- **East slope pine young 4** at [8300, 2600, -231.23] cm. Rooted on East bank lower hillside. 96.13 cm tall at scale 1.0.
- **East slope pine young 5** at [8570, 410, -216.12] cm. Rooted on East bank lower hillside. 104.56 cm tall at scale 1.0.
- **East slope pine young 6** at [8880, 2310, -189.85] cm. Rooted on East bank lower hillside. 129.9 cm tall at scale 1.0.

Five fresh checks verified all nine contacts, 110 terrain samples, eleven terrain and earlier plant meshes plus nine pines, and player movement. [Planting checks](test_runs/mansion_fresh_pines.md) · [Matched views](references/mansion-drainage/compare_04.png)

## East service approach

Verified a backup before editing. Surveyed 3,731 points on the original ground. The first narrow search could not get around the steep rock face. A wider survey identified the bend south of the crest. The fitted walk has a 21.4 m sampled centreline and a nominal 100 cm strip. It ends at [3950, 1150, -281.22] cm. The planned service threshold at [3600, 1150, 0] cm still needs a final climb, a landing and a door.

- **East service path rock footing**. Native scale, position [4250, 1150, -310] cm, yaw 180°, pitch 0°. [Original asset](https://polyhaven.com/a/coast_land_rocks_04)
- **East service approach lower slope**. Native scale, position [2040.0, 1275.0, -608.0] cm, yaw 0°, pitch 4°. [Original asset](https://polyhaven.com/a/coast_line_01)

The first automation run stopped because Unreal's console Python context does not set the script filename. The helper now loads from the project path and five new runs passed. The first eye-height view also showed a cut scan edge beside the approach. Added native lower ground and sampled the planned floor area before lowering it. After that addition, five fresh runs walked 39.2–39.2 m out and back in 12.60–12.60 s, checking 370 corridor samples and 96 beside it. The physical path uses the real player and measured route points. [Initial test finding](test_runs/mansion_fresh_service_fit_attempt_01.md) · [Five repair runs](test_runs/mansion_fresh_service_repair.md) · [Placement and path data](mansion_fresh_level.json) · [Comparison](references/mansion-service-path/compare_02.png)

## Mansion bedroom oak

Imported the original three 2K Oak Wood Planks maps after verifying the provider hashes. Created `/Game/Assets/PolyHaven/MansionFinishes/BedroomOak/MI_MansionBedroomOak.MI_MansionBedroomOak` from the existing M_Surface_Master. The texture repeat is 120 cm. Colour uses sRGB. The DirectX normal and roughness use linear inputs. The first setup hit a stale parameter lookup immediately after assigning the parent. Refreshed the instance and checked each parameter by reading it back before saving.

The D3D render uses a temporary Poly Haven table mesh. No sample actor or room material assignment was saved into the game map. Five Unreal sessions reloaded and verified the asset, all three source maps, the texture size and the player. [Material comparison](references/mansion-oak/compare_01.png) · [First import](test_runs/mansion_oak_import_attempt_01.log) · [Five runs](test_runs/mansion_fresh_finish_wood.md)

## Mansion marble paving

Verified three original provider checksums and imported the 2K colour, DirectX normal and roughness textures. The instance uses M_Surface_Master with a 1.5 m world repeat. Colour is sRGB, with linear normal and roughness. The Windows graphics preview uses an approved tabletop and the regular Unreal renderer. Removed that temporary preview from the editor session without saving it to the map.

Five Windows sessions reloaded the material and verified the source links, texture settings, repeat and player handling. The surface is ready for a room fit check once the floor geometry is installed. [Comparison](references/mansion-stone/compare_01.png) · [Five runs](test_runs/mansion_fresh_finish_stone.md)

## Mansion bathroom tile

Verified three original provider checksums and imported the 2K colour, DirectX normal and roughness textures. The instance uses M_Surface_Master with a 1.9 m world repeat. Colour is sRGB, with linear normal and roughness. The Windows graphics preview uses an approved tabletop and the regular Unreal renderer. Removed that temporary preview from the editor session without saving it to the map.

Five Windows sessions reloaded the material and verified the source links, texture settings, repeat and player handling. The surface is ready for a room fit check once the floor geometry is installed. [Comparison](references/mansion-tile/compare_01.png) · [Five runs](test_runs/mansion_fresh_finish_tile.md)

## Live checklist order

The live checklist displays an explicit upcoming queue. The current step, blocked steps and finished steps leave that list automatically. Checked-off steps require the five-pass count. Blocker notes can be updated, and a cleared blocker moves out of the summary. [Five checklist checks](test_runs/mansion_live_checklist_queue.md)

## Planting by the service path

Placed ten native-scale variants of the approved bush set in soil pockets at the path shoulders. Linked the provider's separate leaf opacity map to the masked shrub shader. After the glTF import interpreted the packed channels individually, imported the original surface mask directly for the shader with the provider's unchanged colour and normal maps. [Original shrub](https://polyhaven.com/a/wild_rooibos_bush) · [Initial import finding](test_runs/mansion_service_plant_import_attempt_01.log)

| Actor | Root position in cm | Supporting ground | Clearance outside 100 cm walking strip in cm |
| --- | --- | --- | ---: |
| Service path shrub 01 | 5580.0, 1215.0, -137.4 | East drainage rock bank | 27.81 |
| Service path shrub 02 | 5450.0, 1020.0, -144.5 | East drainage rock bank | 31.38 |
| Service path shrub 03 | 5270.0, 1250.0, -224.3 | East drainage rock bank | 30.89 |
| Service path shrub 04 | 5290.0, 850.0, -148.4 | East drainage rock bank | 55.37 |
| Service path shrub 05 | 5100.0, 1050.0, -227.4 | East drainage rock bank | 52.51 |
| Service path shrub 06 | 4980.0, 685.0, -177.8 | East drainage rock bank | 107.31 |
| Service path shrub 07 | 4760.0, 1050.0, -262.8 | East drainage rock bank | 61.18 |
| Service path shrub 08 | 4600.0, 750.0, -212.5 | East drainage rock bank | 45.83 |
| Service path shrub 09 | 4330.0, 1175.0, -280.8 | East service path rock footing | 39.15 |
| Service path shrub 10 | 4080.0, 940.0, -274.7 | East drainage rock bank | 97.87 |

Five fresh sessions verified all ten roots and the complete out-and-back route. The visual review used matched player-height cameras before and after planting. [Comparison](references/mansion-service-path/compare_03.png) · [Tests](test_runs/mansion_fresh_service_plants.md)

## Lower rock edge beside the service path

**Service path lower rock shoulder** was fitted at [4530, 1520, -405] cm, yaw 270°, original scale. Camera rays located the open edge beside the footpath. The first fit exposed its own border and was rolled back. Its audit also compared angled hit points with the wrong vertical surface. The next fit used the original lower slope for those comparisons and required the new terrain perimeter to stay buried.

The accepted fit measured 206 perimeter points at least 6.16 cm below the original surface, 48 overlap points and 18 seam samples above the original lower slope. It checked 91 locations against the future basement cut. The checked walking strip and ten existing shrub roots still passed.

[Before and after](references/mansion-service-path/compare_04.png) · [Five Windows runs](test_runs/mansion_fresh_service_blend.md) · [First failed run](test_runs/mansion_rock_edge_initial_failure.json)

## Outdoor checkpoint and why the remaining steps are held

The passenger cabin was moved to the skipped list. The shaft, ladder and landing doors still serve the escape. The seven active holds now name the specific missing dimensions or pieces. The current approved fire escape is too narrow for the player capsule and its steps are too steep for the intended stair geometry. [Fit findings](mansion_structure_fit.md) · [Skip checks](test_runs/mansion_checklist_skips.md)

Measured 671 existing ground locations around the 15 × 7 m ditch and covered passage. The existing rock rises east. The current service path crosses the intended channel. The next step is to find a lower outlet and preserve the footpath. [Grade and route evidence](references/mansion-ditch/grade.md) · [Windows tests](test_runs/mansion_fresh_ditch_grade.md)

The front gate study pairs the current view with five residential examples. The downloaded gate spans 295 cm at native size. The drive requires 600 cm and a supported approach. The first sheet used a drawing in one panel. The visual check caught it and a photograph of the finished installation replaced it before rerunning the checks. [Gate study](references/mansion-gate/notes.md) · [Comparison](references/mansion-gate/compare_01.png)

## Downhill drainage outlet

Surveyed 4,106 ground locations on the saved Windows map. The first path search found no continuously supported surface route from the planned basement sill to lower ground. The chosen route uses 8.62 m of open bed at a 2% fall, then a 3.50 m supported gravity pipe between the upper and lower banks. Sampled bank elevations descend beyond the pipe. The design leaves 2.13 m between the proposed 1.20 m channel and the existing 1.00 m walking strip. It calls for a cut of up to 112 cm and supports at both ends of the pipe. No drain was installed this pass. Five tests traced the proposed route and walked the existing footpath. [Outlet notes](references/mansion-ditch/outlet.md) · [Five tests](test_runs/mansion_fresh_ditch_outlet.md)

## Guard hut study

Compared a planned eye-height view with photos of five completed entrance projects. The plan keeps the vehicle lane open and places the staff workspace where it can see the stop and pedestrian gate. The estate frontage needs a supported drive before the hut can be fitted. The first Esentai image link returned 404. The architect's completed-project gallery had an available credited copy. [Photo comparison](references/mansion-guard/compare_01.png) · [Five tests](test_runs/mansion_fresh_guard_study.md)

## Service path rock colour

The lower slope kept its original Poly Haven Coast Line 01 colour, normal and roughness textures. The first rebuilt shader darkened the surrounding rock. The final material copies the original shading inputs and adjusts only base colour in a local region. The correction begins fading 120 cm from its centre and ends at 285 cm. The chosen centre is X 4570, Y 1480 cm. The saved override is on East service approach lower slope.

The two original camera angles were repeated and checked. The selected join measured 63.89 before and 42.59 after on the 0–255 brightness scale. The control crop moved by 0.57. A narrow dark edge is still visible beside the rocks. Five Windows sessions verified the route, the original texture source, the single material placement and the two captures. [Matched images](references/mansion-service-path/compare_05.png) · [Test results](test_runs/mansion_fresh_service_edge_colour.md)

## Fitting the downhill pipe

Compared four original Poly Haven kits. The two selected round sections make one 379.24 cm hollow galvanized assembly, leaving a nominal 14.59 cm beyond each bank marker at the planned 2% fall. Five Windows runs checked the open bore and both joints, then walked the existing route. Use it as a liner in a supported outlet. Fit support under both joints before placement. [Fit report](references/mansion-ditch/pipe_fit.md)

## Front driveway survey

Unreal repeated 5,601 unique probes across the drive, its two guard pads and the wider estate. Only the last 50 cm of the planned 20 m drive has sampled ground. The gate, street apron and both hut pads have no ground. The facing forecourt terrain lies 6.07 to 6.92 m below the planned front threshold. The next build work is to fit ground that can carry the driveway, gate and hut together. [Driveway survey](references/mansion-driveway/survey.md) · [Five tests](test_runs/mansion_fresh_driveway_grade.md)

## Guard hut fit

The original CC BY 4.0 Guard Kiosk by Kris Szozda measures 180 x 277.7 x 295 cm including its roof. The proposed east pad leaves 10 cm on each side, keeping the 6 m lane and 120 cm footpath clear. Five checks passed. The booth is saved with the study outside Unreal Content. The pad needs supporting ground and the door needs a physical clearance check. [Fit report](references/mansion-guard/fit.md) · [Five tests](test_runs/mansion_fresh_guard_hut_fit.md)

## Saved outlet and driveway ground

The new stone foundation joins the east banks under the planned pipe. The lower terrain closes the local hole underneath. Both are original Poly Haven meshes at scale 1.0. Unreal checked 113 ground points and 18 points under the two joints in each of five fresh sessions. Fine bedding needs between 1.3 and 8.2 cm of fill. The pipe remains in the asset library while the upper approach is reshaped. Follow the five built landscape examples in the drainage study and the bedding and apron details below. [Drainage study](references/mansion-ditch/notes.md) · [FHWA culvert bedding](https://highways.fhwa.dot.gov/federal-lands/std-drawings/Std602.pdf) · [FHWA outlet apron](https://highways.fhwa.dot.gov/federal-lands/std-drawings/E251-01.pdf) · [Five Windows checks](test_runs/mansion_fresh_outlet_supports.md)

The lower driveway and both hut pads now have ground using the original Coast Rocks 02 scan. The selected area meets the existing lower forecourt and stays below the planned house. The drive, gate and street approach hit ground at all 881 sample points across five fresh sessions. The existing footpath still passed. The finish, shoulders, street connection and the climb to the main door remain. The forecourt is about 6–7 m below the door. The five photographed arrivals in the gate study informed the vehicle and pedestrian approach layout. [Gate photo study](references/mansion-gate/notes.md) · [Five Windows checks](test_runs/mansion_fresh_drive_bed.md)

The matched Unreal captures show a continuous local foundation where there was a void. The upper bank edge and outer driveway edges still look abrupt. They need an approved bank and connecting ground with the finished profile. The first save was blocked by the open game window. Closing that window released the map file and the saves succeeded. Five new terrain candidates also needed a second collision load before their triangles returned hits. They are in the asset library and have not been placed. [Before and after](references/mansion-groundwork-before-after.png)

## Ditch installation check

Every one of the 184 points across the full 120 cm ditch width met the existing upper rock. The deepest cut needed is 118.23 cm at X 5210, Y 2260 cm. The intended ditch is at least 2.63 m clear of the present walking strip in this wider sampling. The bank still needs smaller approved parts that leave open space at the planned channel height. The lower pipe and player-sized culvert need separate installation checks. [Preflight measurements](mansion_ditch_install_preflight.json) · [Five runs](test_runs/mansion_fresh_ditch_preflight.md)

| Rank | Construction detail | Real examples | Saved map | Remaining work |
| --- | --- | --- | --- | --- |
| 1 | Open drain and protected outlet | Stone banks border a continuous sloping bed. The liner and apron sit in the ground. | Stone foundation and lower terrain are in. The upper bank sits over the planned bed. | Fit smaller source banks around the opening and put the liner in after the bed fits. |
| 2 | Driveway meets the street and house | The finish follows a connected grade. Retaining edges meet the ground. | Continuous ground supports the planned 6 m lane, apron and hut pads. The footprint still has unfinished outside edges. | Fit paving and shoulders, then join the lower court to the front door. |
| 3 | Guard hut landing | The staff door opens onto a level access pad. | The native booth fits the plan. The pad area now has terrain. | Fit the finished landing and test the door clearance and collision. |

The warmed bank scan rerun found seven possible facing placements. None was saved. They cover parts of the vertical edge and leave the original upper rock in the proposed channel. The checklist records the blocked ditch step and lists fitting an open bank as the next step.

## Continuous Landscape review map

Saved a verified copy of the last active map, its settings, plans and four exact old views before construction. The separate /Game/Maps/L_EchoProtocol_Mansion_Landscape review map has one 504 × 504 m Landscape from 1,018,081 height samples and six editable paint layers. Removed the eleven old ground actors from that map after importing the replacement. The original planting placements are listed for refitting. A real Character starts on the new ground and walks, crouches, jumps and respawns in the review map. [Backup and exact camera views](references/mansion-landscape/camera_review.md)

The first headless import created the shape but left the layer render unfinished. Applied the paint with the Windows renderer running and fixed a save callback that re-entered while Unreal saved the level. The first rendered grade showed a steep ridge beside the service road and a narrow, stretched bank. Reduced the depression outside the drain, widened and rounded the ditch banks, and separated the cut from the maintenance walking strip. Five fresh Windows runs of the revised map checked 254,016 ground hits, 7,056 component joins and 34,272 below-horizon view samples along nine planned routes per run. All those checks found zero issues. [Revised grade tests](test_runs/mansion_fresh_landscape_blendgrade.md)

| Rank | Difference from the real sites | Current review build | Still to build or verify |
| --- | --- | --- | --- |
| 1 | Precise paved edges and separate curbs | Road and hardscape footprints are painted onto level ground. | Fit solid approved paving, curbs and terrace edges into the Landscape and measure contact. |
| 2 | Maintained grass, beds and planted boundaries | Six painted layers define the main zones. Distant meadow reads rather tan and some close road repeats stand out. | Tune those transitions, place the planted beds, and compare again at the same cameras. |
| 3 | Structures meet the ground with a real edge | The ground reserves the house, helipad, pool and guard footprint. | Fit and audit physical joins as those assets are placed. |
| 4 | Drains read as built channels with natural banks | The ditch grade exists in the ground. | Fit the water outlet and detail the banks. |
| 5 | Scanned objects stay small and sit into the ground | No scanned rocks or plant meshes are in this review map yet. | Refit accents at original size with 5–15 cm of embed. Test their edges and intersections. |

The geometry checks cover the current review ground and its planned open-air routes. Final paving, plant and structure contacts, the remaining style comparisons and removal of unused packages are still pending. [Same camera proof](references/mansion-landscape/compare_01.png) · [Five-photo style comparison](references/mansion-landscape/style_compare_01.jpg)

The pad checks measured 3,905 points on the 36 by 28 metre house site and 835 points across the drive and hut zone. Each group passed five times, with grade about 2.03 cm below the planned finished surface. The raised drive now meets the planned entrance level. [House pad checks](test_runs/mansion_fresh_landscape_house_pad.md) · [Drive and hut pad checks](test_runs/mansion_fresh_landscape_drive_pad.md)


## Free mansion pilot and first basement layout

The separate Windows pilot passed five final play tests. The first basement drawing now marks eight outer wall runs with the lightwell kept open and the 240 cm drainage opening centred on E3. The 836 m2 outline, grid, opening, stair-level datum and overlaps were checked against the existing drawings. Basement construction is pending. [Outline](../docs/floorplans/mansion_basement_outline.json) · [Pilot checks](test_runs/mansion_pilot_Final.md)

## Drain and service approach checkpoint


- Refit E3 through the exterior wall. The first test detected the original sill and new culvert floor sharing the threshold surface. Cut the sill through the wall base and tied the lining below the slab, keeping the benchmark route continuous. Five fresh runs measured all 59 covered sections and walked to the apron and back. [E3 tests](test_runs/mansion_basement_drain.md)
- Split the original wide provider door into its existing frame, glass and two pivoting leaves. Kept the hinges at their original 75 cm offsets. Checked both closed leaves and the open passage. Five Windows runs passed with at least 137.79 cm of measured clearance. [Wider door tests](test_runs/mansion_basement_door.md)
- Fitted the three original-size water outlet sections to the continuous estate terrain. The 2% cradle preserves the 35 cm bore. Each run checked 17 points in the ditch bed and 36 supports under the pipe, traced the bore at three heights, and walked the nine-point footpath route. [Ditch tests](test_runs/mansion_ditch_crossing.md)
- Added the first supported E2 façade bay and landing. Updated the test to measure the 2 cm sill and slab separately. All five runs crossed the opening in both directions after checking the two closed leaves. The selected E2 player start is for the Windows review. [Service route tests](test_runs/mansion_service_door.md)

## Joined drain, lower stairs and garden grade

- **E3 lining and east Landscape.** Attached the proved lining, basement floor and exterior wall to the estate map at their recorded origins. Shaped the end of the apron, opened the terrain above the daylight cut and rechecked the 2.40 m passage, ditch, water pipe and footpath. The first test caught Landscape clipping the apron at (5270, 1455). Lowered the shoulder and restarted the tests. [Windows runs](test_runs/mansion_checkpoint_drain.md)
- **B1 stair core, landings and guards.** Fitted the native-size pilot stairs into the service stair room. Opened the upper landing at the garden level and integrated 1.05 m guards into the enclosing walls. The expanded audit found missing support at (2840, 1425), where a Landscape tile extends beyond the wall. Added a grade beam along both sides and the back to close that strip, then restarted the tests. The 3.60 m rise uses twenty 18 cm risers. [Windows runs](test_runs/mansion_checkpoint_stair.md)
- **Garden ground.** Shaped the 25 × 7 m terrace for a 1.5% fall away from the house and the 14 × 5 m level construction pad for the pool. Adjusted the outer ground and kept the walking connection. The paving and pool shell are later steps. [Windows runs](test_runs/mansion_checkpoint_garden.md)

[Reference notes](references/mansion-joined/notes.md) · [Same-camera grounds comparison](references/mansion-joined/grounds_before_after.jpg) · [Reference comparison](references/mansion-joined/compare_01.jpg)

## Helipad grade, full storm cut and outer hills

- **X1 helipad grade.** Levelled the planned 18 × 18 m pad plus 1 m of support around it, with an approach from the terrace. Saved the X1 review start. Every run checked 1,681 level samples and walked the pad. The maximum approach grade was 1.48%. Paving and equipment are later work. [Windows tests](test_runs/mansion_outer_helipad.md)
- **E3 storm cut.** Kept the apron and walking strip, refined the 1.2 m bed down to the water-only crossing, and formed a downhill tail beyond the pipe. The first audit compared an apron station to the earth datum. Corrected the audit to distinguish the apron from the subsequent soil bed and reran all five sessions. They checked the bore at three heights, the channel at 17 stations, and the upper route both ways. [Windows tests](test_runs/mansion_outer_storm.md)
- **Foothills.** Replaced the earlier perimeter heights with smoothly blended ridges on the same 504 × 504 m Landscape. The first study retained steep edges from the old terrain, so the final grade blends the untouched estate into a new continuous outer profile. Tested nearby ground on foot and checked the outer slopes and sightlines in all directions. The steepest measured point on the foot route was 8.08%. [Windows tests](test_runs/mansion_outer_hills.md)

The full estate audit ran with every local test. Each pass measured 254,016 ground points, 7,056 component joins and 34,272 below-horizon rays with zero reported issues. [Reference notes](references/mansion-outer-ground/notes.md) · [Reference comparison](references/mansion-outer-ground/reference_comparison.jpg) · [Helipad views](references/mansion-outer-ground/helipad_before_after.jpg) · [Drain views](references/mansion-outer-ground/drain_before_after.jpg) · [Hill views](references/mansion-outer-ground/hills_before_after.jpg)

The final helipad sightline exposed sky at the edge of the drain cut. Filled earth back over the buried roof, narrowed the Landscape visibility strip, and fitted the tapered E3 headwall returns into the banks. Reduced the cover on the turning side after a walk test caught the approach there. The five renewed drain tests include 20 cm-spaced rim traces and tunnel-clearance checks. [Drain rim comparison](references/mansion-outer-ground/drain_rim_before_after.jpg)

## Lawn, garden path and hill painting

- Painted the west and north lawns. The base texture originally rendered as pale tan. Tuned Lawn_ColorTint and softened the lawn edges where they meet the planned beds and paths. Adjusted paint at 899 vertices. [Lawn checks](test_runs/mansion_paint_lawn.md)
- Painted soil in the planting beds and gravel on the pool, terrace, helipad and service walks. The first render showed sandy soil and a broad gravel patch on the terrace. Darkened the soil tint and traded the older gravel patch for lawn between the marked routes, then restarted the garden tests. The beds use rounded shapes and the path transitions fade gradually. Adjusted paint at 2,977 vertices. [Garden checks](test_runs/mansion_paint_garden.md)
- Painted the outer ridges and foothills with meadow, soil and rock. Slope and broad surface patterns drive the exposed rock. The repeated fine pattern was visible in the first rendered hills, so Meadow and Rock now blend to broader colour at distance and fade the fine normals. The closer textures retain their world scale. Preserved the paint weights in the planned estate and on its paths. Adjusted paint at 956,244 vertices. [Hill checks](test_runs/mansion_paint_hills.md)

All 15 Windows tests opened a fresh copy of the saved level. Each read the six actual Landscape weightmaps at 1,018,081 vertices per layer, confirmed no empty paint vertices or out-of-tolerance weights, and passed the ground and first-person route checks. The grade, collision and asphalt weights were preserved.

[Before-and-after lawn](references/mansion-ground-finish/lawn_before_after.jpg) · [Before-and-after paths and soil](references/mansion-ground-finish/garden_before_after.jpg) · [Before-and-after hills](references/mansion-ground-finish/hills_before_after.jpg) · [Photo study](references/mansion-ground-finish/reference_comparison.jpg) · [Reference notes](references/mansion-ground-finish/notes.md)

## Fitted driveway, garden hardscape and X1 landing slab

- **Driveway and arrival court.** The asphalt runs from the street approach to the poured concrete court. Both 20 cm wide curb strips have a 15 cm raised section and tapered departures. Each run verified the 600 cm clear lane, 420 ground contacts and 21 transitions and edges. [Windows runs](test_runs/mansion_hardscape_drive.md)
- **Garden.** Fitted compacted gravel routes, a jointed stone-finish terrace, and a pool deck and 30 cm coping on the reserved 14 × 5 m footprint. The coping defines the outside of the future shell. Each run checked 569 ground contacts and walked the garden and service routes. [Windows runs](test_runs/mansion_hardscape_walk.md)
- **X1.** Fitted the 18 × 18 m concrete slab, 30 cm perimeter band and surface H on the level shoulder. The first rendered mark was too faint. Introduced editable neutral concrete and brighter marking instances from the existing Poly Haven scans, then restarted the helipad tests. Each run walked the approach and slab and checked the perimeter contacts, overhead clearance and both materials. [Windows runs](test_runs/mansion_hardscape_helipad.md)

The saved terrain still passed its whole-map audit in all 15 runs. [Paired visuals](references/mansion-hardscape/reference_comparison.jpg) · [Reference notes](references/mansion-hardscape/notes.md)

## E1 forecourt to front hall checkpoint

- **SM_Mansion_FrontHallSlab.** Fitted the ground-floor entrance slab at 0 cm finished level. The 25 cm section overlaps the basement wall by 5 cm and the buried bearing extends 20 cm under the forecourt. The first rendered floor showed a second joint pattern over the scan. Rebuilt the walking surface as one solid with the scan's own joints. All five final runs measured 1660 points and walked the E1 route in both directions. [Windows tests](test_runs/mansion_front_hall_floor.md)

- **SM_Mansion_FrontHallSouth.** Fitted a 35 cm south wall from 5 cm into the slab to 5 cm into the planned upper level. The E1 reveal and front window opening use the plan's centre lines. Each of five fresh Windows launches measured 2312 points across the floor, wall, joints and intended openings. [Windows tests](test_runs/mansion_front_hall_south.md)

- **E1 front door Frame, Left and Right.** Reused the CC0 Poly Haven assembly at its original dimensions and hinge offsets. Turned the finished face toward the forecourt after the first capture. The first door test intercepted an open leaf while measuring the slab, so the structural floor traces now ignore the moving leaves and the doorway checks measure them directly. In each final run both leaves blocked while shut and the open passage cleared at least 137.79 cm. The saved leaves are open for the review. [Windows tests](test_runs/mansion_front_hall_door.md)

Five study runs checked the five credited references and E1 baseline traversals. [Study tests](test_runs/mansion_front_hall_study.md) · [Matched views](references/mansion-front-hall/before_after.jpg) · [Reference comparison](references/mansion-front-hall/compare_01.jpg)

## Front hall glazing and side partitions

- **E1 south window 4.** Reused the CC0 212 × 39 × 230 cm Poly Haven window at scale 1.0, with the existing pilot's clear glass. Kept the approved window center, matched the pilot's 200 × 220 cm rough opening and moved the window 3.5 cm farther in after the first render revealed trim through the lintel. The two-sided E1 door-finish instances retain the provider textures and fix missing faces viewed from the hall. Each final window run passed 82 pane and window-joint probes plus the E1 walk. [Window tests](test_runs/mansion_front_hall_window.md)

- **SM_Mansion_FrontHallEast.** Fitted the 20 cm library partition with a bearing 5 cm into the hall slab and a 20 cm-deep tongue into the south wall. Each run passed 703 wall, thickness, bearing and corner probes. [East wall tests](test_runs/mansion_front_hall_east.md)

- **SM_Mansion_FrontHallWest.** Fitted the other 20 cm partition with the same bearing and corner detail, preserving the study opening at Y 400 cm. Each run passed 1406 checks across both walls and walked all 17 waypoints, including through the 100 × 220 cm rough opening in both directions. [West wall tests](test_runs/mansion_front_hall_west.md)

The hall still needs the north wall and its ceiling. The study opening is ready for a frame in its own step. [Matched checkpoint screenshots](references/mansion-front-hall/enclosure_before_after.jpg) · [Reference comparison](references/mansion-front-hall/compare_01.jpg)

## Front hall gallery wall, soffit and walkthrough

- **SM_Mansion_FrontHallNorth.** Fitted the 20 cm partition and its two overlapping corners. The 1.85 m gallery opening kept its floor-plan center. Each north run checked 744 faces, corners and slab contacts and walked the gallery and study openings both ways. [North wall tests](test_runs/mansion_front_hall_north.md)
- **SM_Mansion_FrontHallCeiling.** Fitted the 25 cm upper bridge slab and plaster soffit with support at the south, east and north walls. The 6 × 10 m double-height entry and 3 × 5.5 m stair opening remain clear for the upper enclosure and stair. Each test checked 148 seam locations, then separately confirmed 960 clear atrium samples and 264 clear stair-opening samples. [Ceiling tests](test_runs/mansion_front_hall_ceiling.md)
- **Walkthrough.** Each of five Windows sessions drove the first-person character through 29 waypoints, past all four walls and both side routes, and back through E1. Each session ran 7066 collision probes, including 297 targeted floor-edge samples, 192 corner samples and 148 ceiling joint locations. The installed joints had zero unexpected gaps at those samples. The study and gallery finishes beyond their thresholds, the upper enclosure and the grand stair are pending. [Walkthrough tests](test_runs/mansion_front_hall_walkthrough.md) · [Matched screenshots](references/mansion-front-hall/gallery_and_ceiling.jpg) · [Built soffit](references/mansion-front-hall/walkthrough_soffit.png)


## Guest gallery floor, wall boundaries and hall connection

- Saved a verified level backup before each changed stage, including previous gallery assets.
- Built SM_Mansion_GuestGallerySlab with real 25 cm thickness, bevels, metre UVs, native scale and complex collision. Its south notch matches the existing hall slab, so there are no coplanar overlapping floor faces. It continues the provider Marble 01 finish through the gallery opening.
- Built SM_Mansion_GuestGalleryWalls in four checked additions. North has the guest, living and dining openings. East has the staff passage. South has the guest bathroom, coat room and library openings, and reuses the existing hall partition across X610-1590. West is a solid 35 cm exterior wall. Internal partitions are 20 cm. All start at Z-5 and reach Z380. Wall unions remove internal duplicate faces, and buried tongues close joins to the existing hall wall without a second wall across the passage.
- Every piece has a reason. The slab supports indoor circulation. North and south partitions separate planned rooms. East separates staff circulation. West closes the exterior. No furniture, filler blocks or new room area was added.
- Native actor scale is 1.0. Openings exactly preserve the saved plan, including the 1.85 m open connection at X1000. Existing 100 cm openings retain 84 cm capsule clearance, with frames still pending.
- Corrected the existing asset exporter, which omitted FrontHall and GuestGallery. Retained a backup of the script, added both folders, refreshed the list through Unreal, and checked actual exported paths, bounds, source and license metadata during all five final walkthrough sessions. The extra work is recorded as a separate live checklist step and report.
- Each of seven scoped tasks had five fresh Unreal PIE runs. Every structural run walked the actual EchoTraversalCharacter, radius42 and half-height90, from the front hall around the gallery and back. Wall faces and floor contacts were traced at 25 cm spacing, including at Z1 and Z-4, with floor collision excluded from wall tests so it could not conceal a crack. Final runs also checked all four corners at 25 cm vertical spacing.
- Matched eye-height screenshots are under AI/references/mansion-guest-gallery. Study photographs remain outside Content. Comparison table clearly retains the ceiling, adjoining rooms, door leaves, trim, final materials, lights and furnishing as unfinished work. No claim of completed mansion or final visuals.

The Windows handoff was visually verified after reopening. Corrected the launcher readiness matcher from 'LoadMap complete' to Unreal's actual 'UEngine::LoadMap Load map complete' marker, which had reported a false timeout while the game was already running. No level or gameplay change.


## Guest gallery ceiling and frames checkpoint

| Actor or asset | Problem | Change and reason |
| --- | --- | --- |
| SM_Mansion_GuestGalleryCeiling | Gallery had no upper slab or ceiling. | Added a native-scale 25 cm solid slab bearing into the four walls, with a plaster soffit and concrete upper surface. It supports the planned upstairs gallery and closes the accidental overhead opening. |
| Ceiling / wall joints | Needed proof of continuous head contact. | Five dedicated fresh runs check 212 edge locations every 25 cm, plus overhead grid and bridge-top samples. Walls and slab are separately ignored as appropriate to prevent collision from concealing gaps. |
| Gallery frame actors WC_G, COAT, GUEST | Bare 100 cm rough openings. | Used copies of the installed CC0 Poly Haven small frame at native size, removing its separate 2 cm exterior sill for a flush indoor floor. The 90 cm clear opening fits the 84 cm capsule. Jamb feet touch the existing floor. |
| Gallery frame actors LIB, SERVICE, LIVING, DINING, FOY | Wider bare openings had no fitting complete provider frame. | Combined original provider jambs and cut header sections at native profile and UV scale. Preserved the existing openings, with measured minimum widths in enclosure_checkpoint.md. Every actor remains scale 1.0. |
| Saved level file | Old standalone preview held the map open. | Closed only the matching previous game preview and retried the save. No failed save or old receipt counted as a passing run. |
| Gallery frames, especially FOY at X930 Y995 | The first frame run detected a 2 cm raised sill from the exterior source. | Removed only the sill island in gallery-specific copies, preserving native jamb feet, source UVs and shared original asset. Restarted five fresh runs from zero, retaining failure evidence. |
| Service frame collision | Thin provider faces missed 30 seam traces from one direction. | Enabled two-sided triangle collision on the six gallery-specific frame assets and added reverse-direction probes. The same visible mesh supplies collision; no extra blocking boxes. |
| Frame test source/license check | Editor metadata APIs cannot be called during PIE. | Validate the saved packages before play, then match actual runtime meshes to the validated paths. Kept the failed attempt and restarted all five runs. |

The Windows target compiled for each step. Ceiling, dedicated contact audit and frame walkthrough each have five fresh Unreal PIE sessions. The real 180 cm Character traverses the connection. Frame sessions pass through all eight frames both ways and inspect the physical jamb and head seams. No new room area, door leaf, UI or gameplay system was introduced. Material finish, interior lighting, exterior fog appearance and adjoining rooms remain on the live checklist. Backups are under AI/backups/mansion-guest-gallery/ceiling and /frames.


## Guest gallery paint and lighting

| Actor or asset | Problem | Change and purpose |
| --- | --- | --- |
| M_Surface_Master | No albedo/normal/roughness contrast controls; old instance macro settings were absent from the actual graph. | Added exposed colour, normal and roughness finish controls with identity defaults. Backed up the original asset. Source textures remain connected. |
| GuestGalleryCeiling plaster slot | Raw scan looked strongly mottled and coarse. | Assigned MI_GalleryCeiling, using the source Poly Haven diffuse, DirectX normal and linear roughness with reduced variation and matte response. |
| GuestGalleryWalls and FrontHallNorth | Mottled render did not read as quiet contemporary paint. | Assigned MI_GalleryWalls to the gallery and shared partition, keeping the same source grain at reduced contrast. |
| Gallery ceiling fixtures and rect lights | No room fittings explained the light. | Eight source-model linear fittings at native scale, tops contacting Z355. Each has a 4000 lm / 4000 K shadow-casting rect source at the diffuser face. Fixture positions serve the circulation line at 3 m centres. |
| Estate photographic exposure | Auto exposure clipped the outdoor view. | Added one fixed unbound exposure volume, ISO800, shutter60, f4, bloom0.1. This intentionally balances indoor and outdoor views across the current estate. |
| Estate daylight and distance haze | Extremely dim daylight and dense near fog washed the gallery out under exposure gain. | Daylight4000lux, source angle5deg. Fog density0.001, start4000cm. Near gallery depth is clear while distant haze remains. |

Ceiling and wall steps each passed five fresh Unreal Character runs. Lighting passed five new Character runs, each with a fresh six-view D3D12 render and pixel checks. The view-check checklist row uses those same five render sessions. No extra sessions are invented. The first dark lighting preview was rejected before the clean sequence and is retained with metrics. Matched before/after and references are in AI/references/mansion-guest-gallery. The source model and scan are already approved CC0 Poly Haven assets. The Modern Ceiling Lamp API returned403, so the installed slim fixture was used without waiting for an account. No floor-plan, door clearance, C++ gameplay, camera motion or UI change. The Windows target compiled for every step; backups are under AI/backups/mansion-guest-gallery/{ceilingfinish,wallfinish,lighting}.

## 2026-11-19 — Guest gallery furniture (in progress)

Studied the five previously saved residential photos and current designer pages before placement. Native CC0 provider furniture fits the existing wall bays without changing architecture or routes. Backed up the saved map before installation; source StaticMesh packages are also backed up before adding triangle collision to meshes with no simple collision. The initial rendered seating view caught reversed chair facing: corrected it and restarted all five sessions from zero. Structural rays explicitly ignore new props so furniture cannot hide a wall/slab gap. Separate source, native-scale, footprint, support, intersection and capsule checks cover the props. Automated walks continue through all eight existing openings with the real 42 cm radius / 180 cm Character. Completion evidence will be appended after the five clean sessions for each step.

Detail install correction: the source catalog has a plant material and mesh sharing an id. The first unsaved installation selected the material entry and stopped. Restricted selection to catalog StaticMeshes paths; discarded the unsaved editor session and retried from the five-tested saved furniture map. No partial scene was saved and no tests counted.

Detail run 01 failed before movement: the provider note-stack model has 12 or fewer triangles and fails the standing primitive-mesh rule. Rejected it rather than relaxing the rule. Replaced that choice with the native Poly Haven Metal Office Desk Tray 01, rotated 90 degrees so its 41.35 cm depth fits the 52 cm credenza. Retained the failed receipt as mansion_gallery_details_rejected_paper.json; reset five tests to zero.

## 2026-11-20 — upstairs extension and hold-Shift sprint

Scope: the existing F1 family gallery, grand stair/bridge and family lounge. Keep bedroom and service openings closed until their destination rooms have safe floors. No paid assets, new account, new area beyond this approved plan, UI, or camera motion. Modern neutral plaster, oak and scanned concrete continue the accepted downstairs palette.

Movement: editable walk speed 500 cm/s and sprint speed 750 cm/s. Left Shift action has pressed/released bindings; crouching and ladders cannot use sprint speed. Five physical walk/run/release/crouch/stand trials are recorded in upper_sprint.json and .md. Two initial test-helper failures (unavailable Python Vector.size2d, then legacy axis input replacing the injected test axis) were corrected before counting the clean trials. The actual character movement code compiled successfully.

Native stair fit: reuse the previously approved project-original 380 cm pilot stair, 22 rises of 17.27 cm, two 150 cm wide flights and its native guards/landing, all at scale 1. The source structure is already credited under Option C. Rotate the complete assembly 270 degrees and place its top exit north, toward the F1 gallery. Adjust cores.grand to [12.3,3.1,3.4,5.4] m; the 300 cm opening could not fit both flights/guards. Original map, plan and source files are backed up in AI/backups/mansion-upstairs-20261120. Initial installation used an unavailable direct BodySetup property; corrected to the existing set_editor_property API before saving.

New structure: solid 20–35 cm walls start at Z375 cm, 5 cm inside floor level Z380; 25 cm slabs; 300 cm clear upstairs ceilings. New lounge columns and foundation support its floor. Shared gallery ceiling is reused as the upstairs slab, with an oak top; no duplicate flooring sheet. Fitted guards have 105 cm protection and oak coping. Existing unfinished bedroom/service destinations are not cut open. Window openings fit the 212 x 39 x 230 cm native Poly Haven assembly with frame overlap. UVs use metres and every actor scale stays 1.

Testing: each stage performs five complete independent traversal trials in one unattended PIE session, resetting the real character at the entrance for each trial; these are not five independent editor processes. Structure probes ignore furniture and fixtures. Reports update after each trial. Final review also repeats the route at sprint speed. Screenshots use temporary unsaved cameras at eye height 165 cm above each floor.

Rooms first run found an actual west-window jamb seam at (25,1250,456). Reduced all structural window cut widths from 210 to 200 cm, matching the earlier tested downstairs fitting; the native 212 cm frame now overlaps the wall by 6 cm at each jamb. Kept the failed receipt, and restarted all five room runs. No test ray was removed or weakened.

Furniture visual check rejected the ornate Sofa 03 and source-facing assumption. Replaced it with two more native Modern Arm Chair 01 seats, creating four modern seats around the table. The east pair now rotates 90 degrees and west pair 270, so all seat fronts face the conversation group. Restarted five furnishing runs after capture; no rejected run counts as completion.

Final checkpoint: all five stages passed five clean trials: sprint function measurements, stair access, room geometry, furnished route, and final review. Final review injects Left Shift through the engine key-input path, asserts 750 cm/s while held and 500 cm/s after release in every trial, and walks both stairs and the furniture route. It also verifies the approved provider paths/licenses against the manifest. The new rooms have 5626 scoped probes and 40 reached route points per final trial, with no reported gap or stuck/fell failure. This validates the real player route, not squad NavMesh behavior, combat missions, whole-project geometry, final art quality or 60 fps.

Reconciled 39 original fine-grained checklist entries with the shared five-run evidence; did not invent extra test sessions. Kept all unbuilt bedroom/service/terrace door routes, dedicated upper-light view checks and earlier downstairs detail/comparison work unticked. Full remaining inventory: AI/remaining_work.md. Windows target compiled successfully; the saved map is open in game mode with EchoTraversalMode, real player at E1. No account or asset blocker at this checkpoint.


## 2026-11-20 — Guest gallery and study references

Reopened the saved layout with the complete Poly Haven Potted Plant 02 and native Metal Office Desk Tray 01, replacing the prior rejected 12-or-fewer triangle note stack. The cabinet supports the tray and the pot rests at the gallery floor. Recorded source names match the placed assets.

The gallery checks found two regressions after the upstairs extension. The front lounge supports crossed the dining aperture probe at X1890 and then touched the edge of the 42 cm radius capsule near the dining approach. Moved the front pair from Y1330 to Y1450. The supports retain their full slab and foundation contacts and still sit under the outer walls. The foundation began at Y1290, so its top overlapped the existing Z0 gallery slab for 20 cm. Fitted its edge at Y1310 to meet the gallery slab. Kept the original packages and map under AI/backups/mansion-gallery-support-20261120 and the failed receipts in AI/test_runs. Updated bridge detection for the current upstairs bridge without dropping either slab-edge check.

Saved five credited real photographs and a practical study layout under AI/references/mansion-study. The next construction step is its 6 x 7 m solid floor and flush junction to the front hall.

Study floor checkpoint: built SM_Mansion_StudySlab from the approved 6 × 7 m room plan with a 25 cm fitted structural slab and 1.2 mm softened edges. Its east edge meets the existing front-hall slab at X590 cm and Z0, under the existing 100 cm doorway. Reused the existing Poly Haven 2K oak finish, matching the installed upstairs palette. Captured the same three views before and after. Study walls and ceiling are still separate checklist work, so outdoor daylight reaches the current floor.

## Study shell checkpoint — 20 November 2026

Installed the study's 20 cm north partition, fitted its joins to the existing hall partition, and applied the shared scanned plaster to the east wall. The existing 100 × 220 cm opening and flush oak-to-stone threshold remain clear. Built the 35 cm south and west facade walls, with 240 cm and 260 cm window reveals at their planned centers. Refit the south wall's buried footing beneath the forecourt paving, following the successful front hall construction, and verified bearing at three positions across the wall depth. The first support attempts hit paving and then landscape above the footing. Both diagnostic receipts are retained in AI/test_runs. The 25 cm ceiling bears into all four walls and closes at Z355 cm.

Each of the five stages passed five fresh runs. The ceiling's final runs each reached 14 route points and reported zero flags across 3,441 samples. One engine cache startup failed before loading the map, then the same saved map passed the remaining runs. The window openings and doorway still await their own fitting steps. The dark corner shading is visible in the captured shell and is available for the final junction and lighting comparisons.

[Wall screenshots and receipts](references/mansion-study/walls_checkpoint.md)

## Study joints and doorway — 20 November 2026

Sampled the study floor against all four walls and the stone threshold at 8 cm intervals. Tested the four upright corner seams at 6 cm intervals from both directions, and sampled the ceiling underside and bearing into all four walls at 8 cm intervals. The approved fitted joints passed without moving the slab or cutting a new opening.

Added the actor `Study door frame` at X607.5 Y400 Z0 with a 90 degree rotation. Reused the approved Poly Haven `SM_PH_GalleryFrame_100` at scale 1.0 with BlockAll collision. The jambs cover the rough 100 cm opening and leave 90 × 211.9 cm clear. The oak and stone surfaces meet at Z0 through the doorway. The saved map backup is `AI/backups/mansion-guest-gallery/studydoor/landscape.umap`.

Five stages passed five fresh runs each. The final run group checked 5,565 samples and reached 22 walking points per run, from outside the main entrance through the study and back out, with zero gap flags. Before and after photographs of the game were captured at the same eye height and camera angle. South and west glazing and wall finishes are the next three checklist steps. The study still has open window reveals and awaits furniture and lighting.

[Matched screenshots and five-run evidence](references/mansion-study/joins_and_frame_checkpoint.md)

## Study finish and room comparison — 20 November 2026

Installed native Poly Haven windows facing south and west. The first pass found open space between the two sashes in the south asset. The second side also had light gaps at the outer jambs. Closed the centers with 60 cm piers, extended the west outer jambs by 10 cm per side, and verified the saved frames, glazing and floor contact from both directions. Failed checks are in the diagnostic JSON receipts. The map and original wall packages have backups.

Set the study's two independent warm plaster instances, verified the oak and its material scale, and placed the original-size wooden table, writing chair, reading chair, low table and open notebook. The walking route crosses the front hall in both directions. The first lighting render exposed the desk and reading area too dark. The fitted shades now use two downward 30 cm lights at 3900 K. The view measurements and proof renders show the desk and wood floor with readable shadows.

All ten current stages passed five runs each. The furnished run group completes 25 walking points every time. The before and after captures are from matched eye-height angles. The visual comparison still shows differences in joinery, window proportions and the landscaping visible outside. [Study screenshots and receipts](references/mansion-study/finishes_and_furniture.md)

## Ground-floor room shells

- WC_G interior shell. Confirmed the physical slab, walls, ceiling, framed width and both directions of walking. Each of the twelve stages has five clean runs. [Matched screenshots and checks](references/mansion-powder-room/shell_checkpoint.md)
- COAT interior shell. Confirmed the physical slab, walls, ceiling, framed width and both directions of walking. Each of the twelve stages has five clean runs. [Matched screenshots and checks](references/mansion-coat-room/shell_checkpoint.md)
- LIB interior shell. Confirmed the physical slab, walls, ceiling, framed width and both directions of walking. Each of the twelve stages has five clean runs. [Matched screenshots and checks](references/mansion-library/shell_checkpoint.md)
- GUEST interior shell. Confirmed the physical slab, walls, ceiling, framed width and both directions of walking. Each of the twelve stages has five clean runs. [Matched screenshots and checks](references/mansion-guest-suite/shell_checkpoint.md)
- LivingRoom North wall. The first check ran exactly along the edge of the bevel at Z240 and flagged 17 tangent misses. The check now reads both sides of the lintel at Z239.5 and Z240.5.
- LIVING interior shell. Confirmed the physical slab, walls, ceiling, framed width and both directions of walking. Each of the twelve stages has five clean runs. [Matched screenshots and checks](references/mansion-living-room/shell_checkpoint.md)
- DiningRoom East and B1_StairCore. A lower panel shared the same plane as the service stair wall. The revised east wall uses the existing stair wall below Z105 and fitted upper masonry, with concealed overlap only at the joints.
- Dining doorway. The native frame measured 165 cm clear. Corrected the planning check to preserve the 87.5 cm half-width of the 175 cm frame.
- DINING interior shell. Confirmed the physical slab, walls, ceiling, framed width and both directions of walking. Each of the twelve stages has five clean runs. [Matched screenshots and checks](references/mansion-dining-room/shell_checkpoint.md)
- G_BATH interior shell. Confirmed the physical slab, walls, ceiling, framed width and both directions of walking. Each of the twelve stages has five clean runs. [Matched screenshots and checks](references/mansion-guest-bath/shell_checkpoint.md)
- G_DRESS interior shell. Confirmed the physical slab, walls, ceiling, framed width and both directions of walking. Each of the twelve stages has five clean runs. [Matched screenshots and checks](references/mansion-guest-dressing/shell_checkpoint.md)
- KITCHEN interior shell. Confirmed the physical slab, walls, ceiling, framed width and both directions of walking. Each of the twelve stages has five clean runs. [Matched screenshots and checks](references/mansion-show-kitchen/shell_checkpoint.md)
- Guest suite, north openings. Once both adjoining rooms had fitted frames, the room shell test read the new jambs as a blocked aperture. The shell and installed frame clearances are now checked separately. The child rooms keep their full capsule clearance tests.

## Fifteen-percent Windows checkpoint

Nine connected ground-floor interiors passed their fitted structure and walking checks. The 25 cm dining slab replaces the old foundation surface. The north and east walls take the back and east pier loads, so the kitchen opening stays clear. The dining ceiling doubles as the upper lounge floor and ends inside the shared kitchen wall. Nine rooms now have working ceiling fixtures, six have tuned floor finishes, and three have fitted baseboards. Five fresh runs passed for each completed item. [Milestone evidence](mansion_milestone_15.md)
- Final replay: the earlier foyer test expected the old ceiling. The handoff test now uses the existing stair layout, checks the real front door and travels to the guest gallery. The upper check separately covers the stair opening and lounge floor.
- Suite A floor. The study north wall cap and powder-room partition reached the upper walking face. Their tops are now 1 cm below the oak surface and still 24 cm into the floor slab.
- Suite A doorway. The ground gallery wall cap also reached +380 cm. Its top now stays below the shared deck while the wall still overlaps it. Kept the original package in the north-stage backup.
- Suite A western facade. The study wall projected 5 cm through the upstairs floor line. Fitted the seam at the shared slab with a recessed overlap and preserved the original window openings below.
- Suite A south facade. Preserved the study windows and fitted the upper bathroom and dressing room wall connections with a hidden overlap below the new floor line.
- Suite A dressing room east wall. The older front-hall wall capped 5 cm above the upstairs floor. Fitted its cap beneath the deck and used a concealed wall joint above.
- Suite B wardrobe. The wall scan lay directly on the edge of the doorway at Y600. It now samples either side so the fitted wall and intentionally empty passage are each checked.

- Suite B dressing southeast corner. The initial diagonal reached the adjacent bathroom return and failed the actor check. Shortened the ray's southward slope to cross the dressing return first at each height. Retained the failed result for review.

## Additional mansion rooms

- B dressing shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-suite-b-dressing/shell_checkpoint.md)
- Suite D bedroom shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-suite-d-bedroom/shell_checkpoint.md)
- D bath shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-suite-d-bath/shell_checkpoint.md)
- D dressing shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-suite-d-dressing/shell_checkpoint.md)
- Master bedroom shell. Checked the slab, walls and ceiling, fitted a 130 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-master-bedroom/shell_checkpoint.md)
- Master bath shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-master-bath/shell_checkpoint.md)

- Master dressing floor at Y2295. The top of SM_Mansion_DiningRoomNorth lay flush with the upstairs oak and could draw over it. Trimmed the cap 1 cm into the supporting deck. Re-exported the dining deck with an unbeveled walking edge flush with the kitchen deck. Added probes across the join at Y2310.
- Master dressing shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-master-dressing/shell_checkpoint.md)

- Staff corridor at E2. The generic corner circuit tried to walk into an open door leaf at X3483 Y1070. Kept the existing door's collision and routed the cross-corridor walk before the leaves. Added a through-and-back walk across the E2 sill on the middle of the clear passage.

- Staff corridor north / south wall caps above the E2 vestibule. The room-height probe at Z301 was between the existing side wall top and the upper extension. Extended both new wall heads down from Z305 to Z300, giving a 5 cm buried lap with the existing wall and 25 cm with its ceiling.

- Staff corridor east at the existing E2 entry. Fitted a full-depth lintel across the vestibule so the future upper service hall has a supported east edge. It overlaps the existing wall and canopy above Z300. The wall probes now measure the masonry behind the native frame. The walking route still crosses the actual door with collision on.

- Staff corridor ceiling. Used the measured 40 cm entrance-wall footprint to end interior ceiling samples before the structural lintel. The extended perimeter tests measure the integrated E2 soffit immediately inside each bearing wall and check both bounding walls separately.

- Staff corridor main jambs. The existing gallery frame mounts 7.5 cm into the east side. The original test measured across the opposite chamfer. Measured through the actual frame pivot and checked that the frame remains centered in the opening.
- Staff corridor shell. Checked the slab, walls and ceiling, fitted a 130 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-staff-corridor/shell_checkpoint.md)

- Garage north and the opposite mudroom face. The staff corridor ceiling's long edges shared the same plane as the opposite sides of the walls. Inset both edges 1 cm. Each ceiling edge still overlaps the wall by 19 cm and no longer covers the room-facing surface.
- Three-car garage shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-garage/shell_checkpoint.md)
- Staff mudroom shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-staff-mudroom/shell_checkpoint.md)
- Staff lockers shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-staff-lockers/shell_checkpoint.md)
- Staff kitchen shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-staff-kitchen/shell_checkpoint.md)
- Main pantry shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-main-pantry/shell_checkpoint.md)
- Service utility shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-service-utility/shell_checkpoint.md)
- Bedroom / service hall shell. Checked the slab, walls and ceiling, fitted a 130 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-upper-service-hall/shell_checkpoint.md)

- Suite C west / Suite B bath north joint near Y396. The old bathroom return ended short of the shared surface. Extended the same solid divider to the face of the adjacent east walls. The existing overlap tabs remain buried. Added traces on both sides of the flush return.
- Suite C bedroom shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-suite-c-bedroom/shell_checkpoint.md)
- C bath shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-suite-c-bath/shell_checkpoint.md)
- C dressing shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-suite-c-dressing/shell_checkpoint.md)

- Suite A bedroom, south wall beside the two fitted frames. The lighting rerun hit frame trim that projects over the wall face at X98. The structural traces now measure the wall behind adjoining door trim. Frame widths remain checked in each room and the walking tests use all door collision.

- Living room south skirting at X1105. The installed frame is 192 cm wide on a 180 cm rough opening. Cut the trim to the native casing edges, so the baseboard ends against the visible casing instead of overlapping it.
﻿
## Thirty-percent Windows checkpoint

Verified 23 new rooms and corridors, fitted lighting and ceiling finishes, and the conversation group and skirting in the living room. See the room reports for clear widths and walking points. [Milestone evidence](mansion_milestone_30.md)

- Wellness hall floor at the wide basement doorway. The original floor probe hit the open door leaf at its pivot. The floor audit now checks the continuous slab under the door hardware, then checks the walking surface and native sill separately with the door and frame collision on.
- Wellness hall shell. Checked the slab, walls and ceiling, fitted a 143.9 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-wellness-hall/shell_checkpoint.md)
- Service hall shell. Checked the slab, walls and ceiling, fitted a 143.9 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-lower-service-hall/shell_checkpoint.md)
- Cinema shell. Checked the slab, walls and ceiling, fitted a 110 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-cinema/shell_checkpoint.md)

- Wellness hall at the new cinema entry. Registered the neighboring room's fitted jambs with the hall's structural checks so the lintel is checked behind its trim. Actual walking and cinema frame clearance still use all collision. Kept the installed foundation's smooth concrete surface.
- Wine cellar shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-wine-cellar/shell_checkpoint.md)

- Lobby player start. Moved the old outdoor start to E1 on the front-hall slab at X940 Y110 facing the hall. Five fresh sessions verified the colliding slab under the real player and all 45 points through the lower stairs, cinema and drain and back. [Route report](test_runs/mansion_basement_access.md)
- Media store shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-media-store/shell_checkpoint.md)

- Media equipment room. Fitted SM_Mansion_MediaStoreEast and SM_Mansion_MediaStoreCeiling. Verified the room against the shared foundation, hall and wine cellar partitions. The flush north doorway is 90 cm clear. Fitted two native Poly Haven strip fixtures. Five complete Windows walks reached the room and all 50 route points. [Room checks](references/mansion-media-store/shell_checkpoint.md) · [Full route](test_runs/mansion_media_store_access.md)
- Staff room shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-basement-staff-room/shell_checkpoint.md)
- Staff bath shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-basement-staff-bath/shell_checkpoint.md)
- Linen store shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-linen-store/shell_checkpoint.md)
- Indoor pool / spa shell. Checked the slab, walls and ceiling, fitted a 130 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-indoor-pool/shell_checkpoint.md)
- Gym shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-basement-gym/shell_checkpoint.md)
- Change / shower shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-pool-changing-room/shell_checkpoint.md)
- Treatment room shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-basement-treatment-room/shell_checkpoint.md)
- Spa store shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-spa-store/shell_checkpoint.md)

- Spa store got the native-sized Poly Haven Steel Frame Shelves 03 with its three drawers. Updated the furniture check to measure the whole assembly. All five reruns kept the floor supported and the aisle clear. [Shelf checks](test_runs/mansion_room_well_store_primarything.md) · [View](references/mansion-spa-store/primarything_interior.png).
- Measured the covered basement lightwell. The kitchen slab spans the whole planned recess. The lightwell edge is queued for glazing, a recess base and the changing-room window. [Survey](references/mansion-lightwell/decision.md).
- Mechanical plant shell. Checked the slab, walls and ceiling, fitted a 110 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-basement-plant/shell_checkpoint.md)

- The mechanical-room entrance stayed centered at X 3340 cm. The new 120 cm rough opening takes the fitted frame at scale 1.0, with 110 cm measured clearance. The original drain was retained and all five full basement routes passed. [Door checks](test_runs/mansion_room_plant_door.md) · [Room](references/mansion-basement-plant/shell_checkpoint.md).
- Security / CCTV shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-basement-security/shell_checkpoint.md)
- Back service hall shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-back-service-hall/shell_checkpoint.md)
- Maintenance workshop shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-maintenance-workshop/shell_checkpoint.md)
- Secure storage shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-secure-storage/shell_checkpoint.md)

- The expanded basement route passed all 115 waypoints in each of five fresh Windows runs. The proof report links the 790 individual receipts for the 158 completed items. [Verified basement progress](test_runs/mansion_basement_verified_progress.md).
- Measured the vertical core in a running game. The basement foundation hit at all 352 stair and 264 lift sample points. The ground-floor lift footprint still hits terrain or the stair core across the sampled area. Preserve the working stair and staff corridor before cutting that footprint for upper access. [Measured core](mansion_vertical_core_survey.json) · [Stair photographs](references/mansion-basement-service-stairs/reference_sheet.jpg).

- Basement staff room. Fitted skirting and the scanned ceiling finish. Closed the 16 cm break between SM_Mansion_WellnessHallSouth and SM_Mansion_LowerServiceHallSouth at X2392–2408 cm. The joint and player route passed five fresh runs, and the lobby route reached all 55 points in each of five runs. [Fixes, checks and comparison](references/mansion-basement-staff-room/checkpoint.md)
- Lift lobby and shaft shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-lift-lobby/shell_checkpoint.md)

- Fitted the basement stair doorway and lift landing. Added the ground-to-upper stair, guarded landing and three clear frames. Two lift-landing fixtures make both doors readable. All 27 checklist steps passed five checks and each of the five lobby walkthroughs reached all 142 points. [Test links and comparison](test_runs/mansion_vertical_routes_verified.md)

## Ground-floor lift landing

- Fitted `SM_Mansion_GroundLiftDeck` flush with the staff hall and left the 130 × 310 cm shaft opening within it. Install checks measured the floor and the post bases. `SM_Mansion_GroundLiftShaftGuard` protects that opening.
- The first north-wall run found that `SM_Mansion_StaffKitchenSouth` already closes the west part of the side. Kept it and the existing lockers wall. Removed the duplicate actor, checked its package had no referencers and moved the spare asset to `/Game/_ToDelete`.
- Fitted `SM_Mansion_GroundLiftCeiling` below the next landing and protected its opening with `SM_Mansion_UpperLiftShaftGuard`. Fit checks measured the 90 cm clear frame at the staff hall.
- The terrain and footing still close the vertical path below the guard. Keep the guards while fitting the shaft lining and ladder.

[Twelve five-run checks](references/mansion-ground-lift-lobby/shell_checkpoint.md) · [Full 152-point walk](test_runs/mansion_ground_lift_circulation.md) · [Comparison](references/mansion-ground-lift-lobby/compare_landing.jpg)

- Fitted the basement stair doorway and lift landing. Added the ground-to-upper stair, guarded landing and three clear frames. Two lift-landing fixtures make both doors readable. The extended pass also fitted both lift landings and verified the upper stair landing. All 41 checklist steps passed five checks and each of the final lobby walkthroughs reached all 152 points. [Test links and comparison](test_runs/mansion_vertical_routes_verified.md)
- UpstairsServiceStair shell. Checked the slab, walls and ceiling, fitted a 110 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-upstairs-service-stairs/shell_checkpoint.md)
- UpperLiftLanding shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-upper-lift-lobby/shell_checkpoint.md)

- Built the supported upstairs stair and enclosed roof access, fitted two ceiling lights and joined both upper lift thresholds. Five runs passed for each of 35 checklist items. The lobby walk reached all 179 points in five runs. [Fixes, test results and photos](test_runs/mansion_roof_and_upper_lift_verified.md)
- UpperServiceGallery shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-upper-service-gallery/shell_checkpoint.md)
- UpperLaundry shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-family-laundry/shell_checkpoint.md)
- Housekeeping shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-housekeeping/shell_checkpoint.md)

- Joined the upper lift landing, service gallery, laundry and housekeeping. Fitted the gallery and utility room lighting. Each of 39 checklist items passed five Windows runs, and the lobby walkthrough reached all 199 points five times. [Fixes, tests and photos](test_runs/mansion_upper_service_rooms_verified.md)
- ControlledVestibule shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-controlled-vestibule/shell_checkpoint.md)
- UpperSafeRoom shell. Checked the slab, walls and ceiling, fitted a 90 cm clear entrance and walked both ways. Five successful runs per step. [Test and comparison](references/mansion-safe-room/shell_checkpoint.md)

- Fitted the upper vestibule and safe room with shared slab and doorway. All 26 checklist items passed their five runs. The connected route passed all 213 points in five Windows runs. [Screenshots and tests](test_runs/mansion_safe_room_verified.md)

- Fitted the supported service terrace, flush opening and 105 cm edge protection. Lowered the pantry bearing below the floor plane at the slab seam. All four steps passed five Windows runs. [Tests and screenshots](references/mansion-upper-service-terrace/checkpoint.md)

- Extended the supported roof path to both ends, fitted a continuous edge and verified its stair approach. Each step passed five Windows runs. The complete lobby walk passed all 241 stops in every run. [Tests and photos](references/mansion-roof-walk/checkpoint.md)

- Fitted the family roof terrace, including its three beam supports above the lower patio and a 2.4 m level connection. All five tasks passed five runs. The full Windows route reached 255 stops in each run. [Tests and photos](references/mansion-family-roof-terrace/checkpoint.md)

- Fitted the two supported south roof decks, a 105 cm guard and eight entrance rooflights. All five steps passed five Windows runs, and the full lobby route reached 273 stops five times. [Tests and photos](references/mansion-south-roof/checkpoint.md)

- Joined three existing roof slabs, fitted the protected service terrace and connected it to the family roof. All four steps passed five runs, and the three rooms below retained their fitted ceiling edges. The full Windows route reached all 285 stops five times. [Tests and photos](references/mansion-roof-service-terrace/checkpoint.md)

- Built the east patio canopy and connected the guarded east roof terrace at Z740 cm. All five steps passed five runs with zero detected gaps. The covered patio and service roof retained their routes. [East roof checkpoint](references/mansion-east-roof-terrace/checkpoint.md)

- Built a supported roof machine room and connected it to the main walk and east terrace. Thirteen checklist steps passed five runs each. Five full lobby walks reached all 313 stops. [Roof machine room report](references/mansion-roof-plant/checkpoint.md)

- Mounted two low-profile fixtures under the east patio canopy. Five walks passed the frame, footing and fixture checks. [Same-angle photos and test results](references/mansion-east-patio-lights/checkpoint.md)

- Opened the roof lift landing from the main roof path. Thirteen steps passed five checks each. The existing shaft guard stays in place until the vertical route is fitted. [Roof lift checkpoint](references/mansion-roof-lift/checkpoint.md)

- Furnished the basement staff room with the native-scale Poly Haven wood table and two facing chairs. Five walks crossed the hall and washroom doors around the group. [Staff room seating and tests](references/mansion-basement-staff-room/seating_checkpoint.md)

- Improved the light at both staff-room aisles after furnishing. Three fitted lights and the two doorways passed five checks. [Player-height lighting comparison](references/mansion-basement-staff-room/lighting_after_seating.md)
\n- Opened the saved staff room checkpoint in the Windows game at the lobby. The renderer reported overlapping local lights above its virtual-shadow-map limit at startup. Logged a final shadow check to measure affected views and tune overlapping light ranges.

- Placed native Poly Haven mugs and a notebook on the staff break table. Moved the mug set in from the table edge. Tabletop contact and both door routes passed five Windows checks. [Screenshot](references/mansion-basement-staff-room/smallthings_tabletop.png) · [Test runs](test_runs/mansion_room_staff_smallthings.md)

- Finished the staff and media floors on the original slab, placed the staff tabletop details and fitted the media shelves, controls, accessories and light. Eight checklist steps passed five runs each. [Staff finishes](references/mansion-basement-staff-room/basement_finish_checkpoint.md) · [Media finishes](references/mansion-media-store/basement_finish_checkpoint.md)

- Fitted the wine cellar floor, walls, ceiling, fixtures, native shelves, tasting table and stock. Seven checklist steps passed five fresh runs each. [Cellar checks and photos](references/mansion-wine-cellar/finish_checkpoint.md)

- Fitted the linen store walls, ceiling and tile, added native storage and baskets, and checked both lights. Six checklist steps passed five runs each. Five full Windows walks covered all 325 stops. [Linen store comparison and checks](references/mansion-linen-store/finish_checkpoint.md)

- Fitted ceramic tile, wall-base trim and a scanned ceiling in the staff washroom. Three checklist steps passed five runs each. [Washroom comparison and test results](references/mansion-basement-staff-bath/surface_checkpoint.md)

- The latest basement comparisons show the original retaining walls still have a dark, mottled surface. Added a separate finish step for each affected room. Future work should change each room-facing finish on the original mesh while keeping its structure and collision.

## Staff washroom fittings and retaining finish

Installed the basin, toilet, mirror, soap dispenser and paper holder at scale 1.0. Changed the finish on the original room-facing wall and tuned the light. The four checklist steps passed 20 Windows runs in total, with 14 walking points and zero gaps per run. During initial fitting, moved the provenance check to the saved material manifest and corrected the mounting allowance on the basin test. [Comparison, placement and results](references/mansion-basement-staff-bath/fittings_checkpoint.md)

- Refinished the room-facing retaining wall in five basement rooms and kept the original solid geometry. Each room passed five Windows checks with zero reported gaps. [Same-angle comparisons and results](references/mansion-basement-staff-room/retaining_wall_checkpoint.md)

- Cinema floor now uses neutral low-sheen carpet on the existing slab. An early high-contrast pattern was replaced after looking at the room. Five Windows walks passed with no gaps. [Cinema floor checkpoint](references/mansion-cinema/floor_checkpoint.md)

- Fitted the basement cinema carpet, walls and ceiling, ten acoustic panels, six seats, the framed screen and controller table. Each fit-out step and the final comparison passed five Windows checks. The first carpet and the first pass on the new lighting were adjusted after reviewing their screenshots. [Fit-out results and comparisons](references/mansion-cinema/fitout_checkpoint.md)

- Walked the indoor pool deck and steps, through the original hallway door and into the changing room. A visible overlap at the rim was removed and the updated basin, water, loungers, towels and lighting all passed the five Windows checks. [Fit-out comparison and test reports](references/mansion-indoor-pool/fitout_checkpoint.md)

- Five full Windows walks passed all 329 stops through the furnished cinema and the pool. The old cinema check reached into the chair row. Updated the route to enter, walk between rows, and return through the door before crossing to the pool. [Full route reports](test_runs/mansion_basement_finishes_circulation.md)

- Turned the linen-store cupboard so its slatted doors face the walking aisle. Checked both door faces, the baskets and 10 walking stops in five runs, with no gaps. [Player view](references/mansion-linen-store/cabinetface_cabinet.png)

- Fitted the pool changing room with a bench, cupboard, basket and towels, a walk-in shower, glass, flush floor grate and tile lining. Checked the original pool threshold and the turn around the screen. An early installation check could not locate the wall in the editor world. The saved geometry gave a measured X 1700 cm wall face, which the in-game traces confirmed. Moved and softened the shower light after reviewing the first capture. Five runs passed at every step. The last five found no gaps and reached all 16 stops. [Comparison and tests](references/mansion-pool-changing-room/fitout_checkpoint.md)

- Mounted the original cinema projector above the seating. Each of five Windows tests confirmed the mount and lens-to-screen line, found no gaps, and walked all 16 stops beneath 274 cm of clear height. Side vents are visible under the revised light. The mount is still dark from the aisle and has a follow-up lighting step. [Reference comparison and checks](references/mansion-cinema/projector/notes.md)

- Mounted four cinema speakers with fitted grilles and recessed drivers. All five runs confirmed wall contact, found no gaps and reached 16 walking stops. Reframed the rear view to show both speakers. They are visual fixtures. [Reference comparison and checks](references/mansion-cinema/speakers/notes.md)

- Replaced the cinema projector test fill with a fitted upward light over an acoustic panel. The mount is visible in the same player view. Five runs confirmed the light stays fixed against the wall and all 16 room stops remain reachable. [Before and after](references/mansion-cinema/projector/compare_02.jpg)

- Assigned 48 m² of Poly Haven rubber tile to the original gym slab. Its sheet size is 2 m and the pool opening in the shared foundation stays intact. Five walks reached 14 stops with no gaps. [Checks](test_runs/mansion_room_gym_finishfloor.md)

- Fitted 8 cm rubber wall trim in the gym. A first check caught trim extending behind the casing at X1455 cm. Recut it to meet the measured 112 cm door casing. All five new runs reached 14 stops with no reported gaps. [Checks](test_runs/mansion_room_gym_finishwall.md)

- Retuned the gym ceiling with a matte plaster finish. The same ceiling and light fixture contacts passed five sets of traces and walks. The ceiling still looks dark in the screenshot, so the room light check stays open. [Ceiling view](references/mansion-basement-gym/finishceiling_ceiling.png)

- Added a two-tier rack and bench in the original west-side exercise zone. Their feet contact the slab, and all five runs reached 18 stops around the bench and through the hallway without gaps. [Gym weight view](references/mansion-basement-gym/primarything_weights.png)

- Fitted a native metal stool and water bottle by the gym entrance. Added the exact published size to the importer and verified the bottle rests on the seat. Five Windows runs reached 18 stops with zero gaps. [Player view](references/mansion-basement-gym/smallthings_bottle.png)

- Moved and aimed the two gym ceiling lights to separate the bench and weights. The room still has some dark corners. All five walks reached 18 locations and both lights passed their mounting checks. [Player view](references/mansion-basement-gym/lightcheck_weights.png)

- Mounted three backed training mirror panels on the gym wall. All five runs reached 18 stops and traced the wall behind the mirror and the collision surface in front. The panels reflect the ceiling light and lit surfaces. [Player view](references/mansion-basement-gym/mirror_mirror.png)

- Fitted the gym's 196 cm treadmill and improved the light across its belt and handrails. Repeated all five Windows runs after the light adjustment. All 20 walking stops and 6,346 traces passed without gaps. [Before light adjustment](references/mansion-basement-gym/cardio_before_lighting.png) · [After](references/mansion-basement-gym/cardio_treadmill.png)

- Compared the fitted gym against the five saved reference photos. The gym's darkest corners still differ from the real lighting. The final geometry and walking test passed five times with 20 stops and no gaps. [Gym room report, images and tests](references/mansion-basement-gym/fitout_checkpoint.md)

- Fitted 56 m² of Poly Haven oak to the original treatment-room slab. The existing rear threshold stays level. The five checks reached 14 stops with no gaps. The following wall check walks through both doorways. [Player view](references/mansion-basement-treatment-room/finishfloor_interior.png)

- Fitted oak wall trim up to the two treatment-room casings and walked down the full side aisle into the spa store. Each of five runs made 6,858 traces, reached 17 stops and found no gaps. [Rear entry](references/mansion-basement-treatment-room/finishwall_rear_entry.png)

- Finished the treatment-room ceiling in warm matte plaster. The existing room joins and fixture mounts passed five checks through both doorways. The ceiling remains dark in the current light, which will be adjusted after the table is fitted. [Player view](references/mansion-basement-treatment-room/finishceiling_ceiling.png)

- Fitted the life-size oak and linen treatment table with a padded headrest and slatted shelf. Five runs reached 23 stops on both sides of it, including both doors, and found no gaps. [Table view](references/mansion-basement-treatment-room/primarything_table.png)

- Put a towel stack on the table and one on the lower shelf. Updated the old tabletop trace to take the towel into account. The separate support checks verified both stacks, and five walks reached all 23 stops. [Towels](references/mansion-basement-treatment-room/smallthings_towels.png)

- Aimed the treatment-room fixtures toward the table and the approach to the spa store. Five Windows runs verified the fixtures, complete route and 23 walking stops with no gaps. [Table after lighting](references/mansion-basement-treatment-room/lightcheck_table.png)

- Compared the fitted treatment room with five reference photos. Five final Windows runs found no gaps and reached all 23 points around the table and through both doors. The report records darker ceiling corners and the unfinished finishes in the neighboring spa store. [Reference comparison and individual checks](references/mansion-basement-treatment-room/fitout_checkpoint.md)

- Repeated the full Windows circulation walk after the cinema, gym and treatment-room fit-outs. Each of five runs reached all 329 stops from the lobby start and returned to it. [Full walking report](test_runs/mansion_basement_finishes_circulation.md)

- Fitted 21 m² of low-sheen Poly Haven Interior Tiles on the existing spa-store slab. The original shelf, floor edges and doorway passed 3,920 probes and 14 stops per run in five runs. [Checks](test_runs/mansion_room_well_store_finishfloor.md)

- Refinished 24.104 m² of the original retaining wall on the spa-store side and fitted the baseboard. Softened the repeating diagonal marks after seeing the first capture. All five reruns reached 14 stops with zero gaps. [Finished wall](references/mansion-spa-store/finishwall_interior.png)

- Applied a matte finish to the original spa-store ceiling. All five runs checked the room joins and the ceiling light mounts. The ceiling remains dim with the original light angles. [Checks](test_runs/mansion_room_well_store_finishceiling.md)

## Basement spa store linens and light

- Installed three folded-linen stacks on the existing provider shelves, at native authored size. Measured the board faces in the original Poly Haven geometry and verified support in the play world after the editor-only trace missed the shelf.
- Aimed the two fixtures across the shelves and threshold. Compared the matching player captures with the five study photos. The aisle reads clearly and the shelf shadows still show grain.
- Linens, light and final capture each passed five fresh Windows sessions. The final tests reached 14 route stops and sampled 4,133 contacts per run with zero gaps.

## Basement machine room fit-out

- `SM_Mansion_B1_Foundation`: assigned Smooth Concrete Floor to the 27.5 m² plant-room surface. The solid floor passes level through the door and drain approach.
- `SM_Mansion_B1_ExteriorWall`: applied the room-zone plaster to the 13.3005 m² inside face. Blender verified a closed, identical-volume retaining mesh, and the Windows tests confirmed the existing drain opening and wall joints.
- `SM_Mansion_BasementMechanicalRoomCeiling`: assigned the low-sheen plaster on the fitted ceiling and checked both fixtures and all contacts.
- `SM_Mansion_BasementAirHandler` and two Modular Airduct Rectangular 01 assets: placed a 150 cm floor unit beside the western wall, with 120 cm and 40 cm duct modules joined to the ceiling. Checked floor mounts, duct collision and the service aisle at scale 1.0.
- `Floor stand fire extinguisher beside machine room door`: installed the stocked model out of the walk lane. The initial floor-up trace missed the open underside. Measured the source stand at 5.22 cm, checked impact from above and verified its floor contact separately.
- Adjusted the two ceiling sources and compared standing-height captures with five installer photos. Dark corners and the drain lighting remain visible differences. Each completed step passed five Windows sessions. The final run reached all 14 test stops with 4,222 probes and zero gaps each time.

## Back basement service hall

- `SM_Mansion_B1_Foundation`: applied scanned porcelain to 35 m² of the service hall floor. The joint into the workshop is level.
- `SM_Mansion_BackServiceHallNorth` and `SM_Mansion_BackServiceHallSouth`: painted the two hall walls with a muted plaster instance on the original wall slots.
- `SM_Mansion_BackServiceHallCeiling`: applied matte plaster and checked the wall edges and both fixture contacts.
- `Back hall alarm housing` and `Back hall alarm lever`: mounted the native-scale Poly Haven station at the workshop door and checked the back contact and body collision. The hall is a through-route so the furniture item was skipped.
- Adjusted both fitted lamps. Compared player-height screenshots with five study photos and logged the darker west corner and simpler service-room trim. Each finished step passed five Windows runs. Final match checks reported 14 stops and zero gaps in 4,998 probes per run.

## Windows startup map

The editor and game startup fields in `Config/DefaultEngine.ini` now point to the current mansion landscape level. The previous settings are in `AI/backups/mansion-default-start/DefaultEngine.ini`. Compiled the Windows editor target and verified five independent game launches without a command-line override for the map. Each run logged the current mansion, the traversal mode and the real character. The refreshed walking suite started and ended at the real lobby and reached all 329 stops in all five runs.

[Default launch report](test_runs/mansion_windows_default_map.md) · [Walking route report](test_runs/mansion_basement_finishes_circulation.md) · [Epic default level guide](https://dev.epicgames.com/documentation/unreal-engine/changing-the-default-level-of-an-unreal-engine-project)

## Basement monitoring room fit-out

- `SM_Mansion_B1_Foundation`: applied the scanned tile to the 25 m² room boundary. The floor crosses the back-hall opening at the same height.
- `SM_Mansion_B1_ExteriorWall`: applied a room-specific plaster finish to 17.228 m² of the east face. The exported solid volume and installed bounds passed checks.
- `SM_Mansion_BasementSecurityRoomCeiling`: finished the visible ceiling in matte plaster and rechecked the edges and the two fixtures.
- `Monitoring room floor rack`: fitted the original 154.5 cm equipment cabinet at scale 1.0. Four supports and the equipment faces block game probes.
- `Monitoring desk` and `Monitoring desk chair`: fitted two approved Poly Haven pieces between the service openings. Corrected the first angle assertion to account for Unreal serialization and restarted the five checks. The original placements passed.
- `Monitoring desk flat-panel display`: fitted the original 54.5 cm-wide monitor from five real photo references. Four checks confirmed the stand sits within 2.6 mm of the desk, and the screen face is toward the chair.
- `M_MonitoringFluorescentDiffuser`: used the original Poly Haven emission map in the installed fixture lenses and aimed their matched light sources. The first run reused a material slot number as a lamp ID. Corrected the pairing. The second test tried to read editor metadata from a copied play asset. Verified the credits on the saved material and checked the actual source material path in game. All five final lighting checks passed.
- Compared both the room and the desktop display with their five photos. Logged the simpler cabinet hardware and the remaining grainy ceiling shadows. The final room runs recorded 14 stops and 3,993 probes each, with zero gaps.

## Basement maintenance workshop

- `SM_Mansion_B1_Foundation`: applied scanned concrete to 31.5 m² of the workshop and checked both doorway joints.
- `SM_Mansion_B1_ExteriorWall`: changed the 24.1116 m² north wall and the 13.7672 m² wall face behind the bench to the workshop paint. The exported solid volume and installed bounds passed checks.
- `SM_Mansion_MaintenanceWorkshopCeiling`: applied matte plaster with five checks of its joints and fixture contacts.
- `Workshop workbench metal_office_desk`: placed the full sourced worktop with six native drawers and two trays at scale 1.0. The first vertical leg trace started inside the furniture's closed footprint. Verified the scan geometry and separated the floor-support check from the side collision probe at each foot. Five renewed runs passed.
- `Native steel tool chest on the workbench`: imported the five checksum-verified 2K source files from Poly Haven, assembled its original pose as one static prop, and verified its upright scale, four worktop contacts and front collision.
- Adjusted two actual shadow-casting lights and reused the original provider lens texture. All five final runs reached 14 stops with 4,745 probes and zero gaps each. The photo comparison records the difference in cabinet density and daylight.
- Secure storage: finished 22.5 m² of floor and 32.7298 m² of painted wall. The same-angle review found six unpainted bevel faces. The finish now includes them with the existing geometry. Verified shelf and crate supports and reviewed new shots. Five final runs, 14 route stops and 3,769 probes each, zero sampled gaps.
- Pool hall: finished the full 72 m² existing floor, 10.3368 m² end wall and matte ceiling. Mounted cable_lightswitch beside the pool door. Turned six native strip fittings across the hall and removed local bright ceiling marks by pointing their lights down. Five final runs reached 14 points and passed 11,151 probes each.
- Service hall stair switch: initial probes hit the narrow lead area of an uncovered switch. A measured housing probe passed all five, but the render showed the open housing. Replaced that variant with the finished native switch face for this daily-use hall.
- Basement service hall: finished the 36 m² floor, 10.3368 m² end wall, shared doorway partition and matte ceiling. Fitted a covered switch beside the stair opening and set four ceiling fixtures across the hall at 4250 K. Each of five final runs reached 14 stops and passed 6,109 probes. Eye-height shots confirmed the stairs themselves need their own lighting pass.
- Staff room: the closed 244 × 52 × 68.01 cm cabinet fits against the rear wall at native size, facing the break table. Initial probe tolerance was 2 mm and caught offsets of 2.05–2.07 mm. Six measured contacts fit the project limit. The final tested route passed through both doors 5 times with 6,048 probes each.
- Guest powder room: the ceiling check found 20 missed skirting and backing probes because the old test line followed X0 while the real west wall ends at X10 cm. Refit the west baseboard onto that inside face and repeated five real runs. All 2,512 probes and 14 route points passed each time.
- Guest powder room window: a recessed metal frame overlaps the existing west reveal and holds one fitted pane. All 39 pane and reveal probes passed in all five runs. The existing wall and visitor route remain in place.
- Guest powder room: installed ceiling paint, refitted the buried west baseboard, reused five original washroom fixtures, fitted the recessed window and aimed the ceiling light at the basin. Final five runs each passed 2,561 probes and 12 route points. Same-angle comparison shows warmer light and simpler joinery than the references.
- Coat room basket: the editor check did not find the cupboard top even though the real floor contacts passed. Placed the basket at the measured 68.014 cm top and added a four-point support check in actual play.
- Coat room: finished the matte ceiling, fitted the shoe cupboard and original-scale folding seat, set the woven basket on the tested cupboard top, and aimed the light over the seat. Five final runs, 2,536 probes and 10 route points each, zero sampled gaps.
- Library south wall: revised the old 4 m opening into two 200 × 220 cm openings separated by a 40 cm pier, using the existing 35 cm wall and upper slab overlap. Fitted two native 212 × 39 × 230 cm Poly Haven window assemblies without resizing. Five runs each sampled 9,529 contacts and reached all 14 route points.
- Library angled view showed narrow, bright frame edges after the initial 200 cm opening fit despite passing the first collision samples. Fitted the jambs at 190 cm, with shallow mitered oak casings, then checked directly and at an angle. The before and after views show the seam covered. Final glazing tests passed five times with 9,712 probes and 15 route points each.
- Library: fitted two provider window assemblies and the original oak casings, set three timber shelves, two chairs and a table, installed three verified book groups, and balanced four lights. Corrected the initial table test that used chair foot locations. Five final tests each passed 9,724 probes and 15 route points.
- Media comparison found the equipment wall too dark and missing a reachable theater rack. Queued those two repairs before the final comparison.
- Basement media room: reused the 154.5 cm equipment rack at original scale beside the native shelf. Verified four feet, module faces and aisle access. Reaimed two 4350 K strips and recaptured the same views. Each of the five final runs passed 4,651 probes and ten route points.
- Staff bathroom comparison: photographed the working room at standing height and compared its five study photos. All five sessions reached 14 route stops and recorded 3,548 probes, zero sampled gaps. The game uses the compact wall basin. Its mirror and lower-corner lighting remain simpler than the reference interiors.
- Linen store comparison passed five walks but showed the shelves and far corner underlit. Deferred the comparison and queued a lighting repair. The old same-angle shots are preserved.
- Linen store: shifted and reaimed the two native strip fixtures, 4550 lm at 4300 K, so both storage faces and the floor could be read at eye height. Five lighting runs and five final review runs each passed 4,649 probes and 10 route stops with zero sampled gaps.
- Front hall floor uses a quieter 1.5 m Marble 01 material on the existing slab. The largest measured forecourt contact step is 1.29 mm. All five runs reached 15 waypoints and passed 509 probes. Standing views found an open facade band above the front doors, so that closure is the next task.
- Front hall: the open band above the entrance facade was visible at standing height. Extended SM_Mansion_FrontHallSouth as one continuous fitted wall into the rooflight curb. The original door and window openings and west and east joints stay in place. All five runs passed 854 probes and 15 waypoints. Same-angle images show the sky opening closed.
- Front hall wall check: nine probes first intersected the overlapping native window trim 5 cm above its rough opening. Separated the bare wall traces from 72 full opening and frame traces. The first receipt is retained.
- Front hall wall and finish: calmer White Plaster 02 across the west, east and entrance walls, with the neighboring gallery finish kept on the shared wall. Verified 1,735 probes and 15 waypoints in each of five sessions. Matte White Plaster 02 now coats the underside of the existing 25 cm bridge. Each of five soffit runs passed 2,391 probes and all 15 waypoints; the stair opening stays clear.
- Front hall lights: first ceiling mesh sweep hit the underside of a fitted lamp at X1387 Y917. Kept the physical lamp and excluded it from the structural check only. The separate fixture support test still traces directly into the soffit or rooflight rib.
- Front hall lighting: four native fixtures mounted to the bridge underside and the central skylight rib. Each of five passes checked all four mounts and reached 15 waypoints. The first lit views showed the cabinet back facing out. Queued a separate orientation repair and retained the before image.
- Front hall cabinet: changed the native placement yaw from 90 to -90 so the slatted doors face and are reachable from the hall. Verified support at all six feet and added two direct probes to the door fronts. Five sessions each passed all 2,413 probes and 15 walk points.
- Front hall lighting review: four 4550 K sources kept the entrance and stair readable. The lit view exposed a thin line at the west partition. Ten 379.5 cm-height traces hit the dressing wall 2 cm behind the finish face. The wall behind is solid. Queued a flush join repair before the final room comparison.
- Front hall west partition: raised the original solid wall top from Z379 to Z380 cm and kept the shared edge flush. No extra mesh was added. All five runs passed 2,538 probes and 25 route points including both crossings of the study threshold. At sampled heights the wall face stays flush.
- Finished front hall fitout comparison: five real house photos, original and final standing-height views, and the ranked differences. Windows test sessions reached 25 waypoints and passed 2,538 probes each, with zero sampled gaps. Exterior planting and a finer stair finish remain in later work.
- Stair light first pass: all three fixture mounts and the 11-step return route passed five times. The view from the basement hall still showed the lower treads in deep shadow. Moved the first fixture closer to the lower flight and re-aimed and retested it.
- Basement stair lighting: three native 4250 K fixtures fit the landing underside and stair walls. Re-aimed the lower light so the first tread is visible from the service hall. All five final runs passed 51 probes and 11 stair points, including the 110 cm frame and 18 treads.
- Guest gallery floor: the initial test tried to use an editor-only metadata call during play. Provenance is now checked before installation and against the approved package and material parent in play. The failed receipt is retained.
- Gallery floor: matched its subdued native-scale Marble 01 finish to the front hall while keeping the existing 25 cm slab. Five sessions each reached 17 waypoints along the east and west runs and passed 1,044 probes. The five sampled parts of the shared floor joint are level to the recorded precision.
- Guest glazing: first check expected baseboards before their scheduled finish step. The window and wall check now includes baseboards when present, and still checks them during the dedicated wall step. Retained the first receipt.
- Guest bedroom glazing: the first passing fit still showed small areas of the native frame pressing through the oak trim in the standing image. Shifted the original mitered casings 1.35 cm toward the room, retaining 1.05 cm of contact overlap at the back. Added direct casing probes and reran the Windows checks.
- Guest bedroom glazing: the trim shift passed 8,557 probes but left tiny visible points beyond the casework. Recessed each full-width provider window 2.6 cm so the complete mesh sits behind the finish face. The same casing, openings and routes stay in place. Added a face-depth check before repeating all five runs.
- Guest bedroom windows: two original 212 × 39 × 230 cm Poly Haven assemblies fit the two 190 × 220 cm rough openings. Kept the 35 cm exterior wall and 50 cm pier. Reused the library oak casings and recessed the windows behind the plaster face. Each of five final sessions passed 8,557 probes and 14 route points. Standing images show the trim no longer has frame edges poking out.
- Guest bedroom baseboard: the first check found it crossing the entry casing at X505. Cut the baseboard back to the measured 6 cm casing margin so they meet. Preserved the first receipt and restarted the five checks.
- Guest bedroom walls: fitted native-scale oak skirting to the floor and existing plaster, including the actual X10 cm west wall face and the 6 cm entry-casing margin. Final wall fitting passed 8,902 probes and 14 waypoints in each of five sessions.
- Guest bedroom ceiling: matched the matte White Plaster 02 treatment on the existing slab underside. Five passes each confirmed the ceiling contacts, fitted windows, baseboards and all 14 room waypoints. The room photo review prioritizes a low upholstered double bed with clear bath and dressing routes.
- Guest bedroom double bed: original 160 × 200 cm mattress, raised oak frame, upholstered split headboard and draped duvet at scale 1.0. Each of five Windows sessions passed 8,913 probes and an 18-point walk reaching the bath and dressing room. The measured legs touch the same oak floor slab.
- Guest bedside table: measured the original Poly Haven model at 55 × 45 × 55.067 cm and preserved the native scale. The closed notebook sits on the measured tabletop. Five runs checked four table feet and four notebook support points and reached 18 waypoints.
- Guest pillows: the first source-size check measured the corners of two rotated bounding boxes, overcounting empty space around the fabric. Used the original mesh vertices for this native assembly and retained both file hashes and the 94.006 × 45.187 × 45.016 cm measured source size.
- Guest pillows: fitted the native two-piece Poly Haven assembly at the head of the bed. The verified source sizes and 2K textures were preserved. The support check found 54 and 50 sampled contacts against the duvet. Each of five runs passed 9,302 probes and 18 route points.
- Guest bedroom lighting: set the two native lamps to 4700 lm and 4350 K, aimed separately over the center walk and the bed. Each of five runs retained the 18-point route including both adjoining rooms and passed 9,302 probes.
- Guest bedroom final comparison: saved five paid-free source study photos beside the original and final standing views. Each of five final Windows runs passed 9,302 probes, zero sampled gaps, and reached 18 points including both adjoining rooms. The exterior view and limited wall joinery remain visible differences.
- Guest bath floor: installed a quieter tile finish on the existing 24 m² slab. Five sessions checked 4,185 sample points and 14 walk points from the bedroom, with no sampled gaps.
- Guest bath windows: first install resolved a material directory when loading the existing powder-room mesh. Used its verified Anterooms/PowderRoom mesh path and retained the initial log.

- Guest bath glazing: reshaped the existing north wall to two 80 × 80 cm openings and reused the original powder window assembly at scale 1.0. Patched no space outside the intended openings. Five runs passed 4,263 traces and 14 walking points.
- Guest bath floor, walls and ceiling: applied native tile to the slab, fitted trim to the existing plaster and door frame and finished the underside of the floor above with matte plaster. Installed original wall-mounted basin, mirror and toilet reused from the staff bath.
- Guest bath shower at X390 Y2480: the floor shoe and wall channel initially crossed the skirting. Cut a 3.8 cm notch and changed the trim to the quieter Marble 01 scan. The first contact probe began inside the channel, so moved its origin into the room and kept the paired check for solid wall behind it. Retained both first receipts. Five corrected runs each passed 4,487 traces and 13 route points.
- Guest bath: fitted wall-mounted soap and paper holders and aimed two 4250 K native lamp assemblies separately at the basin and shower. Saved before/after views and the ranked comparison. Five final runs each passed 4,491 traces and 13 stops, with zero sampled gaps. The dressing room is the next active room.

- Guest dressing room: fitted oak flooring and timber baseboards to the existing slabs and painted walls. Plaster covers the ceiling underside. Each of the three separate finish steps passed five Windows walks.
- Guest dressing room furniture: reused the native Poly Haven 244 cm slatted cupboard and 155.6 cm open shelves. Verified six cupboard feet, four shelf feet and both door faces. The first empty-room route tried to walk through the occupied east wall edge. Preserved that receipt and tested the actual open aisle and both furniture fronts. All five correct passes reached the 15 stops.
- Guest dressing room: two original folded linen stacks sit on different shelf levels. Two 4225 K fixtures illuminate both storage faces. The final comparison uses five real study photos and before/after views at 165 cm. All five final passes recorded 4,418 traces and 15 route points.
- Checklist: four old individual window labels duplicated the tested powder room, library, guest bedroom and guest bath window steps. Marked those duplicate labels skipped without adding completions. The two living room window items remain separate and are tested after each install.

- Living room window 8: re-cut the north wall at X865–1055 cm and fitted the native window with the existing oak casing. The first structural trace hit the installed glass in the intended opening. Split the rough-opening trace and the 149 checks of the full fitted assembly. The first receipt is retained. Five corrected runs each passed 12,582 probes and 14 walking points.
- Living room window 9: re-cut the adjoining north opening at X1390–1580 cm. Fitted the second window independently and tested both fitted assemblies. The center terrace opening stayed as planned. Five runs each passed 12,731 probes and 14 walking points.
- Living room ceiling and vase: the matte plaster covers the ceiling underside, and the native 34.2 cm ceramic vase sits on the existing table. Recorded its publisher file checksums and actual dimensions. The five vase runs passed 12,735 probes and 14 walking points.

- Living room lights: the first aimed setup showed both window frames and underlit the far chair. Moved the second seating fixture to X1240 Y1940 and turned it toward the far chair. Kept the first view, reran all five tests and checked both seating and glazing views.
- Living room comparison: five final routes passed 12,735 checks and 14 route stops. Recorded the remaining terrace frame and sofa work as separate small steps. The wet wall finish, vanity, mirror and hanging rail are also queued from the guest room comparisons.

- Dining room wall and ceiling: fitted the timber trim clear of the openings and put matte plaster on the existing ceiling underside. Checked the two real supports and 16 walking stops in five sessions for each finish.
- Dining room furniture: original 290 × 104 × 76 cm oak table with joined trestles and floor pads, plus six native Poly Haven chairs. The first passing fit left a narrow space behind the west row, so shifted the assembly 45 cm toward the center and walked the new aisle. The revised setup passed 11,744 checks and 25 stops in five new sessions, including the living room and show kitchen links. The chairs clear both supports.
- Dining room tabletop and lights: native-size Wooden Bowl 02 leaves the serving surface usable. The main fixture is centered over the table with two more at the door approaches. Each of five final checks passed 11,748 probes and 25 walking points. Saved the old and new views beside the five study photos.

- Show kitchen finishes: oak floor, fitted wall trim and matte plaster ceiling. Five separate checks per step reached 14 walking points and found zero sampled gaps.
- Show kitchen windows: changed the first wide opening to two 190 × 220 cm recesses with a 50 cm pier. Fit the smaller opening to one matching native frame in its own step. Checked the angles and the nearby wall corner. All five runs for each step passed. The third window step ran 8,786 probes.
- Show kitchen island: fitted a 252 × 111 cm rounded stone worktop, 19 cm inset plinth and two native cabinet banks at X2410 Y2570. An initial single-point probe touched the bevel of a foot. The revised 3 × 3 sample group measured a largest foot clearance of 0.106 cm. Five corrected runs passed 8,922 probes and 17 walking stops.
- Show kitchen: fitted the native cutting board and three 4500 K fixtures. Five final runs passed 8,926 probes and reached the pantry and dining room. The wall counter with its sink, and the cooking appliances, are separate remaining checklist items.

### Upstairs Suite A bedroom

- Fitted the west window to a 190 × 220 cm opening and kept the 35 cm wall. Reused the native window assembly and the original oak reveal. The high bathroom window uses the existing 80 × 80 cm privacy assembly.
- Used 42 m² of oak finishes across the three original slabs. The floor joint checks covered all three parts. The first trim audit expected only the study slab and reported 37 contacts on two other valid slabs. Fixed the support ledger and verified the measured heights with all three accounted for. Five corrected tests each passed 5,951 probes.
- Fitted the original bed at X480 Y655 Z380 and the native bedside table at X537 Y787 Z380. Added the notebook and two native pillows with muted scanned linen. The pillow test still measures each pillow against the duvet.
- Four native lamps use 4,450 K and light the bed and approach walks separately. The first comparison test stopped at startup because the new shared bed list read a tag before it was defined. Corrected the order and retained the startup log. All five final passes reached 20 stops and passed 6,351 probes with zero sampled gaps.
- The real-photo comparison shows the need for a blind and more bedside light. Both are recorded in the live checklist.

- Suite A bathroom uses 9 m² of original-scale tile on the continuous study slab, fitted stone skirting, existing full-size basin, toilet, mirror, shower screen and drain, and two 4350 K fixtures. The first test of the new fixtures tried to walk through the toilet at X70 Y78. Kept the fixture and the failed receipt, then checked the clear route to the basin, shower, and back through the bedroom.
- Suite A bathroom comparison passed 2,382 probes and 18 stops in each of five runs, with zero sampled gaps. The five real photos show a more distinct tiled wet wall, useful reflection, and enclosed storage under the basin. Added those as three separate fits.

- Suite A dressing room uses 9 m² of oak on the original slab, fitted skirting, the 244 cm native cupboard, 155.6 cm open shelf, and two folded linen stacks. Foot and shelf support checks passed. The clear aisle is 171.42 cm. Two 4250 K lamps show both storage faces. The final five walks each reached all 12 stops and passed 2,354 probes without a sampled gap.
- Dressing room reference review found a missing clothes rail. No native clothes rail was listed in the local manifest or Launcher cache. Reviewed the free Fab closet and two Sketchfab CC BY racks with no source dimensions confirmed. The fitted rail remains pending.

### Upstairs Suite B bedroom

- Recessed the native 212 cm glazing assembly behind the 190 × 220 cm south reveal. The casing, full opening and nearby walls passed five checks each at 6,451 probes.
- Fitted native oak across the 50 m² deck and cut the skirting around the three door frames. Put the double bed at X1980 Y445 and the side table at X2037 Y560, both at Z380. The first table test used Suite A bounds. Measured open space around the Suite B placement and retained the failed result before running five corrected passes.
- The fitted linen pillows and four 4400 K fixtures passed support and clearance checks. All five final sessions each reached 25 stops and passed 7,152 probes with zero sampled gaps. The photos show an empty window end, so the next furniture pass will fit a reading group there.

- Suite A shower now has 5.823 m² of native-scale tile on the existing two solid walls. The source walls retained their volume, thickness, collision and original plaster faces. All five Windows runs passed 2,462 probes and 18 stops. The before and after use the same camera position.

- Suite B bathroom uses 12 m² of tile on the original library slab, the fitted 80 × 80 cm privacy window and fitted stone trim. The original room keeps its basin, shower, toilet, accessories and separate light at each end. The first window check found a fixture tag shared with the basement bath. Gave every bath its own group and confirmed the basement fixtures stayed in place.
- The first shower walk reached the screen before its turn. Moved the route point through the open aisle at X2216 and kept both the screen and the old receipt. The five final walks each reached 19 stops and passed 2,783 probes with zero sampled gaps. The comparison found a remaining shower wall finish.

- Suite B dressing room now has an 18 m² oak finish, fitted skirting, two original-size storage units and two folded linen stacks. The 171.42 cm aisle stays clear. Five final sessions reached all 15 walk stops and passed 3,567 probes without a sampled gap. The reference comparison keeps taller hanging storage for the wardrobe pass.

- Suite B uses two native Poly Haven Modern Arm Chair 01 seats and the existing Modern Coffee Table 01 between them. The group leaves the window access and both side doors open. Five sessions each passed 7,176 probes and 27 stops. Both chair approaches were walked.

- Applied native-scale tile to the shower faces of SM_Mansion_SuiteBBathEast and SM_Mansion_SuiteBBathNorth. Reused the solid walls and measured their volume before and after cutting the material surfaces. Five runs passed 2,855 probes and 19 walk stops. The dry side and the dressing room side keep their plaster.

### Upstairs Suite C bedroom

- The two south windows fit 190 by 220 cm openings with a 50 cm pier. The 80 m² oak finish uses the original garage deck and stays flush at all three doors.
- Fitted the bed, native bedside table and notebook, and two linen pillows. Four 4400 K fittings light the walking route. The standing photo comparison calls out a dark bed corner, the open window end and the sparse planting outside.
- After the last fitting, all five Windows walks reached 23 stops and passed 9,577 probes with zero sampled gaps. [Comparison](references/mansion-suite-c-bedroom/compare_02.jpg)

- Suite C bathroom has an 80 × 80 cm east window, 20 m² of native-scale tile, supported basin, toilet and mirror, and a glass divider over the level floor. Fitted tile directly onto both solid shower walls. The checked tile area is 6.29 m². All five final sessions reached 19 stops and passed 3,824 probes with no sampled gaps. [Comparison](references/mansion-suite-c-bath/compare_02.jpg)

- Suite C dressing adds 20 m² of continuous oak, fitted trim, the native low cupboard and shelves, two linen stacks and two aimed lamps. The aisle measures 281.42 cm. Five final walks reached 13 stops and passed 3,684 probes with no sampled gaps. [Comparison](references/mansion-suite-c-dressing/compare_02.jpg)

- The 112.6 cm Suite A clothes rail fits at X450 Y0 Z554. Both brackets contact the solid wall and their screws, rail and caps retain geometry and collision. Five Windows runs passed 2,367 probes and reached 12 walk points with no sampled gaps. [Rail comparison](references/mansion-suite-a-dressing/compare_03.jpg)

### Upstairs Suite D
- The bedroom has paired native west glazing, 79 m² of oak, fitted skirting, the bed and two linen pillows, a side table and notebook, and four aimed lights. Each of five walks reached 19 points and cleared 9,437 probes without a sampled gap. [Bedroom comparison](references/mansion-suite-d-bedroom/compare_02.jpg)

- Suite D bathroom uses 35 m² of tile and a flush bedroom threshold. The north privacy window closes its measured opening, and 7.43 m² of tile covers the two original shower walls. The basin, screen, drain, accessories and three lights all passed supporting contact checks. The five final walks each passed 5,262 probes and reached all 19 stops. [Bathroom comparison](references/mansion-suite-d-bath/compare_02.jpg)

- Suite D dressing uses 35 m² of oak, native shelves, closed cupboard, folded linen and three supported lamps. The storage leaves a 371.42 cm aisle. Five final sessions passed all 14 stops and 5,130 probes. [Dressing comparison](references/mansion-suite-d-dressing/compare_02.jpg)

### Main upstairs suite
- Fitted the two native north windows, 89.4 m² of oak, trim, bed, side table and notebook, pillows and six lights beside the 130 cm doorway. Final Windows checks each reached 25 stops and passed 10,647 probes without a sampled gap. [Bedroom comparison](references/mansion-master-bedroom/compare_02.jpg)

- The main bath has 20.7 m² of tile across the original dining deck, a supported glass shower with a linear drain, the basin, toilet and mirror, and separate lights at each end. Five Windows sessions passed 3,953 probes and 18 stops. The photo check highlights the remaining shower wall tile and fitted vanity. [Bathroom comparison](references/mansion-master-bath/compare_02.jpg)

- The main dressing room has 24 m² of oak on the original dining and kitchen decks. Native shelves, a closed cupboard and two linen stacks retain a 166.42 cm aisle. Five final walks reached both storage units and cleared 4,443 probes and all 16 stops. [Dressing comparison](references/mansion-master-dressing/compare_02.jpg)

- The main shower has 6.44 m² of tile on the east and north faces of the existing solid walls. The east face belongs to SM_Mansion_UpperWalls. The source check confirmed the shared mesh volume and bounds stayed the same. Five new sessions passed 4,041 probes and reached all 18 stops. [Before and after](references/mansion-master-bath/compare_03.jpg)

### Ground service rooms
- Garage: retained the slab and added sealed concrete, fitted trim, a west-bay Poly Haven Covered Car and a native tool cart. The first wall check found the older plaster slot on the shared pieces. The wall finish now covers the whole checked group. Retained the first failure and all corrected checks.
- The car source dimensions and license matched its saved asset path. The four original tire meshes align to within 0.09 cm at source scale. The first runtime check used metadata from the live actor. It now compares its exact saved asset path with the project’s source list. The first deep tire probe hit the terrain below the slab. Tire probes now read the car separately and a separate ray verifies the slab beneath each contact. Recorded wheel collision offsets are −0.216 to −1.759 cm relative to the finished slab. The tool cart offsets are +0.456 to +0.809 cm. All are within the established −2/+1 cm contact allowance. Five final walks reached 19 stops and passed 12,277 probes. [Garage comparison](references/mansion-garage/compare_02.jpg)

- Mudroom: fitted washable tile, trim, reuse of the native bench and two pairs of native boots. The first skirting test at X3405 met the frame at the south door. Extended both cutouts around their original 100 cm door frames. The first bench test sampled the wide part of each curved support. The corrected test measures the foot at the center, then verifies both the floor and seat contact. All five final walks reached 14 stops and passed 4,797 probes. [Mudroom comparison](references/mansion-staff-mudroom/compare_02.jpg)

- Garage lighting follow-up: retained nine fixtures and their positions, set them to 4,650 lumens at 4,500 K with a 650 cm reach, and fitted the existing Poly Haven-based diffuser. The same-angle views show the car cover and tool cart more clearly. Five Windows walks each passed 12,277 probes and reached 19 stops. [Before and after](references/mansion-garage/compare_03.jpg)

- The main pantry has level tile at both kitchen thresholds, wall trim, two native open shelves, two sets of shelf-supported staples and aimed ceiling strips. Five final Windows walks each reached 17 stops and passed 4,011 probes. [Pantry comparison](references/mansion-main-pantry/compare_02.jpg)

- The utility room has new tile and trim, two native shelves, a crate on each bottom shelf and aimed ceiling strips. Placed the crates at the measured board height and checked four support points per crate in the game. Five final walks each reached 12 stops and passed 3,994 probes. [Utility comparison](references/mansion-service-utility/compare_02.jpg)

### 65% Windows checkpoint

- Closed the checklist at 1,451 of 2,230 steps. The saved mansion passed five runs in each of 47 room and area checks, plus five full estate walks with 329 stops each, five stair and Shift-to-run checks, and five Windows startups.
- Updated the stair audit to expect the four retained upstairs windows after the lounge and laundry began sharing a solid wall. The seam checks remained active. The corrected stair audit passed all five walks.
- Opened Faultline at 1920 × 1080 and confirmed the visible window, mansion map and walking player character. [Checkpoint checks](test_runs/mansion_milestone_65_regression.md)

### Map work after the 65% checkpoint

- Mudroom, staff lockers and utility windows. Fit the same original-size Poly Haven assembly behind three 190 × 220 cm east reveals. Kept the 35 cm wall thickness. Measured the casing, glass, sill and backing, and watched the new eye-height views. Five walks per window found no sampled gaps. The mudroom uses marble skirting around its bench and both 100 cm frames. Its five tests each reached 14 walk stops. [Mudroom window](references/mansion-staff-mudroom/glazing_window.png) · [Locker window](references/mansion-staff-lockers/glazing_window.png) · [Utility window](references/mansion-service-utility/glazing_window.png)
- Staff corridor. Tiled the continuous path, added matte plaster on the staff-side wall runs and fitted the native cable switch near the mudroom. Left the walking lane clear for the stairs, garage and service exit. The first wall test looked for a full baseboard where the open stair uses a solid guard. Corrected the audit to verify the selected finish and continue checking the actual wall and door joins. All five final runs reached 17 stops and passed 6,102 probes. [Comparison](references/mansion-staff-corridor/compare_02.jpg)
- Staff kitchen, locker room, upstairs service gallery and laundry. Finished the floors and verified the door thresholds and slab joins. Each step passed five Windows sessions. A checklist update stopped the queue once because PowerShell joined two upcoming step names into one. Corrected the list handling and finished the pending floor checks.
- Staff lockers. Cut trim around three frames after a first test found the south frame casing at X3405. Placed the native closed cabinet and wicker basket with the cabinet on the north wall, facing the walking lane. The final route reached the mudroom, staff kitchen and utility thresholds. [Trim checks](test_runs/mansion_room_lockers_finishwall.md) · [Storage checks](test_runs/mansion_room_lockers_primarything.md) · [Basket checks](test_runs/mansion_room_lockers_smallthings.md)
- Wine cellar. Compared an eye-height view with five real cellars. Five checks each reached 11 stops with no sampled gaps. The review found the far corner and tasting table are too dark. [Cellar reference sheet](references/mansion-wine-cellar/compare_02.jpg)

### First mission route markers and service kitchen

- Placed E1 in the front hall, E2 on the staff entrance landing, E3 at the drain mouth, X1 on the helipad and X5 at the culvert apron. Each has an 84 × 180 cm clear standing space and five separate Windows play sessions walking to or from its supported floor. Stable labels go on the saved map. The markers reserve routes for future mission logic. The front-marker test first found the editor reading the terrain 2.03 cm below the hall slab. It now uses known floor heights and checks actual support in the game. The deep exit uses the same check because the editor could not trace the apron floor. [Front](test_runs/mansion_marker_enter_front.md) · [Service](test_runs/mansion_marker_enter_service.md) · [Drain entry](test_runs/mansion_marker_enter_drain.md) · [Helipad](test_runs/mansion_marker_exit_pad.md) · [Drain exit](test_runs/mansion_marker_exit_drain.md)
- Guest shower. Added 9.679 m² of existing Poly Haven tile to two faces of the watertight walls. Kept the privacy window cutout and unchanged wall volume. All five sessions reached 13 stops and passed 4,633 probes. [View from the shower](references/mansion-guest-bath/wetwall_shower.png)
- Staff kitchen. Trim ends where the shared stair guard has no backing. Set the 50.26 × 64.76 × 85.87 cm native electric stove between two doorways. Its four contact readings were 0.0 cm. The existing lower switch attaches to the north wall. Five final walks reached 15 stops and passed 4,821 probes. The standing screenshot exposed a thin visible seam on the north wall at X2800 cm, which needs a separate flush wall fitting. [Comparison](references/mansion-staff-kitchen/compare_02.jpg)
- Cellar. Added three aimed 4000 K lights from the existing fixtures and checked their ceiling mounts and aisle. The far corner, shelf and tasting table are visible in the revised views. Five runs passed 5,267 probes and 11 stops each. [Cellar comparison](references/mansion-wine-cellar/compare_03.jpg)

### Stair enclosure, cupboards and roof equipment

- The grand stair and family landing passed five fresh Windows walks. Each reached 40 stops and passed 6,583 checks. The audit checks the bridge rim, wall faces, two east-side corners, and the ceiling just below the roof. The first ceiling probes began inside the ceiling material. Moved the origin down to Z675 and confirmed the visible ceiling underside at Z680. Kept the west side open over the entrance hall behind its existing guard. [Stair checks](test_runs/upper_grand_atrium.md)
- Housekeeping now has an oak floor, finished ceiling, fitted perimeter trim, two native shelves, two shelf-supported crates and two ceiling fittings. The first ceiling check still expected the original floor finish. Corrected it to verify the new oak floor. Five final sessions passed 3,177 checks and reached 10 stops. The trim check was run separately after the first comparison. [Room comparison](references/mansion-housekeeping/compare_02.jpg) · [Final trim](references/mansion-housekeeping/finishwall_interior.png)
- Reworked the shared staff kitchen wall ends at X2800 to meet flush. The same camera showed the line was gone. Five tests each checked 4,877 points and walked 15 stops. [Before](references/mansion-staff-kitchen/match_interior.png) · [After](references/mansion-staff-kitchen/joinwall_interior.png)
- The guest bathroom and Suite A now have fitted oak cabinets below their original bowls. Each top has one continuous stone surface with a hidden waste bore. Both original mount points were retained. Five runs checked each cabinet, including both wall brackets and the continuous stone around the bowl. The mirror reflection still needs work. [Guest bath](references/mansion-guest-bath/vanitytop_fittings.png) · [Suite A bathroom](references/mansion-suite-a-bath/vanitytop_fittings.png)
- Fitted native alarm pull stations on the ground floor, upstairs and inside the roof machine room. The basement station was already in place, and its last five runs checked both the housing and lever. In the roof room, moved the station from Y1310 to the actual inner wall face at Y1320 and restarted the five tests. [Roof alarm checks](test_runs/mansion_room_plant_r_alarm.md)
- The roof machine room uses washable walls, sealed concrete, a matte ceiling and a service cabinet at X3515, Y1620. The cabinet stands on a fitted 10 cm concrete plinth. The original-size 120 cm Poly Haven duct rises to the ceiling. The two doors remain on the tested center passage. The fire extinguisher was moved 10 cm toward the south wall after its first test found it crossed the planned equipment line. [Equipment checks](test_runs/mansion_room_plant_r_primarything.md)

### Dressing room and service-gallery joins

- The north patio beam crossed the top of the original master dressing window opening. Lowered the opening 25 cm, keeping the native 212 × 230 cm frame, wall support and collision. Five saved-level checks passed. The view looks out under the covered patio.
- The reopened staff-kitchen wall seam exposed two lower wall caps at the exact height of the walking surface above. Recessed the tops of `SM_Mansion_StaffKitchenNorth` and `SM_Mansion_ShowKitchenSouth` to Z379 cm inside the slabs. Their downstairs joins stay closed. The service gallery and laundry passed five actual Windows checks each.
- The gallery and laundry use the same tile on the shared upstairs decking. The staff kitchen and lockers still keep their own finishes below. The first failed checks remain beside the passing reports.


### Family terrace, laundry and upper halls

- Converted the north lounge window into a 180 cm rough opening using the fitted native Poly Haven jambs. The player gets 170 cm of clear width. The original slab stays at Z380 cm across the threshold. The north terrace edge has a seated 105 cm parapet, and two fixtures support the shaded walkway. Five runs checked 581 probes and 12 route stops per run, with zero detected gaps. The north landscape is visible but still needs planting. [Terrace comparison](references/mansion-family-terrace-support/compare_03.jpg)
- The washer comparison exposed a leftover oak strip in the laundry. Applied one washable tile across 22 m² of three existing structural slabs without changing their volume. The washer and wicker basket stay at full source size. Five final runs checked 4,230 probes and 11 walking stops. [Laundry comparison](references/mansion-family-laundry/compare_02.jpg)
- Adjusted the guest dressing rail to the solid back wall. Widened the openings in the safe room, vestibule and upstairs service hall baseboards around their measured existing frames and wall returns. Fitted small light switches to the two upper halls and left their walking strips free of furniture. [Service gallery](references/mansion-upper-service-gallery/compare_02.jpg) · [Bedroom hall](references/mansion-upper-service-hall/compare_02.jpg) · [Vestibule](references/mansion-controlled-vestibule/compare_02.jpg)


### Visitor court and wider guard booth

- The driveway, visitor court and parking each have five real photo references and a standing view. The court pots retain their original size. The first test snagged on the east pot along the same access route. Moved both pots to 70 cm from the front wall and kept the original test path. Five final runs found no gaps and reached every court stop. [Visitor court comparison](references/mansion-visitor-court/compare_02.jpg)
- The original kiosk source has only 80 cm between jambs. The larger licensed booth fits east of the curb and has 119.94 cm of measured clearance without rescaling. The original inset floor was 17.31 cm below the threshold, so fitted a solid scan-finished slab level with the threshold. The door is held open. Five final runs checked 307 probes and 11 walking stops per run. [Booth comparison](references/mansion-guard/compare_02.jpg)


- Front wall and roof joints. Recessed twelve slab faces 2 cm after detecting overlap with the front walls and parapets. Preserved slab elevations, collision and materials. Five play sessions checked 18,960 sections each with zero remaining slab overlaps and no previously covered section absent. [Runs and same-angle screenshots](test_runs/mansion_facade_joins.md)

- Garden stairs. Installed a 150 cm stone stair with 22 rises of 17.64 cm, supported steel stringers, 105 cm guards and a continuous walking surface. Moved the kitchen wall cap 1 cm below the terrace deck after traces found overlapping faces. The outdoor view caught two pairs of steel posts short of their beams, so fitted the posts to the actual underside. Opened the terrace edge after supporting it and checking the rails. The final five passes reached 35 stops from lounge to lawn and back, with 230 collision and joint probes each. [Views and real photos](references/mansion-garden-stair/compare_02.jpg) [Windows checks](test_runs/mansion_room_y_steps_walk.md)

- Landscape proof. Five tests each checked 254,016 ground positions, 7,056 component seams and 34,272 eye rays with zero holes and zero below-horizon voids. Separate runs verified 1,501 support points on twelve paving pieces and the planted shade trees. [Grid runs](test_runs/mansion_room_y_accents_edge.md) [Paving runs](test_runs/mansion_room_y_accents_finishfloor.md) [Ground comparison](references/mansion-landscape/style_compare_02.jpg)
- North lawn and nearby homes. Three trees keep the center of the lawn clear. Two native-size hillside homes now give that view a background, each on a buried footing. The first import returned fewer triangles than the source. The final checks verified the six materials, unscaled dimensions and ground support instead of assuming the editor triangle count matches the source. [Lawn comparison](references/mansion-north-lawn/compare_02.jpg) [Hillside comparison](references/mansion-nearby-homes/compare_02.jpg)
- Estate boundary. Shortened the wall runs on steep sections after an eastern section exceeded the planned grade. Checked seven wall runs, their four joined corners and four intentional openings in five separate game sessions. [Windows tests](test_runs/mansion_room_y_wall_primarything.md) [Comparison](references/mansion-boundary-wall/compare_02.jpg)
- Service road and garden terrace. Fitted the full road to the garage apron and kept the entry joints under 3 cm. Moved the terrace crossing beneath the high part of the new stair after a player capsule caught against the lower edge. Final five passes reached both ends. [Road comparison](references/mansion-staff-road/compare_02.jpg) [Terrace comparison](references/mansion-garden-terrace/compare_02.jpg)

## Windows map closing work

| Actor or area | Problem | Measured repair |
|---|---|---|
| Front façade, twelve slab meshes | Coplanar exterior faces flickered. | Recessed the slab faces by 2 cm and kept their collision heights. Five runs with 18,960 slices apiece found no remaining coplanar slab hits. |
| Lift shaft and roof hatch | A beam and the old continuous ground blocked climbing. | Trimmed the beam at the shaft, cut only the enclosed shaft mask, installed native rungs, and checked the guarded landings and jump release. |
| Pool shell | Vertical tile stretched. | Used meter-scale mesh coordinates for the lower basin and its walls. |
| Pool house | The interior disappeared into shadow and needed a place for towels. | Three fitted lamps and a bench supported by its native steel feet on the slab. |
| Living room terrace | Bare opening exposed the wall end. | Fitted native frame sections without rescaling. Five passes measured a 230 cm clear span and walked through it in both directions. |
| Show kitchen | Substantial parts of the kitchen were empty. | Fitted a cooker and sink run to the west wall, verified support, and walked around the island. |
| Family gallery | The sideboard had no everyday item. | Set a Poly Haven notebook onto the top and walked past it. |
| Four power disconnects | The service locations had only plan marks. | Mounted native switches on the measured walls. Contact and approach passed five times per floor. |
| Storm-drain apron and paved path | The earlier audit expected bare Landscape where fitted slabs now provide the surface. | Checked the existing designed apron footprint, measured underlying ground contact, and verified the separate paved footpath. |
| Closed basement lightwell | Proposed opening sits under the supported kitchen slab, without a mission route. | Left the slab intact and kept the changing room and workshop on their installed indoor lights. |

[Living-room terrace tests](test_runs/mansion_room_living_terraceframe.md) · [Quiet route](test_runs/mansion_quiet_drain_roundtrip.md) · [Pool house](references/mansion-pool-house/compare_03.jpg) · [Reference check for retired ground scans](test_runs/mansion_old_ground_cleanup.md)

## Windows mansion map handoff

| Area | Problem | Repair and check |
|---|---|---|
| Guest and Suite A bathrooms | The reflector read as a black panel. | Fitted a directly reflective material to the mirror face, keeping the original frame, mounts and collision. Saved and inspected two angles per room. The reflections remain dark. Windows uses hardware ray tracing. |
| Façade, changing-room bench, boot bench and pool-house bench | Material slots and texture maps still pointed to older folders. | Copied the original Poly Haven inputs to their approved provider paths. Old files remain for the archived projects that still use them. |
| Staff mugs, hillside homes, and living-room sofa | Ceramic, concrete and metal slots depended on solid importer colors. | Used the existing scanned ceramic, concrete and steel finishes on the affected slots. |
| Garden crossing | The test character cut diagonally into a garden stair railing. | Moved the walking route around the existing stair foot, preserving the railing and running all eleven outdoor checkpoints five times. |
| Windows glazing and light covers | The renderer tried to draw transparent surfaces through Nanite. | Disabled Nanite for the affected glass and diffuser pieces so they draw through the normal translucent pass. |
| Exterior light | A low-angle sun made shadows harsh. | Used a higher, dimmer sun and more skylight. Retained the scanned sky used for exterior lighting and left interior fixtures in place. |

The final source audit lists 1129 visible mesh and Landscape entries, 394 materials and zero flags. It records the exact optical exceptions and neutral glTF importer defaults separately. Actual asset textures must be in approved provider folders.

[Room and route checks](test_runs/mansion_final_room_regression.md) · [Full source audit](test_runs/mansion_final_asset_audit.json) · [Exterior before and after](references/mansion-landscape/daylight_before_after.jpg) · [Audio dependency](asset_requests.md)


The final walkthrough found that a shared upstairs wall had lost its shower tile slot. Reapplying tile to the latest geometry preserved the openings and kept both shower walls solid. The verified tiled area is 6.44 square metres. [Room retest](test_runs/mansion_room_m_bath_match.md) · [Shower screenshot](references/mansion-master-bath/wetwall_shower.png)

The final Windows handoff passed five times across all 47 room groups, the 329-point estate walk, stairs and sprint, and default startup. All four crawlspaces passed five crouched walks in both directions. The source audit found zero flags on all five passes. The remaining map checklist entries share the same Epic audio dependency.

[Four-floor screenshots](references/mansion-landscape/mansion_floor_walkthrough.jpg) · [Room and route results](test_runs/mansion_final_room_regression.md) · [Crawlspace results](test_runs/mansion_final_crawlspace_checks.md) · [Five source checks](test_runs/mansion_final_asset_audit_runs.md)

## Game checkpoint 1 · Weighted walking

Standing ground movement now caps at 270 cm/s and uses up to 720 cm/s² of forward acceleration. Shift still reaches 750 cm/s and Ctrl still reaches 235 cm/s. The real W, Shift and Ctrl bindings passed five runs each for the original, the new 60 Hz build and the new 120 Hz check. The full estate walk reached all 329 points in each of five additional sessions.

[Walking comparison](references/walk-with-weight/compare_01.md) · [Estate route](test_runs/echo_walk_estate_regression.md)

## Windows Game checkpoint · 15.1%

57 of 378 Game steps are checked. The player now slows to a stop more naturally, can sustain a sprint for about six seconds, stays crouched under low clearance, leans beside a wall without pushing the camera through it, and vaults a low obstacle. A vault has no hand animation yet.

The player camera uses restrained edge distortion and sensor texture, small walking sway, indoor and outdoor exposure adjustment, and light blur on fast turns. Diffuse bounce was verified with a controlled renderer comparison. The fitted glazing now enables front-layer Lumen reflections, and the existing scanned gym steel and entry stone have revised close-up normal detail. Existing rendering warnings still name 70 materials with missing Nanite usage.

Press M to look at the original floor plans, Left or Right to change floor, and M again to close. Press 1 to select the front entrance, then Enter to confirm a walkthrough start on the path. The controls passed five trials, including confirmation safety and walking through the existing entrance. The screen currently exposes a single approach. Attack selection and combat are still pending.

Five dedicated 1920 × 1080 Windows launches at the mansion start measured 112.63–113.96 average FPS across the samples and a worst 95th-percentile frame time of 9.779 ms. The sample is stationary. The estate route also passed five times.

[Stamina comparison at 60 and 120 Hz](references/sprint-stamina/compare_01.md) · [Vault comparison](references/low-vault/compare_01.md) · [Bodycam comparison](references/bodycam-lens/compare_01.png) · [Briefing comparison](references/briefing-front/compare_01.png) · [Frame timing](references/visual-performance/compare_01.md) · [Estate route](test_runs/echo_game_15_estate_regression.json)

## Windows Game checkpoint · 30.2%

The briefing now starts an Attack operation from the front path, staff entrance, or drain. Each route selects one of three physically placed documents. F collects the document and confirms the selected exit. The result shows the entry, exit and time. A completed or failed operation can return to the front hall. Freely exploring the estate remains available.

The study safe's lip blocked the direct view of the document at the bottom. The fitted open safe can now be used to recover its contents. The range and wall checks still apply.

Light and heavy armor change speed and damage. The camera reacts to simulated hits. Critical damage can lower the view and leave the player able to move slowly before the operation ends. The plant disconnect toggles its fixtures without switching off neighboring rooms. Night vision lights nearby surfaces and counts one tool activation per switch-on. The game samples movement, noise and this tool use in five-second windows. Enemy reactions and a full guard encounter are pending.

The player can choose the helipad, drain, or lift shaft exit. The shaft requires traversing the real ladder. The quiet drain operation completed five times with the slowest measured run of 26.8 seconds. All 329 estate points were reached in five more walkthroughs. Stationary 1080p measurements reached 106.37–112.12 average FPS per launch, with 11.264 ms worst 95th-percentile frame time.

[Feature and run table](test_runs/echo_game_30_checkpoint.md) · [Night vision comparison](references/operation-night/compare_01.png) · [Result comparison](references/operation-result/compare_01.png)

## Windows guard awareness

The normal Attack operation now starts a gallery patrol and a stationary hall guard. The new estate navigation volume is invisible. I rebuilt the paths and confirmed a three-point patrol covers 16.7 m. The first textured character faced across its path. A heading correction aligned it, and the walking loop now follows movement speed. The published 180.7 cm character uses the original uniform mesh by Realistic 3d, measured in native source centimetres. The rig and animation are original project work. See CREDITS.md for the source.

The guard can spot the player in the hall, while a solid wall blocks sight. The floor trace identifies oak in the study and tags real footsteps. In the hall, a guard can reach the triggered sound and walk back to the post. After losing sight, it checks multiple nearby route points and returns. The study doorway passes a physical sweep. A guard route into the room still needs an end-to-end navigation check. The broader basement route is also outside these verified trials.

Each completed guard step has five separate Unreal sessions and a matched comparison. The published settings were tested five more times without the guard-test settings. The initial guard route was missing, the first scene capture used an incorrect facing angle, sight needed explicit registration after deployment, and the early footstep test ended before a full step. Those issues are reflected in the round notes.

[Guard test table](test_runs/echo_game_guard_checkpoint.md) · [Guard in the gallery](references/guard-patrol/compare_player.png) · [Guard at the hall post](references/guard-post/compare_01.png)

## Windows Game checks on November 25, 2026

The player can reload with rounds left or from empty. The Director detects shot results, can cut the plant lights, and can move the document. Retested the drain route and teammate selection in Windows.

[Game test records and fixes](test_runs/echo_game_2026-11-25.md)

## User-provided Meshy chest, November 26, 2026

The original 976 triangles and four 2K texture maps were imported into the UE library. The chest was fitted at native size (100 × 98.32 × 100 cm), bottom-center origin, library west wall (1680, 560, 0). Five real player sessions walked from the gallery into the library; floor gap zero and blocking collision passed.

[Test runs](test_runs/echo_game_meshy_chest.json) · [Player view](references/meshy-treasure-chest/player.png)

## Meshy models and current level inspection — November 26, 2026

- A persistent Meshy inbox editor watcher was installed; it also runs through an unattended importer. The original files are kept, and repeated files are indexed by content hash. Five separate test sessions confirmed 10 sources, 10 models, 65 Unreal assets, and zero duplicates.
- Observer Spy: 6,866 triangles, normalized 180 cm, 2K PBR, separate skeletal mesh with standalone 5.03-second look-around loop. Five UE checks confirmed ~26 degrees left/right with zero loop discontinuity. The animation is not placed in the map.
- Five separate original fictional squad appearance models created with Meshy and imported; 2K PBR. No real unit markings or weapon designs were reproduced. Static assets only, no new gameplay changes.
- Actual placed actors were read from L_EchoProtocol_Mansion_Landscape and exported to current_level_actors.csv and current_level_actors.json (1370 actors).
- Adventurer optimization converted 3,122,652 triangles to 47,999, preserving the user archive and source size; a local non-combat walking rig was made. Placed in the library, with native-sized geometry and tested floor-supported destinations. First automated run set passed all 5 sessions, but the camera screenshot was aimed incorrectly; re-capture initiated.

[Asset import index](meshy/import_index.json) · [Inbox checks](test_runs/echo_game_meshy_inbox.json) · [Spy loop checks](test_runs/echo_game_meshy_spy.json) · [Squad model preview](references/meshy-squad/squad_preview.png) · [Actor list](current_level_actors.csv)

- Adventurer visual review found an unassigned material. Explicitly applied its original four-map MI to the mesh component, recaptured the game view, and reran all five tests successfully. Distances 90.8–178.2 cm per short test; reached a destination in each run, remained grounded, and the player reached the library. [Final view](references/meshy-adventurer/player.png) · [Tests](test_runs/echo_game_meshy_adventurer.json).

