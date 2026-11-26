# Echowell Operations Windows handoff

The original facility remains available as a saved map and was backed up before the separate Operations map was built.

[Building reference](BUILDING_REFERENCE.md) · [Checklist](../AI/CHECKLIST.md) · [Missing assets](../AI/missing_furniture.md) · [Asset credits](../CREDITS.md)

## Floor plans

| Level | Plan | Longest planned route to a stair |
| --- | --- | ---: |
| B1 | [PNG](floorplans/b1.png) · [SVG](floorplans/b1.svg) | 41.6 m |
| Ground | [PNG](floorplans/ground.png) · [SVG](floorplans/ground.svg) | 41.6 m |
| L2 | [PNG](floorplans/l2.png) · [SVG](floorplans/l2.svg) | 43.6 m |
| L3 | [PNG](floorplans/l3.png) · [SVG](floorplans/l3.svg) | 41.6 m |
| Roof | [PNG](floorplans/roof.png) · [SVG](floorplans/roof.svg) | — |
| Site | [PNG](floorplans/site.png) · [SVG](floorplans/site.svg) | — |

## Map and validation

Built 750 measured structural components and placed 130 sourced fixture instances at original scale. Signed spaces distinguish public, corporate, technical and service uses.

[Build and placement record](../AI/echowell_build.json)

Runtime navigation linked 77/77 measured interior room destinations. The test character reached 40/40 attempted physical route segments. Collision checks logged 0 provider contact flags.

The physical legs used 31 navigation requests, 5 direct movement checks, and 4 ladder checks. The editor Python harness emitted a handled NavigationSystem ensure during its room inventory. It continued and wrote the results.

[Windows runtime test](../AI/echowell_playtest.json)

The continuous storm drain → server drive → roof route took 29.78 seconds over 23 checkpoints. This measured the walking route without objective interaction, combat or AI Director responses.

[Continuous route timing](../AI/echowell_flash_route.json)

## Fix log

| Actors | Finding | Change |
| --- | --- | --- |
| Office workbench 2100/2380 | Retained from the old office layout and placed in the rebuilt service core. | Removed the old placement. The planned provider desks remain in their assigned rooms. |
| Office workbench 2760/2380 | Retained from the old office layout and placed in the rebuilt service core. | Removed the old placement. The planned provider desks remain in their assigned rooms. |
| Office workbench 2110/2790 | Retained from the old office layout and placed in the rebuilt service core. | Removed the old placement. The planned provider desks remain in their assigned rooms. |
| Office workbench 2780/2790 | Retained from the old office layout and placed in the rebuilt service core. | Removed the old placement. The planned provider desks remain in their assigned rooms. |
| Fire escape turning platform | Route or fixture fit check. | Restored the full-width, blocking landing and outer guard at the inherited flight end. |
| Fire escape turning platform | Route or fixture fit check. | Restored the full-width, blocking landing and outer guard at the inherited flight end. |
| Fire escape turning platform | Route or fixture fit check. | Restored the full-width, blocking landing and outer guard at the inherited flight end. |
| Public plaza and loading apron | Route or fixture fit check. | Connected the remaining approach paving directly to the two new thresholds at ground level. |
| L2 restroom threshold | Route or fixture fit check. | Connected walkable NavMesh polygons across the 100 cm threshold. |
| L2 riser vestibule threshold | Route or fixture fit check. | Connected walkable NavMesh polygons across the 100 cm threshold. |
| Evacuation map | Route or fixture fit check. | Mounted the floor-specific plan beside the lift landing. |
| Evacuation map | Route or fixture fit check. | Mounted the floor-specific plan beside the lift landing. |
| Evacuation map | Route or fixture fit check. | Mounted the floor-specific plan beside the lift landing. |
| Evacuation map | Route or fixture fit check. | Mounted the floor-specific plan beside the lift landing. |
| Receiving crate | Route or fixture fit check. | Used the measured 82.53 × 40.83 × 32.19 cm provider mesh at original scale. |

[L2 standing capsule sweep and rebuilt paths](../AI/echowell_core_navigation.json)

- Reduced ceiling-fixture brightness after reviewing blown-out rooms, replaced the high-contrast floor pattern on L2, and aligned sign color and facing with the visible room side.
- Installed two original-scale commercial waiting seats with measured bounds [82.03, 98.66, 102.29] cm.
- Mounted eight provider fixtures at verified structural ceilings near the fire-stair landings and wired the light sources to their floor circuits.
- Replaced the blue void between district roads and neighboring buildings with a continuous collision grade. The building core and storm channel remain carved out of the terrain.

## Recognition screenshots

The 96 labeled views are from the saved Operations map. Every shot has a room key and eye-height camera location. The server hall, control room, several plant and office rooms, and equipment service areas still need the furnishings and hardware that tell a player at a glance what the rooms are for. The district has continuous ground and playable approaches. Its glazed facade, guarded gate, street furniture and vehicles are outstanding.

### B1

[Labeled contact sheet](../AI/screenshots/echowell_operations/B1-Overview.jpg)

- 01 · Stair A · southwest — [Screenshot](../AI/screenshots/echowell_operations/B1-01-stair-a-southwest.png)
- 02 · West exit lobby — [Screenshot](../AI/screenshots/echowell_operations/B1-02-west-exit-lobby.png)
- 03 · Main corridor — [Screenshot](../AI/screenshots/echowell_operations/B1-03-main-corridor.png)
- 04 · Passenger / freight lobby — [Screenshot](../AI/screenshots/echowell_operations/B1-04-passenger-freight-lobby.png)
- 05 · Lift banks & shaft — [Screenshot](../AI/screenshots/echowell_operations/B1-05-lift-banks-shaft.png)
- 06 · Stacked restrooms — [Screenshot](../AI/screenshots/echowell_operations/B1-06-stacked-restrooms.png)
- 07 · Plumbing / IT risers — [Screenshot](../AI/screenshots/echowell_operations/B1-07-plumbing-it-risers.png)
- 08 · Core service passage — [Screenshot](../AI/screenshots/echowell_operations/B1-08-core-service-passage.png)
- 09 · East exit lobby — [Screenshot](../AI/screenshots/echowell_operations/B1-09-east-exit-lobby.png)
- 10 · Stair B · northeast — [Screenshot](../AI/screenshots/echowell_operations/B1-10-stair-b-northeast.png)
- 11 · Lift maintenance access — [Screenshot](../AI/screenshots/echowell_operations/B1-11-lift-maintenance-access.png)
- 12 · Mechanical plant — [Screenshot](../AI/screenshots/echowell_operations/B1-12-mechanical-plant.png)
- 13 · UPS equipment — [Screenshot](../AI/screenshots/echowell_operations/B1-13-ups-equipment.png)
- 14 · Drain / sump controls — [Screenshot](../AI/screenshots/echowell_operations/B1-14-drain-sump-controls.png)
- 15 · Main electrical switchgear — [Screenshot](../AI/screenshots/echowell_operations/B1-15-main-electrical-switchgear.png)
- 16 · UPS batteries — [Screenshot](../AI/screenshots/echowell_operations/B1-16-ups-batteries.png)
- 17 · Maintenance workshop — [Screenshot](../AI/screenshots/echowell_operations/B1-17-maintenance-workshop.png)
- 18 · Spare-parts store — [Screenshot](../AI/screenshots/echowell_operations/B1-18-spare-parts-store.png)

### Ground

[Labeled contact sheet](../AI/screenshots/echowell_operations/Ground-Overview.jpg)

- 01 · Stair A · southwest — [Screenshot](../AI/screenshots/echowell_operations/Ground-01-stair-a-southwest.png)
- 02 · West exit lobby — [Screenshot](../AI/screenshots/echowell_operations/Ground-02-west-exit-lobby.png)
- 03 · Main corridor — [Screenshot](../AI/screenshots/echowell_operations/Ground-03-main-corridor.png)
- 04 · Passenger / freight lobby — [Screenshot](../AI/screenshots/echowell_operations/Ground-04-passenger-freight-lobby.png)
- 05 · Lift banks & shaft — [Screenshot](../AI/screenshots/echowell_operations/Ground-05-lift-banks-shaft.png)
- 06 · Stacked restrooms — [Screenshot](../AI/screenshots/echowell_operations/Ground-06-stacked-restrooms.png)
- 07 · Plumbing / IT risers — [Screenshot](../AI/screenshots/echowell_operations/Ground-07-plumbing-it-risers.png)
- 08 · Core service passage — [Screenshot](../AI/screenshots/echowell_operations/Ground-08-core-service-passage.png)
- 09 · East exit lobby — [Screenshot](../AI/screenshots/echowell_operations/Ground-09-east-exit-lobby.png)
- 10 · Stair B · northeast — [Screenshot](../AI/screenshots/echowell_operations/Ground-10-stair-b-northeast.png)
- 11 · Lift maintenance access — [Screenshot](../AI/screenshots/echowell_operations/Ground-11-lift-maintenance-access.png)
- 12 · Security office — [Screenshot](../AI/screenshots/echowell_operations/Ground-12-security-office.png)
- 13 · Visitor briefing room — [Screenshot](../AI/screenshots/echowell_operations/Ground-13-visitor-briefing-room.png)
- 14 · Receiving inspection — [Screenshot](../AI/screenshots/echowell_operations/Ground-14-receiving-inspection.png)
- 15 · Visitor support / baggage — [Screenshot](../AI/screenshots/echowell_operations/Ground-15-visitor-support-baggage.png)
- 16 · Visitor waiting — [Screenshot](../AI/screenshots/echowell_operations/Ground-16-visitor-waiting.png)
- 17 · Public vestibule — [Screenshot](../AI/screenshots/echowell_operations/Ground-17-public-vestibule.png)
- 18 · Visitor waiting — [Screenshot](../AI/screenshots/echowell_operations/Ground-18-visitor-waiting.png)
- 19 · Reception and security — [Screenshot](../AI/screenshots/echowell_operations/Ground-19-reception-and-security.png)
- 20 · Delivery staging — [Screenshot](../AI/screenshots/echowell_operations/Ground-20-delivery-staging.png)
- 21 · Loading dock — [Screenshot](../AI/screenshots/echowell_operations/Ground-21-loading-dock.png)

### L2

[Labeled contact sheet](../AI/screenshots/echowell_operations/L2-Overview.jpg)

- 01 · Stair A · southwest — [Screenshot](../AI/screenshots/echowell_operations/L2-01-stair-a-southwest.png)
- 02 · West exit lobby — [Screenshot](../AI/screenshots/echowell_operations/L2-02-west-exit-lobby.png)
- 03 · Main corridor — [Screenshot](../AI/screenshots/echowell_operations/L2-03-main-corridor.png)
- 04 · Passenger / freight lobby — [Screenshot](../AI/screenshots/echowell_operations/L2-04-passenger-freight-lobby.png)
- 05 · Lift banks & shaft — [Screenshot](../AI/screenshots/echowell_operations/L2-05-lift-banks-shaft.png)
- 06 · Stacked restrooms — [Screenshot](../AI/screenshots/echowell_operations/L2-06-stacked-restrooms.png)
- 07 · Plumbing / IT risers — [Screenshot](../AI/screenshots/echowell_operations/L2-07-plumbing-it-risers.png)
- 08 · Core service passage — [Screenshot](../AI/screenshots/echowell_operations/L2-08-core-service-passage.png)
- 09 · East exit lobby — [Screenshot](../AI/screenshots/echowell_operations/L2-09-east-exit-lobby.png)
- 10 · Stair B · northeast — [Screenshot](../AI/screenshots/echowell_operations/L2-10-stair-b-northeast.png)
- 11 · Lift maintenance access — [Screenshot](../AI/screenshots/echowell_operations/L2-11-lift-maintenance-access.png)
- 12 · Open office — [Screenshot](../AI/screenshots/echowell_operations/L2-12-open-office.png)
- 13 · Glazed meeting room — [Screenshot](../AI/screenshots/echowell_operations/L2-13-glazed-meeting-room.png)
- 14 · Print / IT support — [Screenshot](../AI/screenshots/echowell_operations/L2-14-print-it-support.png)
- 15 · Daylit workstations — [Screenshot](../AI/screenshots/echowell_operations/L2-15-daylit-workstations.png)
- 16 · Secure records room — [Screenshot](../AI/screenshots/echowell_operations/L2-16-secure-records-room.png)
- 17 · Break room / kitchenette — [Screenshot](../AI/screenshots/echowell_operations/L2-17-break-room-kitchenette.png)
- 18 · Project room — [Screenshot](../AI/screenshots/echowell_operations/L2-18-project-room.png)

### L3

[Labeled contact sheet](../AI/screenshots/echowell_operations/L3-Overview.jpg)

- 01 · Stair A · southwest — [Screenshot](../AI/screenshots/echowell_operations/L3-01-stair-a-southwest.png)
- 02 · West exit lobby — [Screenshot](../AI/screenshots/echowell_operations/L3-02-west-exit-lobby.png)
- 03 · Main corridor — [Screenshot](../AI/screenshots/echowell_operations/L3-03-main-corridor.png)
- 04 · Passenger / freight lobby — [Screenshot](../AI/screenshots/echowell_operations/L3-04-passenger-freight-lobby.png)
- 05 · Lift banks & shaft — [Screenshot](../AI/screenshots/echowell_operations/L3-05-lift-banks-shaft.png)
- 06 · Stacked restrooms — [Screenshot](../AI/screenshots/echowell_operations/L3-06-stacked-restrooms.png)
- 07 · Plumbing / IT risers — [Screenshot](../AI/screenshots/echowell_operations/L3-07-plumbing-it-risers.png)
- 08 · Core service passage — [Screenshot](../AI/screenshots/echowell_operations/L3-08-core-service-passage.png)
- 09 · East exit lobby — [Screenshot](../AI/screenshots/echowell_operations/L3-09-east-exit-lobby.png)
- 10 · Stair B · northeast — [Screenshot](../AI/screenshots/echowell_operations/L3-10-stair-b-northeast.png)
- 11 · Lift maintenance access — [Screenshot](../AI/screenshots/echowell_operations/L3-11-lift-maintenance-access.png)
- 12 · Server hall · hot/cold aisles — [Screenshot](../AI/screenshots/echowell_operations/L3-12-server-hall-hot-cold-aisles.png)
- 13 · Credential mantrap — [Screenshot](../AI/screenshots/echowell_operations/L3-13-credential-mantrap.png)
- 14 · Network operations control — [Screenshot](../AI/screenshots/echowell_operations/L3-14-network-operations-control.png)
- 15 · Cooling distribution — [Screenshot](../AI/screenshots/echowell_operations/L3-15-cooling-distribution.png)
- 16 · Network service room — [Screenshot](../AI/screenshots/echowell_operations/L3-16-network-service-room.png)
- 17 · Equipment staging — [Screenshot](../AI/screenshots/echowell_operations/L3-17-equipment-staging.png)
- 18 · Spares / tape library — [Screenshot](../AI/screenshots/echowell_operations/L3-18-spares-tape-library.png)
- 19 · Operations office — [Screenshot](../AI/screenshots/echowell_operations/L3-19-operations-office.png)
- 20 · Network meet-me room — [Screenshot](../AI/screenshots/echowell_operations/L3-20-network-meet-me-room.png)

### Roof

[Labeled contact sheet](../AI/screenshots/echowell_operations/Roof-Overview.jpg)

- 01 · Roof access and service deck — [Screenshot](../AI/screenshots/echowell_operations/Roof-01-roof-access-and-service-deck.png)
- 02 · Mechanical plant zone — [Screenshot](../AI/screenshots/echowell_operations/Roof-02-mechanical-plant-zone.png)
- 03 · Helipad · primary extraction — [Screenshot](../AI/screenshots/echowell_operations/Roof-03-helipad-primary-extraction.png)
- 04 · Protected roof walk — [Screenshot](../AI/screenshots/echowell_operations/Roof-04-protected-roof-walk.png)
- 05 · Stair B · northeast — [Screenshot](../AI/screenshots/echowell_operations/Roof-05-stair-b-northeast.png)
- 06 · Stair A · southwest — [Screenshot](../AI/screenshots/echowell_operations/Roof-06-stair-a-southwest.png)

### Site

[Labeled contact sheet](../AI/screenshots/echowell_operations/Site-Overview.jpg)

- 01 · Echowell Systems · 48 × 32 m — [Screenshot](../AI/screenshots/echowell_operations/Site-01-echowell-systems-48-32-m.png)
- 02 · Public plaza and pedestrian approach — [Screenshot](../AI/screenshots/echowell_operations/Site-02-public-plaza-and-pedestrian-approach.png)
- 03 · Visitor parking — [Screenshot](../AI/screenshots/echowell_operations/Site-03-visitor-parking.png)
- 04 · Gatehouse and vehicle control — [Screenshot](../AI/screenshots/echowell_operations/Site-04-gatehouse-and-vehicle-control.png)
- 05 · Loading apron and freight road — [Screenshot](../AI/screenshots/echowell_operations/Site-05-loading-apron-and-freight-road.png)
- 06 · Emergency generator yard — [Screenshot](../AI/screenshots/echowell_operations/Site-06-emergency-generator-yard.png)
- 07 · Fire escape discharge alley — [Screenshot](../AI/screenshots/echowell_operations/Site-07-fire-escape-discharge-alley.png)
- 08 · Southwest stair discharge walk — [Screenshot](../AI/screenshots/echowell_operations/Site-08-southwest-stair-discharge-walk.png)
- 09 · Northeast stair discharge walk — [Screenshot](../AI/screenshots/echowell_operations/Site-09-northeast-stair-discharge-walk.png)
- 10 · Storm channel and grate — [Screenshot](../AI/screenshots/echowell_operations/Site-10-storm-channel-and-grate.png)
- 11 · Public road — [Screenshot](../AI/screenshots/echowell_operations/Site-11-public-road.png)
- 12 · Industrial neighbor — [Screenshot](../AI/screenshots/echowell_operations/Site-12-industrial-neighbor.png)
- 13 · Utility parcel — [Screenshot](../AI/screenshots/echowell_operations/Site-13-utility-parcel.png)
