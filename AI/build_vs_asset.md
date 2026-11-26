# Echo Protocol · Free mansion pieces

Option C is the current decision. Provider pieces use their native scale unless a measured fit under 5% is logged. Authored pieces use local measurements and are fitted without scaling. The paid-kit choice in the earlier decision report is superseded. Its revised room links and mission tests still apply to the house.

## Pilot inventory

| Piece type | Choice | Model, material or source | What was checked |
| --- | --- | --- | --- |
| Exterior wall and recessed opening | BUILT | `SM_Pilot_ExteriorWall`. Continuous 35 cm south, west and north walls and a 40 cm stair-end wall. Poly Haven White Plaster 02. | Poly Haven Urban Apartments and Factory façades were checked first. The installed apartment wall panels are flat façade skins. The City Sample set is a façade kit. The free European Villa kit uses 1.20 m bays and 3.00 / 2.85 / 2.45 m storeys with traditional trims. None supplies the 3.60 m and 3.80 m shell joints at native size. |
| Interior partition and corner | BUILT | `SM_Pilot_G_Partition`. 20 cm wall, overlapping the outside wall and both slabs. White Plaster 02. | Poly Haven apartment finish panels, City Sample façades and the free European Villa wall with its integrated 90 cm door were reviewed. The pilot uses separate door components so the working leaf can retain its native dimensions and the clearance can be tested. |
| Floors, roof, terrace and turn landings | BUILT | `SM_Pilot_*_Deck`, `SM_Pilot_*_TurnLanding` and `SM_Pilot_TerraceSlab`. 25 cm sections with marble, oak and smooth concrete. | European Villa's timber-joist bay, Quixel Concrete Floor's 2×2 m surface scan, City Sample exterior pieces and the Poly Haven wooden pier were screened. They do not supply the continuous stone/concrete structural section with these stair openings. |
| Roof, terrace and landing barriers | BUILT | `SM_Pilot_RoofParapet`, `SM_Pilot_*_LandingParapet`, `SM_Pilot_*_LandingGuard`. 105–110 cm above the walking surface. | Quixel Plain Concrete Weathered is a thin 32×143×5 cm scan. The installed Poly Haven balcony cornice is 300×4×20 cm. The Fire Escape railing is matched to its own narrow flights. |
| Framed door, threshold, leaf and handle | ASSET | Poly Haven Urban Apartments Façade `door_centered_small_02`, split by existing mesh islands into `SM_Pilot_DoorFrame`, `SM_Pilot_DoorLeaf` and `SM_Pilot_DoorHardware`. CC0. | Used existing vertex positions and UVs at 1.0 scale. Original kit measures 112×23×226 cm. Adjusted the pilot opening to the assembly instead of scaling. Moved the leaf pivot to its hinge for an open pose. The previously installed 208 cm door, the Quixel 4 m ornate door and the Sketchfab CC-BY alternatives were considered. |
| Window frame, sill and glass | ASSET | Installed Poly Haven `SM_UrbanApartmentsFacade_WindowCenteredLarge01`. CC0. | 212×39×230 cm at native scale. The wall opening is laid out around the reveal. Quixel's Modular Building Window and City Sample façade modules were reviewed. The available Poly Haven unit had the measurements needed to fit the opening. |
| Switchback stairs and rails | BUILT | Four 150 cm wide flights with bevelled treads, wood handrails and closely spaced dark steel uprights. The lower rise is 20×18 cm and the upper is 22×17.27 cm. | Poly Haven Fire Escape measures 66.2 cm wide and has 25.7–25.8 cm risers. Quixel's available industrial and wooden kits report 2.64 m and 3.14 m bounding heights, with worn industrial and western styling. The free European Villa staircase and landing are laid out for 2.45–3.00 m storeys. Fab Gray stairs and Sketchfab Modern Stairs02 provide no verified fitted landing dimensions in their public descriptions. ambientCG yielded finishes for the staircase. Building the stairs as two switchbacks preserves the planned rises and player clearance. |
| Skirting | BUILT | `SM_Pilot_G_Skirting`, 8 cm oak boards with shaped outer edges. | Poly Haven apartment trim and the factory cornice are façade parts. The free European Villa pieces use their own 1.20 m wall layout and traditional trim profiles. The Quixel concrete balustrade is exterior and taller than the baseboard. |
| Seating, table and plants | ASSET | Poly Haven Modern Arm Chair 01, Modern Coffee Table 01, Planter Box 02 and Potted Plant 02, CC0, reused where installed and placed at original scale. | These fit the test lobby and terrace. Check the level receipt for exactly which meshes were placed. |
| Finish maps | ASSET | Poly Haven White Plaster 02, Smooth Concrete Floor, Metal Plate 02, Oak Wood Planks and Marble 01. CC0. | DirectX normals, linear roughness and sRGB color. AmbientCG Plaster 003 was also reviewed. Existing free oak and marble instances provide material continuity. |

Free source checks included [Poly Haven](https://polyhaven.com/a/modular_urban_apartments_facade), [ambientCG](https://ambientcg.com/view?id=Plaster003), [Megascans stairs](https://www.fab.com/listings/da827c1d-9b39-46af-997d-aeb19d5ac664), [Megascans wood stairs](https://www.fab.com/listings/8158c859-d251-449f-a3be-b36722af2875), [City Sample Buildings](https://www.fab.com/listings/008fe959-5511-428e-93bd-f99b1179f6d5), [European Villa](https://www.fab.com/listings/57b79267-020f-41d6-86ef-cde297462ddf), [Gray stairs](https://www.fab.com/listings/d316a8ca-e243-4b00-ae31-0ab076a0eb4a), [Sketchfab Modern Stairs02](https://sketchfab.com/3d-models/modern-stairs02-5e48b070fb1b4cb383c4079b808d01f4) and [Sketchfab Simple Wood Door](https://sketchfab.com/3d-models/simple-wood-door-29cf049c163b4c52b84ed7d3ce967a6a).

## Later fit checks

| Piece | First free candidates | Acceptance |
| --- | --- | --- |
| E3 culvert and ditch lining | Quixel concrete bunker tunnel sections and MacKenzie Shirk's temporarily free Underground Tunnel. The latter is an abandoned tunnel environment with an oversized junction, so inspect individual straight sections for fit first. | 240 cm clear width, working collision, continuous floor, roof and exterior ground. Keep the Flash Run's distance and separate drainage exit. |
| Exterior exit stairs, shaft ladder and shutters | Individual Poly Haven Fire Escape, pier ladder, rollershutter and factory pieces. Free Fab and licensed Sketchfab options where Clear Width and model fit permit. | Native clearances that allow the real player to pass. Fit the west secure room, Trap Room vent and wedgeable service landing around the approved route plan. |


## Final pilot fit

- BUILT. The extended terrace slab bears on the shaped concrete retaining foundation and ends at a 105 cm protective edge. The 3D surface and planting are visible through the actual window, with no image backdrop.
- ASSET. Poly Haven Shrub 04 and Planter Box 02 add fixed outdoor depth. Their original size is retained. [Shrub 04](https://polyhaven.com/a/shrub_04) · [Planter Box 02](https://polyhaven.com/a/planter_box_02)
- The clear-glass shader is an approved transparent-material exception. It exposes tint, opacity, roughness and specular settings. The physical window still blocks the player.
- The 84 cm capsule walked this native door in both directions. Keep the planned 100 cm clear width on the principal squad routes. The test poses the leaf closed and open. The pilot launches with it open.
- Each of the final five launches passed 1,066 sampled contacts and collision checks, including the exterior shell, corners, door, window, stairs and terrace. [Windows report](test_runs/mansion_pilot_Final.md)

## Verified E3, double door, ditch and E2 approach


| Piece | Choice | Fit |
| --- | --- | --- |
| E3 lining and open apron | BUILT | SM_Mansion_E3_Lining. Uses Poly Haven Smooth Concrete Floor. The shaped tunnel has 240 cm clear width and 230 cm headroom. The covered box ends before the mapped ditch turns north. The apron reaches the -365 cm mouth datum. Reviewed Quixel's open Bunker Tunnel section, the narrower Poly Haven ducts, and Sketchfab culvert scans before authoring. [Quixel candidate](https://www.fab.com/listings/e8d502b2-adc3-488d-9e2f-e6ea308e1bba) · [Poly Haven duct](https://polyhaven.com/a/modular_airduct_circular_01) · [Sketchfab scan](https://sketchfab.com/3d-models/culvert-3c0f4fa67da6415b8a9aafddfa4b4809) |
| Wide door, frame, transom and both leaves | ASSET | Poly Haven Modular Urban Apartments Facade, door_centered_large_01, CC0-1.0. Kept source dimensions and both hinge offsets. One fitted pair clears 137.79 cm in the basement and another clears 142.88 cm at E2. [Provider](https://polyhaven.com/a/modular_urban_apartments_facade) |
| Basement door opening, E2 landing and façade bay | BUILT | Set the openings to the original frame. Recessed the outer door under a supported roof. The landing ties the existing terrain into the provider's 2 cm sill. Reused the measured pilot shell method and Poly Haven plaster and concrete. |
| Water outlet | ASSET | Riley Queen, Poly Haven Modular Airduct Circular 01, CC0-1.0. Three rigid sections form a 379.24 cm run with a 35 cm bore. The pipeline carries water at 2% fall. The separate E3 culvert is the player route. [Provider](https://polyhaven.com/a/modular_airduct_circular_01) |
| Water outlet bedding | BUILT | SM_Mansion_DitchPipeBedding. Fitted concrete under the complete sloped run and kept it below the bore invert. Sampled all three steel sections and their support without extending the footing into the footpath. |

E3 walk-through and outdoor ditch placement are saved in separate review levels. Connecting their meshes and cutting the landscape collision at the portal remains an integration step.

### Joined basement and garden checkpoint

| Piece | Choice | Fit and source |
| --- | --- | --- |
| E3 tunnel and apron | BUILT · reused | Fitted the already reviewed concrete lining and apron to the single estate Landscape. The screened free pipe meshes were sized for water and lacked a 240 × 230 cm usable passage. Retained those approved meshes for the separate outlet. |
| Stair flights, steel posts and oak rails | BUILT · reused | Rotated the reviewed lower pilot stair into the service core at scale 1.0. Retained the free-asset fit findings above. |
| Grade beam and top guard | BUILT | Dimensions follow the Landscape cut and the fitted pilot stair. Used the reviewed Poly Haven Smooth Concrete Floor and White Plaster 02 finishes. |
| Terrace and pool ground | Landscape edit | Reused the six existing Poly Haven paint layers. The terrace bench and level pool pad are made from local height changes to the same Landscape. |

### E3 headwall returns

BUILT — SM_Mansion_E3_PortalReturns. The screened free pipe and grate assets suit the outlet but do not cover the exposed edges of the rectangular 240 cm portal. The two tapered returns match the existing lining, extend below the apron and end clear of the bend. The finish reuses the credited Poly Haven Smooth Concrete Floor.

### Exterior hardscape fit

| Piece | Choice | Source and fit |
| --- | --- | --- |
| Drive and arrival slab | BUILT | Solid asphalt and concrete profiled to the actual Landscape. Poly Haven Asphalt 02 and Concrete Floor. The screened stock pavement surface models did not cover the fitted approach with the needed depth. |
| Curb strips and pool coping | BUILT | Beveled concrete at native scale. The free public curb scans were screened for unobstructed joins and continuous support. A single prefab corner or rolled grass verge could not follow the measured runs. Poly Haven Concrete Wall 008. |
| Paths, terrace and deck | BUILT | Closed fitted meshes at scale 1.0, with 19–24 cm depth and source-sized UVs. Poly Haven Gravel Floor 03 and Concrete Floor. |
| Helipad slab and shoulder | BUILT | 18 × 18 m fitted slab with flush shoulder. Used Poly Haven Concrete Floor, Rock 01 and White Plaster 02 for the material region. Current exterior photos served as references. |

[Asset screening and comparisons](references/mansion-hardscape/notes.md)

### E1 front hall

| Piece | Choice | Source and fit |
| --- | --- | --- |
| Front hall slab | BUILT | Exact 25 cm section with a recessed edge. Uses Poly Haven Marble 01 and Concrete Wall 008. The free Quixel surface scans, European Villa floor system, City Sample cladding and ambientCG tiles cannot provide the fitted structural section. |
| Front wall and opening reveals | BUILT | 35 cm watertight wall with 3 mm beveled edges, cut to the original door and planned window. The compared City Sample, Quixel and Poly Haven facade meshes are facade panels or do not match these openings. Poly Haven Concrete Wall 008 and White Plaster 02. |
| E1 door and frame | ASSET | Poly Haven Modular Urban Apartments Façade, door_centered_large_01. Reused original geometry and existing split leaves without rescaling. |

[Reference notes](references/mansion-front-hall/notes.md)

### Front hall glazing and side partitions

| Piece | Choice | Source and fit |
| --- | --- | --- |
| Front hall window | ASSET | Poly Haven Modular Urban Apartments Façade Window Centered Large 01, CC0. The matching frame and glass are at native scale. The south opening was fitted to the known frame. |
| Hall side partitions | BUILT | 20 cm closed, fitted meshes with plaster from Poly Haven White Plaster 02. The previously screened City Sample cladding and modular façade pieces do not fit the room-width partitions or the study opening. |

[Poly Haven model](https://polyhaven.com/a/modular_urban_apartments_facade) · [Interior corner and door-jamb details](https://www.awci.org/technical-resources/library/interior-systems-details/) · [Front hall photo references](references/mansion-front-hall/notes.md)

### Front hall north wall and soffit

| Piece | Choice | Source and fit |
| --- | --- | --- |
| North hall partition | BUILT | Fitted the 1.85 m gallery opening and both planned wall corners using the approved room layout and Poly Haven White Plaster 02. |
| Upper bridge slab and plaster soffit | BUILT | The saved upper plan dictates the exact bearing and cutouts. Uses Poly Haven Concrete Wall 008 and White Plaster 02. |

The free façade kits and finish scans previously screened for this room do not supply the fitted 20 cm wall or 25 cm slab and openings. The five credited foyer photos remain outside the game. [Photo notes](references/mansion-front-hall/notes.md) · [House L019](https://www.stephanmarialang.com/works/l019/) · [Benedict Canyon](https://whipplerussell.com/architecture/benedict-canyon-2023-beverly-hills) · [Residential bridges](https://whipplerussell.com/elements/staircases-walkways) · [Waterfront House](https://normcph.com/project/waterfront-house/) · [Vigi House](https://normcph.com/project/vigi-house/)


### Guest gallery structural connection

| Piece | Decision | Model or source | Search and reason |
| --- | --- | --- | --- |
| 24 x 3 m notched structural slab | BUILT | SM_Mansion_GuestGallerySlab, project original | Rechecked installed manifest and the prior Poly Haven, ambientCG, City Sample and free Fab native-size structural search. No solid kit fits the complete 24 m run and shared slab junction. Built only the approved fitted structure. |
| Thick wall assembly with planned openings | BUILT | SM_Mansion_GuestGalleryWalls, project original | No installed native-size thick partition kit has the eight required shared openings. Unioned partitions avoid internal duplicate faces. Shared front hall north wall is reused. |
| Visible floor and walls | ASSET | Poly Haven Marble 01 and White Plaster 02, CC0 | Existing credited provider material instances, unchanged scale and inputs. No provider model is rescaled. |
| Slab underside | ASSET | Poly Haven Concrete Wall 008, CC0 | Existing credited instance. |
| Front hall connection | REUSE | SM_Mansion_FrontHallNorth | Keep the fitted 1.85 m open passage. No new wall or unnecessary door leaf is added. |


### Guest gallery ceiling and frames

| Type | Choice | Source and reason |
| --- | --- | --- |
| 25 cm supporting gallery slab and soffit | BUILT | SM_Mansion_GuestGalleryCeiling. Existing kit/manifest and free-source screening contain no matching solid 24 m gallery slab. Approved Option C original structure. Poly Haven White Plaster 02 and Concrete Wall 008 finishes. |
| Three 100 cm rough-opening frames | ASSET, adapted | SM_PH_GalleryFrame_100 from the existing Poly Haven small frame, CC0. Native geometry, UVs and material, with only the separate exterior sill removed. |
| 120, 140, 175, 180, 185 cm rough-opening frames | ASSET, adapted by assembly | SM_PH_GalleryFrame_*. Original CC0 provider jambs and cut header sections. Native cross-section, retained source UVs, no rescaling. Actor scale 1.0. Head sections are combined to avoid changing the approved route openings. |


### Guest gallery paint and light

| Piece | Choice | Source and fit |
| --- | --- | --- |
| Wall and ceiling paint | ASSET finish with original shader controls | Reused Poly Haven White Plaster 02 diffuse, DirectX normal and roughness maps. Gallery instances of M_Surface_Master reduce mottle and relief without replacing the scan by a flat material. |
| Eight slim ceiling fixtures | ASSET | Existing Poly Haven Mounted Fluorescent Lights A, 91.22 x 4.02 x 3.54 cm, CC0. Native scale. The Modern Ceiling Lamp API request returned403; the installed slim source fits the circulation line and requires no login. |
| Rect sources and photographic exposure | Project settings | Actual Unreal light components in source fixtures, with shadows. No invented fixture models or luminous placeholder geometry. |

## Guest gallery furniture and everyday detail

- ASSET — low storage: Poly Haven Modern Wooden Cabinet, CC0. Body and both closed-pose doors retain one source origin at scale 1.
- ASSET — guest seating: two Poly Haven Dining Chair 02 leather chairs, CC0. Original facing checked in actual rendered views and corrected before sign-off.
- ASSET — low table: Poly Haven Modern Coffee Table 01, CC0; cardinal rotation, native dimensions.
- ASSET — plant: Poly Haven Potted Plant 02, CC0; pot, dirt and leaves remain one source assembly.
- ASSET — everyday object: Poly Haven Metal Office Desk Tray 01, CC0; cabinet support traced before placement.
- BUILT — none. Reused the approved manifest entries; no primitive substitute, new furniture geometry, purchase, plugin or reference-image texture.

## Upstairs extension — 20 November 2026

| Piece | BUILT / ASSET | Source / reason |
|---|---|---|
| 3.80 m switchback stair and native guards | BUILT, reused | Previously approved and tested SM_Pilot_Upper_* structural kit. Existing provider search/decision records found no native free stair matching this rise. No rescale. |
| Bridge, walls, slab, ceiling, foundation, columns and fitted safety parapets | BUILT | Approved Option C fitted architecture. Existing free facade pieces are flat; no native solid kit fits these dimensions. Reuse Poly Haven scans; bevels, metre UVs, triangle collision, scale 1. |
| Windows | ASSET | Poly Haven Modular Urban Apartments Facade; five complete 212 x 39 x 230 cm assemblies. Openings fitted to source dimensions. |
| Two upper door frames | ASSET, existing fitted derivative | CC0 Poly Haven facade frame sections, native-size posts and fitted headers, already credited. |
| Four lounge armchairs | ASSET | Poly Haven Modern Arm Chair 01, CC0; native dimensions. Sofa 03 was reviewed and rejected as too ornate. |
| Low table, cabinets and plant | ASSET | Poly Haven Modern Coffee Table 01, Modern Wooden Cabinet and Potted Plant 02, CC0; complete assemblies. |
| Ceiling fixtures | ASSET | Poly Haven Mounted Fluorescent Lights, CC0; fitted 4000 K light sources. |
| Upper floor | ASSET material | Poly Haven Oak Wood Planks, 2K, 1.2 m repeat, existing master material. |

## Ground-floor study slab

- BUILT — SM_Mansion_StudySlab, a 25 cm fitted structural floor under Option C. The available flat façade parts do not supply a solid slab or a flush join to the hall. Existing Poly Haven Oak Wood Planks and Concrete Wall 008 finishes were reused.

## Study shell

- BUILT — SM_Mansion_StudyNorth, SM_Mansion_StudySouth, SM_Mansion_StudyWest, and SM_Mansion_StudyCeiling use solid fitted construction under Option C. Installed native facade sections could not meet the room's structural thickness, floor joints or both planned window sizes. The fitted pieces use the existing scanned Poly Haven White Plaster 02 and Concrete Wall 008 finish families. The existing front hall partition serves as both rooms' shared east/west wall.

## Study doorway

- ASSET, existing fitted derivative. SM_PH_GalleryFrame_100 reuses the native Poly Haven jambs and fitted header documented for the guest gallery. The original scale and material are retained. The indoor version leaves out the exterior sill so the two floors can meet flush.

## Study glazing and finishes

- ASSET — James Ray Cock's native Double 01 window assembly at original scale. Timber frames preserve their scan texture. Project clear glazing occupies only the original glass slots.
- BUILT — fitted plaster-faced wall returns and central piers in the existing solid facades. The free model supplies separate windows with a gap for masonry. The matching source facade card was flat, and the 35 cm exterior wall required a full-depth pier and returns. The west rough reveal was narrowed 10 cm at each side to match the native jamb.
- ASSET — White Plaster 02 and Oak Wood Planks via the existing surface master, Wooden Table 02, Dining Chair 02, Modern Arm Chair 01, Modern Coffee Table 01, Binder Notebook, and Modern Ceiling Lamp 01. All models are CC0 Poly Haven. [Credit list](../CREDITS.md)

## Fifteen-percent ground-floor rooms

- BUILT: fitted floors, walls, ceilings, piers and 2 cm deep baseboards, with real thickness, metre UVs and collision. Local facade pieces lacked structural thickness. Fab Modular Floor Moulding Kit was 12 cm deep and did not fit. [Fab listing](https://www.fab.com/listings/c4251ec8-bdb3-43c6-9fb1-38fc4afb88e6?lang=en)
- ASSET: Poly Haven oak, tile, plaster and concrete scans, the native Modern Ceiling Lamp 01 shades, and jambs from Modular Urban Apartments Facade. The 160 cm frame uses the native jambs and a fitted lintel.
﻿
## Thirty-percent room shells and fittings

- BUILT: slab, wall and ceiling assemblies use common structural depths and native scale. Existing screens and facade panels lacked slab thickness and openings at the planned dimensions. Shared decks reuse the floor below and extend into the bearing wall.
- ASSET: the kitchen, service and suite rooms reuse already credited scanned surfaces, native Poly Haven jambs, and existing ceiling lamps and mounted fluorescent fittings. The living room uses two native Modern Arm Chair 01 models and a native Modern Coffee Table 01.

## Basement storage fit

- ASSET · Steel Frame Shelves 03 and its three original drawers. Placed at native size against the spa store wall, leaving the door and aisle clear. Ulan Cabanilla, Poly Haven, CC0-1.0. [Source](https://polyhaven.com/a/steel_frame_shelves_03) · [Placement](spa_storage_layout.json) · [Five checks](test_runs/mansion_room_well_store_primarything.md).

## Stair and lift landings

- ASSET — approved native-scale Poly Haven jambs from Modular Urban Apartments Facade, fitted to 100 and 120 cm rough openings. The basement lift landing uses two Poly Haven Mounted Fluorescent Lights fixtures. [Asset credits](../CREDITS.md)
- BUILT — the 3.80 m stair uses the Option C pilot assemblies at their authored size. The earlier free stair and facade search did not supply this tested 3.80 m rise and landing shape. The new slab edges, wall extensions and guard rails seat on the existing structural pieces and use the credited Poly Haven oak, plaster, concrete, tile and metal finishes. [Built pieces and checks](test_runs/mansion_vertical_routes_verified.md)
- BUILT — the ground and upper lift landing decks, shaft cutouts and guards match the fitted 130 × 310 cm opening. The free facade and railing pieces checked for the structural pilot did not provide fitted slab edges or a continuous guard for this opening. The kitchen, locker, stair and mudroom walls are shared with the lift landing. [Ground lift checks](references/mansion-ground-lift-lobby/shell_checkpoint.md)

## Upper service rooms and roof stair

- BUILT — The roof stair uses the approved 3.60 m pilot flights at authored size. The standard free stairs in the earlier pilot search lacked the measured U-turn and flush landing. The fitted headhouse and guards close the old roof opening and use the same stained concrete, plaster and oak scans already credited.
- BUILT — The service gallery joins the existing stair and utility-room slabs. Its original walls, cap and doorway returns reuse existing PBR materials. The free facade pieces in the pilot search had shallow skins and did not supply the bearing joints, roof edges and joined partitions.
- ASSET — Native-scale modular Poly Haven jambs and Mounted Fluorescent Lights fit the hall and both service rooms. The floor and wall material instances derive from the approved Poly Haven tile, oak, plaster, concrete and metal sources already listed. [Asset credits](../CREDITS.md) · [Fitting evidence](test_runs/mansion_upper_service_rooms_verified.md)

## Upper service terrace

- BUILT — Reused the existing supported floor slabs. The free facade and railing pieces checked during the pilot did not fit this continuous corner. The new parapet follows both edges and uses the approved concrete scan.
- ASSET — Square Concrete Pavers, CC0 from Poly Haven, and native Poly Haven facade jambs with a fitted header. [Paver source](https://polyhaven.com/a/square_concrete_pavers) · [Fit checks](references/mansion-upper-service-terrace/checkpoint.md)

## Main roof walk and family roof terrace

- BUILT — The searched free facade and floor assemblies lacked the fitted bearing edges and the span between the patio walls. The new deck joins at the existing stair height. The fitted patio beams and roof use previously approved Poly Haven plaster and concrete scans.
- ASSET — Reused Square Concrete Pavers at the provider's 1.8 m repeat. [Asset source](https://polyhaven.com/a/square_concrete_pavers) · [Fit checks](references/mansion-family-roof-terrace/checkpoint.md)

## South roof and entry glazing

- BUILT — Beveled paving decks, guards and glazing curbs match the dimensions of the original entry void. The approved free facade and roof searches did not provide a single skylight of this size. Existing Poly Haven concrete and pavers finish the structure.
- ASSET — Eight native-scale `SM_PH_UpperWindow` units from James Ray Cock's Modular Urban Apartments Facade. Existing project clear glass occupies the units' original glass slots. [Source](https://polyhaven.com/a/modular_urban_apartments_facade) · [Fit checks](references/mansion-south-roof/checkpoint.md)

## East roof terrace

- BUILT — The previously searched free paver, curtain wall, concrete stair, and facade kits did not provide the supported 5.1 m canopy span or the guard to fit the twin roof slabs. Fitted the canopy, columns, beams, deck and guards at scale 1.0.
- ASSET — Reused the approved Poly Haven Square Concrete Pavers, concrete and plaster finishes. [East roof checks](references/mansion-east-roof-terrace/checkpoint.md)

## Roof machine room

- BUILT — The free stair and facade pilot searches yielded no exact enclosure for the 5 × 6 m roof footprint with two level doorways. Fitted the slab, thick walls and roof cap with existing approved concrete and plaster finishes.
- ASSET — Used the existing native Poly Haven jambs, fitted headers and fluorescent fixtures. [Roof machine room report](references/mansion-roof-plant/checkpoint.md)

## Staff washroom fittings

- BUILT — Staff basin and trap, toilet, mirror, soap dispenser and paper holder. No local asset in the bathroom set fit at its real size. Poly Haven and ambientCG offered no matching full-size fixtures. The Poly Haven Metal Trash Can scan was measured and rejected because its units are streetside equipment. The free Fab sink was unavailable from the local vault. Sketchfab CC-BY fixture downloads returned an account requirement. The reviewed Fab soap dispenser was approximately 1 m tall. [Fab sink](https://www.fab.com/listings/295a050e-9c72-47cb-bae7-a93d7c119069) · [Oversized Fab soap dispenser](https://www.fab.com/listings/c3e17b87-3c35-4fe5-b5b5-3d902ae51e69) · [Sketchfab soap dispenser](https://sketchfab.com/3d-models/soap-dispenser-and-toothbrush-holder-89b3a289de52499b95c0b247f5a7d034)
- BUILT — Separated the room-facing finish of the original basement retaining wall. The mesh still carries real thickness and matching collision.
- ASSET — Reused the native mounted fluorescent fixture and the approved White Plaster 02 and Metal Plate 02 scan textures. [Washroom comparison and tests](references/mansion-basement-staff-bath/fittings_checkpoint.md)

## Cinema floor

- ASSET — Carpet 001 by ambientCG, CC0-1.0, on the original solid foundation. Poly Haven Dirty Carpet and ambientCG Carpet 004 were checked, and their wear and pattern were more prominent than the references. [Source](https://ambientcg.com/view?id=Carpet001) · [Before and after](references/mansion-cinema/floor_checkpoint.md)

## Cinema wall panels and screen

- BUILT — Beveled acoustic panels and fitted screen frame with a recessed projection surface. The Fab Soundproof Panels listing offers surface maps. Its files were unavailable locally. The reviewed Sketchfab acoustic board is 2.7 × 3.3 m, larger than the fitting bays. The installed Poly Haven Projector Screen measures 109.36 cm wide, under one third of the planned screen. A separately reviewed CC-BY screen lacks verified dimensions for this wall. [Fab panels](https://www.fab.com/listings/fa10a72b-cc66-4316-8244-dfd6c38de6ff) · [Sketchfab board](https://sketchfab.com/3d-models/acoustic-wall-board-71dcc2d08f5349259f5ea3b9c290c2d2) · [Poly Haven screen](https://polyhaven.com/a/projector_screen) · [CC-BY screen candidate](https://sketchfab.com/3d-models/projector-screen-7mb-cac0e255058348558715109b97697e07)
- ASSET — Native Poly Haven Modern Arm Chair 01, Modern Coffee Table 01, Gamepad and Mounted Fluorescent Lights. Existing Poly Haven plaster, oak and metal scans and ambientCG Carpet 001 finish the fitted meshes. [Fit-out comparison](references/mansion-cinema/fitout_checkpoint.md)

## Indoor pool fit-out

- BUILT — Basin, shared deck opening and integrated steps fit the measured plan. The reviewed Sketchfab basins had no verified fit and the installed packages did not provide that opening. The basin reuses Poly Haven Interior Tiles. The water shader and surface are project original.
- BUILT — Two recessed wall fixtures. The installed asset catalog and free Poly Haven, Fab, and Sketchfab searches yielded no matching accessible recessed fixture. The modeled hardware follows the 16 cm size and recessed lens used in the product references. [Dimensional reference](https://www.alklighting.com/en/urun/al-2055-paslanmaz-celik-gomme-havuz-aydinlatmasi-90mm-boru/) · [Recessed type](https://hunzalighting.com/products/pool-light/)
- BUILT — Two wood-frame loungers and a stack of folded towels. No matching lounger or folded towels were found in the installed approved catalog. The free Fab Sun Lounger Grey was not in the local vault. The two reviewed Sketchfab downloads requested an account. Built original fitted pieces under Option C. [Fab lounger](https://www.fab.com/listings/141d5f6d-93e6-4ffd-ac2f-72602d81014f) · [Sketchfab lounger](https://sketchfab.com/3d-models/side-pool-chair-a2f5d02d7591408f9188512e7b3ae307) · [Sketchfab towels](https://sketchfab.com/3d-models/stack-of-towels-6ec9c9a57da245b3a1bbb0b5e7f66eec)
- ASSET — Poly Haven Rough Linen, Oak Wood Planks, Metal Plate 02, Modern Coffee Table 01 and Wicker Basket 01. Existing Mounted Fluorescent Lights serve as the six physical fixture models. [Fit-out and tested placement](references/mansion-indoor-pool/fitout_checkpoint.md)

## Pool changing room

- ASSET — Native-size Poly Haven Modern Wooden Cabinet and Wicker Basket 01. The bench uses native seat and leg parts from Modular Street Seating, assembled without resizing. The towels reuse the original pool mesh with Poly Haven Rough Linen. [Bench parts](https://polyhaven.com/a/modular_street_seating)
- BUILT — Rounded rain head, riser, mixer, fixed glass splash screen, wet wall lining and flush slotted drain. The installed approved catalog had finishes and no matching fitting models. Fab Shower Room (WIP) was absent from the cache, and no downloadable local copy of the CC-BY Bathroom Shower was available. Reused Poly Haven Interior Tiles and Metal Plate 02. [Fit tests and source review](references/mansion-pool-changing-room/fitout_checkpoint.md)

- BUILT — Cinema ceiling-mounted projector. Poly Haven's 8 mm projector is portable, the Fab ceiling mount had no local download, and the Sketchfab candidate returned a sign-in response. Used an original fitted mesh finished with Poly Haven Metal Plate 02. [Fit and source checks](references/mansion-cinema/projector/notes.md)

- BUILT — Four wall-mounted cinema speakers after the approved catalog search. A free Fab speaker had no downloaded copy and the Sketchfab wall speaker requested sign-in. Used original fitted housings and grilles. [References and measured fit](references/mansion-cinema/speakers/notes.md)

- BUILT — Cinema shielded wall uplight. The available catalog fixtures were exposed or industrial. Used a fitted shallow tray, glare shield and lens with the existing Poly Haven metal finish. [Lighting comparison](references/mansion-cinema/projector/compare_02.jpg)

- ASSET — Poly Haven Rubber Tiles on the original 48 m² gym slab at the source 2 m repeat. AmbientCG Rubber 004 was reviewed as an alternative. The tile image and surface wear better fit the room reference photos. [Source](https://polyhaven.com/a/rubber_tiles)

- BUILT — Gym flat bench, two-tier rack and hex dumbbells. The installed library had no suitable gym equipment. The available Sketchfab packs required sign-in and the complete Fab GYM Interior was not available locally. The fitted set uses Poly Haven Metal Plate 02 and Rubber Tiles. [Sketchfab equipment pack](https://sketchfab.com/3d-models/game-ready-gym-environment-asset-pack-8aef4a478bbe49d483280968aff59064)

- ASSET — Metal Stool 02 and Modified Thermos by Poly Haven. Checked the published dimensions and preserved native size. The 18 cm Wooden Stool 02 was too low to use here. [Stool](https://polyhaven.com/a/metal_stool_02) · [Bottle](https://polyhaven.com/a/modified_thermos)

- BUILT — Three fitted backed gym mirror panels. The local provider library had no matching wall array. The reviewed Fab mirrors were decorative and no local download was available. The free CC-BY 80 × 100 cm Sketchfab mirror was for a vanity and did not fit the 303 × 152 cm training wall. Reused Poly Haven Metal Plate 02 for the frames and reflective finish. [Candidate](https://sketchfab.com/3d-models/wall-mirror-led-mirror-espejo-de-pared-led-b665cd0634f94d03b21afdd4e2d7bdbc)

- BUILT — Gym treadmill. The approved local catalog had no usable treadmill. The free Sketchfab equipment pack requested sign-in, and the Fab treadmill was unavailable locally. Fitted an original frame, continuous belt, handrails, controls and console with the existing approved rubber and metal finishes. [Dimensions used as a reference](https://www.technogym.com/en-INT/product/run-personal_D947.html)

- ASSET — Reused Poly Haven Oak Wood Planks for the treatment-room floor in response to the wood seen in the five reference rooms; the shared floor structure remains continuous. [Source](https://polyhaven.com/a/oak_wood_planks)

- BUILT — Spa treatment table. The Poly Haven Vintage Day Bed is an 85 cm wide and 113 cm tall seated piece; the Fab treatment model was paid, and the free WULOP download required sign-in. Made a fitted oak frame, linen top and cradle using the place and style in the room references. [Fab candidate](https://www.fab.com/listings/b9d2fcb0-69c3-4260-a951-0cc3b278a4bb) · [Sketchfab candidate](https://sketchfab.com/3d-models/wulop-massage-table-44bdcb008ae94521806ee2808f673f6f)

- **BUILT:** Three fitted towel stacks for the basement spa shelf, using the original folded towel model and the existing Poly Haven Rough Linen surface. The model stayed at scale 1.0. Supplier and search notes are in the basement treatment room entry.

## Basement mechanical plant

- **BUILT:** The fitted air handler. Checked Poly Haven's Industrial catalogue, the local Megascans and City Sample inventory, ambientCG, Fab and Sketchfab. The installed Poly Haven exterior air-conditioner is an outdoor condenser. AmbientCG provides the surfaces, and the located CC-BY models depict oversized factory equipment or vintage units. The original floor cabinet matches the residential installer photos. It uses Poly Haven texture inputs.
- **ASSET:** Poly Haven Modular Airduct Rectangular 01 double and half sections, by James Ray Cock, CC0-1.0. Installed at the original 120 and 40 cm lengths.
- **ASSET:** Poly Haven Korean Fire Extinguisher 01 by UM JOORIN, CC0-1.0. Installed with the original molded floor base at its native 65.9 cm height.

- **ASSET:** Slinc's Poly Haven Fire Alarm, housing and lever, at the original 14.36 cm body height beside the basement workshop door. The back hall remains open for circulation.

## Basement monitoring room

- **ASSET:** Poly Haven Wooden Table 02 and Dining Chair 02 at scale 1.0, forming the work bay between the two doors.
- **BUILT:** Floor rack and flat-panel display. Checked the local and available Fab, Sketchfab and Poly Haven inventories. The accessible Poly Haven stock offered open shelves and retro screens. The located CC-BY monitor and rack models required an account or did not meet the fit and finish. The fitted geometry uses Poly Haven Metal Plate 02. [Room study](references/mansion-basement-security/notes.md) · [Display study](references/mansion-basement-security/display/notes.md)

## Basement maintenance workshop

- **ASSET:** Ulan Cabanilla's Poly Haven Metal Office Desk, including the six drawers and two trays, assembled at its native 200 cm width as the utility work surface. The checked free Fab alternatives were unnecessary because this approved model fits the room.
- **ASSET:** Poly Haven Metal Tool Chest by John Hutcheson and Yann Kervran, original open pose and 2K maps. It sits against the bench surface without resizing.
- Secure storage shelves and crates | ASSET | Poly Haven Steel Frame Shelves 01 and Plastic Crate 01, CC0, original scale. Two shelves and two crates, supported at the original base profiles.
- Pool hall light switch | ASSET | Poly Haven Modular Electric Cables, Kuutti Siitonen, CC0. Placed cable_lightswitch at X915 Y1290 cm, original scale and wall contact verified.
- Basement service hall switch and fittings | ASSET | Poly Haven Modular Electric Cables and Mounted Fluorescent Lights, CC0. Native protected switch and strip hardware.
- Staff room cupboard | ASSET | Modern Wooden Cabinet by Patrik Pangerl, Poly Haven CC0. Original-size closed assembly.
- Guest powder room high window | BUILT | 81.4 cm rebated aluminum frame, gaskets and a separate fitted 8 mm pane, on the existing 80 cm reveal at scale 1.0. Existing Poly Haven Urban Apartments window is 212 × 230 cm. Search rejected Megascans facade scans at 200 cm and 300 cm wide, the 90 × 122 cm Sketchfab square window, and surface-only ambientCG entries. Frame and seals use Poly Haven Metal Plate 02. The adapted glass is a transparency exception. [Poly Haven facade](https://polyhaven.com/a/modular_urban_apartments_facade) · [Megascans](https://www.fab.com/listings/ed7023a8-e8b9-41ea-9f11-d12e4d96bff0) · [Sketchfab square window](https://sketchfab.com/3d-models/square-wooden-window-free-dl-abd1539d94bd45c3af4e755d2537ed74)
- Coat room cupboard, folding seat and basket | ASSET | Poly Haven Modern Wooden Cabinet, Folding Wooden Stool and Wicker Basket 01. All fitted at the original scale. The seat uses the verified 2K provider files.
- Library windows | ASSET | Native Poly Haven Modular Urban Apartments Facade window assembly. Reached the source fit by revising the two rough openings, keeping the wall thickness and the library route.
- Library window casings | BUILT | Reused the native windows and tried seating them deeper in the narrowed reveals. The provider frame alone left a bright edge at an angle. Fitted original-size mitered oak casings to the two window reveals, using the approved Poly Haven oak texture and testing their contact.
- Library shelving, seats, table and books | ASSET | Poly Haven Wooden Display Shelves 01, Modern Arm Chair 01, Modern Coffee Table 01 and Book Encyclopedia Set 01. Imported native shelf components and ten native book volumes from the source set at original scale.
- Media equipment rack | BUILT (existing project mesh reused) | Original fitted rack screened during the monitoring room search. Full-height enterprise racks did not suit the home media room. Native Poly Haven Metal Plate 02 finish.
- Upper entrance facade band | BUILT | Joined into the existing 35 cm mansion facade and skylight curb without moving door or window assemblies. Rechecked Poly Haven Modular Urban Apartments Facade, Epic City Sample Buildings and the 1.20 m grid European Villa model. They did not document a native solid fit for this existing 5.8 m span and varying roof joins. ambientCG Plaster 001 provides finish maps. Reused Poly Haven finishes from the existing facade. [Poly Haven facade](https://polyhaven.com/a/modular_urban_apartments_facade) · [City Sample](https://www.fab.com/listings/008fe959-5511-428e-93bd-f99b1179f6d5) · [European Villa](https://www.fab.com/listings/57b79267-020f-41d6-86ef-cde297462ddf) · [Plaster 001](https://ambientcg.com/view?id=Plaster001)
- Front hall arrival furnishings and fixtures | ASSET | Existing Poly Haven Modern Wooden Cabinet, Potted Plant 02, and Modern Ceiling Lamp 01 at native scale. All support points measured.
- Basement service stair lighting | ASSET | Three native Poly Haven Mounted Fluorescent Lights. One under the short landing and two along the switchback walls.
- Guest bedroom glazing | ASSET and reused fitted casing | Two original Poly Haven Modular Urban Apartments Facade windows, with the native width accommodated by the new rough openings. Reused the earlier mitered oak casing, no resizing.
- Guest bedroom bed | BUILT under Option C | Poly Haven Vintage Day Bed is a narrow antique piece, Old Bed Frame is a rusty single, and Gothic Bed 01 has ornate timber with no suitable separate modern mattress. The locally installed Fab vault did not contain a measured bed. Screened Quixel rural single and the free CyberFox Fab and CC-BY Sketchfab listings. The tested anonymous browser route did not provide an authenticated original file, so used an original 160 × 200 cm mattress and fitted bed with the credited Oak Wood Planks and Rough Linen scans. [Day bed](https://polyhaven.com/a/vintage_day_bed) · [Old frame](https://polyhaven.com/a/old_bed_frame) · [Gothic model](https://polyhaven.com/a/GothicBed_01) · [Quixel rural single](https://www.fab.com/listings/89b48726-c79c-460a-8aa1-5bbd2eaa7fbd) · [CyberFox Fab](https://www.fab.com/listings/bd0afcc3-5823-4ea5-a9bc-e65aabc4989a) · [CyberFox Sketchfab](https://sketchfab.com/3d-models/upholstered-bed-free-model-7602267cc32e4caf8c92c60b677539be)
- Guest bedside table and notebook | ASSET | Native Side Table 01 by James Ray Cock and previously credited Binder Notebook. Original sizes and textures.
- Guest bedroom pillows | ASSET | Throw Pillows 01 by Serhii Khromov. Two native cushions with unchanged proportions and 2K fabric textures.

- Guest bath window, fixtures and plumbing | BUILT (existing assets reused) | Two rebated powder room windows, the staff washroom basin, mirror, toilet, soap and paper holder, and the changing room shower head, glass screen and linear drain. The earlier provider screens for window, bath and shower are recorded above. No resized parts. Closures were retained by altering the wall openings and marble skirting.
- Guest bath surface finishes and lights | ASSET | Previously credited Poly Haven Marble 01, ceramic tile, White Plaster 02 and Modern Ceiling Lamp 01 mounted at original size. Native surface size on the floor and stone trim. The shower and window glass retain the existing transparent material exception.

- Guest dressing room sheltered storage and lighting | ASSET | Modern Wooden Cabinet, Wooden Display Shelves 01 and Modern Ceiling Lamp 01, in the installed native-size Poly Haven models. The two linen stacks reuse the original pool mesh with Poly Haven Rough Linen maps. Placement preserves a 270 cm aisle.

- Living room glazing | ASSET and reused fitted casing | Two original Poly Haven Modular Urban Apartments Facade assemblies with the existing oak reveal trim. Both openings are 190 × 220 cm. The two assets fit without resizing.
- Living room table vase | ASSET | Poly Haven Ceramic Vase 04 by James Ray Cock. Provider 1K physically based textures and 34.2 cm native model. Four contact probes verify its support on the coffee table.

- Dining room tabletop and furniture | BUILT + ASSET | The Poly Haven Wooden Table 02 is 113 cm long, Dining Table is an 87.7 cm tall rustic table with a cloth, and Painted Wooden Table has an aged farmhouse finish. Checked the local Fab vault and found no copy of the free Modern Luxury Table 1 listing. The CC-BY Sketchfab model measured 152 cm wide. A pair of the smaller native tables would leave two joined surfaces. The original table uses the verified Oak Wood Planks and Rubber Tiles scans. Six native Dining Chair 02 assets and Wooden Bowl 02 keep their source measurements. [Poly Haven Dining Table](https://polyhaven.com/a/dining_table) · [Free Fab table](https://www.fab.com/listings/e92af436-711b-4aca-a573-23d50c55d315) · [CC-BY Sketchfab table](https://sketchfab.com/3d-models/modern-dining-table-40d1d0f60c6b4311be73b9448a10cba0)

- Show kitchen island | ASSET + BUILT | Reused two native Poly Haven Modern Wooden Cabinet banks as the working storage. This avoids resizing the cabinets. The 93 cm worktop needed a fitted plinth and stone top. The local vault lacked a suitable kitchen island. The free Fab kitchen island listing did not expose measured native dimensions for this plan. Original fitted trim uses Marble 01 and Oak Wood Planks. [Fab candidate](https://www.fab.com/listings/f9cc3a3a-65b4-4f5c-ba95-46ed60b88ac1)
- Show kitchen prep detail and windows | ASSET | Native Wooden Cutting Board by Kuutti Siitonen with checksum-verified 2K maps, and three native Poly Haven Modular Urban Apartments Facade assemblies with fitted oak casings.

- ASSET — Suite A reuses the native Poly Haven west window, Side Table 01, Binder Notebook, Throw Pillows 01 and Modern Ceiling Lamp 01 at scale 1.0. The floor uses the existing Oak Wood Planks scan on its original slabs.
- BUILT — Suite A uses the already fitted original oak double bed, wall trims and privacy frame. The free asset review for those pieces stays under Guest bedroom and Powder room. The Suite A pillows use the approved Rough Linen scan.

- ASSET — Suite A bathroom floor and skirting use the previously credited Poly Haven Interior Tiles and Marble 01 scans. The bath reuses two native lamps and the original-size basin, toilet, shower set, soap and paper holders fitted for the guest and staff baths.

- ASSET — Suite A dressing room reuses native Poly Haven Modern Wooden Cabinet and Wooden Display Shelves 01, the fitted folded-linen stacks and the original-size ceiling lamps. The solid structure and trim use already credited Poly Haven finish scans.

- Suite C bedroom | ASSET and BUILT | Two native Poly Haven Modular Urban Apartments Facade windows, Modern Ceiling Lamp 01 fittings, Side Table 01, Binder Notebook and Throw Pillows 01. The mitered reveal, solid deck with split finish and the original fitted bed reuse the approved oak and linen scans. The earlier bed asset checks apply at the same scale.
- Suite C bathroom | ASSET and BUILT | Reused the earlier privacy window, supported basin and toilet, shower and lighting pieces. The wall tile uses the native Poly Haven Interior Tiles scale directly on the two original walls.
- Suite C dressing room | ASSET | Native Modern Wooden Cabinet, Wooden Display Shelves 01 and Modern Ceiling Lamp 01. The fitted folded linen uses the credited Rough Linen scan.

- Suite A clothes rail | BUILT | The native cabinet and shelves already fit both walls. Poly Haven has no matching wall-hung rail and ambientCG supplies finish scans. The free Fab closet and two open-licensed Sketchfab racks did not provide a measured fit from the anonymous files available. The fitted 112.6 cm rail uses the earlier Poly Haven metal scan and two 31 cm wall arms at the existing wall. [Fab closet](https://www.fab.com/listings/b090b36d-3118-40bd-856c-20b4cf4c8ea9) · [Sketchfab clothes rack](https://sketchfab.com/3d-models/clothes-rack-with-hanger-443cffc140bc403e975ca806192970b0) · [Sketchfab wardrobe rack](https://sketchfab.com/3d-models/wardrobe-rack-6cf5500314b34485b88e72d9a53b4855)

- Suite D finishings | ASSET and BUILT | Reused two native west window assemblies and fixtures. Fitted the previously approved mitered reveals, original bed and shower pieces to the existing solid openings. The side table, notebook, linen and storage models remain at their native dimensions.

- Garage car and service cart | ASSET | Poly Haven Covered Car and Tool Cart, both at native scale with verified 2K downloads. The assembled car keeps all four source wheels. The cart retains its original handles, supports and wheels.

- Pantry and utility storage | ASSET | Native Steel Frame Shelves 01 in both rooms, with Long Life Food in the pantry and Plastic Crate 01 in the utility room. All models use the original scale, and their shelf contact passed in Windows.

| Staff kitchen cooker | ASSET | Poly Haven Electric Stove, Kuutti Siitonen, CC0 1.0. The original 50.26 × 64.76 × 85.87 cm assembly fits without rescaling. | [Source](https://polyhaven.com/a/electric_stove) |

### Fitted bathroom storage and roof equipment

| Piece | Decision | Source and fit |
|---|---|---|
| Sink cabinet under the original 60 cm vessel basin | BUILT | Existing Poly Haven cabinet is about 244 cm wide. The 36-inch Spacity set measures about 91 cm wide. The free Fab cabinet includes an integrated sink and has no confirmed fit under the existing basin. The wall-hung cabinet was made for the two measured bowls, using original-scale Poly Haven oak, marble and metal finishes. [Spacity](https://sketchfab.com/3d-models/spacity-afa08cf227714cc9a53b8c2a2599184a) · [Fab comparison](https://www.fab.com/listings/f9018670-caa2-4fc3-8059-6dbfe0227097) |
| Roof air handler cabinet | BUILT, REUSED | Reused the tested basement air handler at full size and turned the service panel toward the room. Its original scan finish and hardware were retained. |
| Roof supply duct | ASSET | Poly Haven Modular Airduct Rectangular 01. The native 120 cm section fits between the cabinet and ceiling, with a fitted plinth below. [Source](https://polyhaven.com/a/modular_airduct_rectangular_01) |
| Roof equipment plinth | BUILT | The installed cabinet, duct and 280 cm room height leave 10 cm for the support. Fitted a solid, bevelled plinth to that space with the existing Poly Haven concrete finish. |

- Family laundry washer | ASSET | RMrando, Sketchfab CC BY 4.0. Native 66.27 × 63.94 × 84 cm. Two available re1monsen models exceeded the planned appliance size and had an industrial appearance. The house keeps the source textures and retains a clear aisle. [Model and license](https://sketchfab.com/3d-models/washing-machine-a7fc42a0751c4be6a4cc22775b9b2cc5) · [Five Windows checks](test_runs/mansion_room_laundry_primarything.md)


- Driveway guard booth | ASSET + BUILT | CC-BY claudio booth at native 508.72 × 372.76 cm roof size. The narrower model3dpl kiosk only has 80 cm between jambs. The installed opening measures 119.94 cm. The sole fitted original piece is the finished slab under the cabin. [Source and license](https://sketchfab.com/3d-models/security-booth-cabina-de-seguridad-b15e6647ee434bcea57b2d965d3a1b30) · [Fit proof](test_runs/mansion_room_y_guard_floor.md)


Garden terrace stair | BUILT. Existing Poly Haven pavers and steel instance. The native Modular Fire Escape stair is 66.2 cm wide with about 25.7 cm rises. The free Quixel 2.64 m modular kit is too short and its industrial material does not suit the terrace. The final model keeps the 150 cm clear route and 388 cm floor rise while guarding the original opening. [Photo notes and proof](references/mansion-garden-stair/notes.md).

## Late exterior work

| Piece | Built or asset | Source and fit |
|---|---|---|
| Hillside homes | ASSET | LitoStudio Modern House 01, Sketchfab CC BY 4.0. Kept the native house at about 12.7 × 8.6 × 6.0 m. Removed the display terrain and pool. The other native model measured over 5 km wide and was rejected. |
| Lawn shade trees | ASSET | Rico Cilliers Tree Small 02, Poly Haven CC0. Native lower-detail version with a fitted blocking trunk. |
| Estate wall | BUILT | Seven solid masonry runs with tops and feet fitted to the actual terrain. Installed site barriers and the short Poly Haven gates could not span the site or retain the measured slope. Uses the installed Poly Haven concrete scan. |
| Service road | BUILT | Closed fitted asphalt and two curbs with the existing Poly Haven ground and concrete finishes. The original driveway components do not fit the 30 m grade or the garage junction. |

## Last Windows map fittings

| Piece | Choice | Source and fit |
|---|---|---|
| Living-room sofa | ASSET | Blaž Mraz three-seat section. About 202 × 76 × 78 cm. Existing vintage set did not suit the house. |
| Show kitchen sink run | ASSET | AEN sink cabinet and fitted top. An 83 × 57 cm HippoStance sink was checked but had no base cabinet. |
| Kitchen oven and cooktop | ASSET | Poly Haven Electric Stove, 50 × 65 × 86 cm. |
| Terrace frame | ASSET, combined | Original Poly Haven jamb and header profiles assembled to the 240 cm existing opening. |
| Reading lamp and side table | ASSET | Wesley Wanjohi Modern Desk Lamp and Poly Haven Side Table 01. The larger Pivot Desk Lamp did not fit the top. |
| Wall power disconnects | ASSET | Poly Haven Modular Electric Cables housing. Mounted to the measured surface on each floor. |
| Lift ladder | ASSET, combined | Native Modular Fire Escape rungs from Poly Haven. |
| Pool enclosure, pool house shell | BUILT | Existing hardscape footprint and native approved glazing. The 8.84 × 14.33 m detached-house candidate was outside the fitted site. |

## Foyer door trim pass

| Piece | Choice | Reason |
|---|---|---|
| Gallery frame and study frame | BUILT | Tried the installed Poly Haven modular facade frames. Their segmented header and thin casing did not fit both wall faces. Reused Poly Haven oak and metal maps on full-depth fitted trim. |

