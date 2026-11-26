# Mansion building fit

The intake folder has no new downloads. The installed asset manifest has no approved roof slab or storm-drain tunnel. The live level retains the measured play-test start while these pieces are missing.

| Part | Needed in the plans | Evidence | Status |
| --- | --- | --- | --- |
| Roof terrace | A walkable slab with supported edges at +740 cm. The family terrace zone is 24 × 15 m, with a separate service walk and two smaller terraces. Edges need a solid parapet or fitted railing at roughly 100–110 cm above the deck. | The existing 300 × 4 × 20 cm apartment-kit cornice is trim. It lacks slab depth and guard height. The Poly Haven factory kit supplies facade and door parts. [Installed kit source](https://polyhaven.com/a/modular_urban_apartments_facade) · [Factory kit](https://polyhaven.com/a/modular_factory_facade) | Needs a solid roof kit, support and safe edges. |
| Drainage entry E3 | About 240 cm clear width, an open route to the plant room and a traversable entrance. | The installed rectangular air ducts are about 66 × 51 cm. One Fab outfall has an 80 cm pipe bore. Another listing contains dimensions for a 3.2 m pipe and leaves the box culvert size unspecified. [80 cm outlet](https://www.fab.com/listings/3e685122-02f5-421c-9740-1ef812647eec) · [Tunnel listing](https://www.fab.com/listings/7cd7757d-e39b-4031-b0b0-febd3d29a792) | Needs a free approved source at the planned dimensions. |
| Lift | Existing plan reserves a 150 × 210 cm shaft in a 300 × 550 cm core. The landing needs a matched door. | Lift Cabin Options is offered under CC BY. Its published page provides no installed dimensions. The official download endpoint returned 401 without an account. [Model](https://sketchfab.com/3d-models/lift-cabin-options-13328e6cb9bf48a494e2aa4f41a93c39) · [Download requirements](https://sketchfab.com/developers/download-api) | Passenger cabin skipped for this build. Keep the shaft, landing doors and ladder on the map plan. |

[Floor plans](../docs/floorplans/mansion_design.json) · [Account-only downloads](asset_requests.md)

## Why the other steps are held

| Part | What happened | What can move it forward |
| --- | --- | --- |
| Walls | The installed facade panels have no usable wall depth. The residential kit is listed but has not been downloaded or measured. | Measure solid wall and corner modules that can join the floors and ceilings. |
| Floors | The wood, stone and tile finishes are ready. The game still needs structural slabs with edges and player collision. | Measure approved floor modules at the planned openings and stair landings. |
| Doors | The available apartment door assembly is 208 cm wide. Planned openings range from 90 to 185 cm. | Find smaller complete doors, thresholds and frames. |
| Main stairs | The design rises 380 cm with room for a 300 by 550 cm core. The candidate download requires login. | Check tread rise, clearance, handrails and landings in Unreal. |
| East service door | The existing route finishes at X 3950, Y 1150, Z -281 cm. The planned door is at X 3600, Y 1150, Z 0. | Measure a stair and landing that can be supported on the service side. A straight connection from the current end would have a rise of 2.81 m over 3.50 m. |

The passenger lift cabin is optional for the shaft escape. The cabin is off the current request list. The shaft, ladder, doors and escape checks are still planned.

## Native outdoor steps tried on November 15

The original [Modular Fire Escape by Juniix](https://polyhaven.com/a/modular_fire_escape) includes 15 tread tops. The physical tread width is 66.2 cm against the player's 84 cm capsule diameter. Steps rise 25.7–25.8 cm and offer 15.2–15.3 cm of flat tread. The first and last treads differ by 361 cm. Those values exclude it for the main stairs and the service-door climb. The platform may be useful where its support and compatible rails can be checked. [Measured glTF](mansion_fire_escape_native_measurements.json)

The [Modular Wooden Pier](https://polyhaven.com/a/modular_wooden_pier) has separate fixed platforms and a ladder. Its solid central deck is a candidate for a ditch crossing, once the board width, seams, leg support and edge protection have been checked. It does not supply a fitted staircase for the service door. [Original-size source dimensions](mansion_pier_native_measurements.json)
