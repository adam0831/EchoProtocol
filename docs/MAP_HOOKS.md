# Echo Protocol mansion map hooks

Plans use metres. Unreal uses centimetres. Finished floor elevations are B1 −3.60 m, ground 0.00 m, first +3.80 m and roof +7.40 m. The identifiers describe future actor locations.

| ID | Location | Attack use | Defense use |
| --- | --- | --- | --- |
| E1 | South main gate to ground front door at (9.4, 0) | Loud arrival via visitor forecourt | Hold the entrance and cover the plaza. |
| E2 | East service gate to ground staff door at (36, 11.5) and garage | Service or garage entry | Alternate assault route. Reinforce the personnel door and preserve garage fallback. |
| E3 | Inlet at (53, 15.6) to B1 plant | Quiet culvert entry | Monitor the approach with a sensor and hold plant access. |
| O1 | Study safe at (1.15, 5.85) | Recover the study asset | Protect or relocate the asset. |
| O2 | B1 security and CCTV at (33.5, 20.2) | Recover the drive, including the Trap Room scenario | Protect the server asset. |
| O3 | First-floor panic room at (34.8, 20) | Alternate objective spot | VIP shelter behind the controlled vestibule. |
| X1 | Lawn helipad around (51, 47) | Primary extraction | Hold and extract with VIP or asset. |
| X2 | First-floor family terrace at (22.5, 27.6) toward garden | Backup exterior-stair extraction | VIP fallback from the upper floor. |
| X3 | East roof terrace at (34.5, 24.7) to the service side | Alternate descent | Flank or fallback when the service stair is held. |
| X4 | Garage to east service gate | Backup extraction | Escort without crossing the garden. |
| X5 | B1 plant back through culvert | Quiet backup exit | Alternate fallback route. |

The E3 → O2 → X5 centreline is **48.2 m**. A chosen 1.6 m/s pace plus six seconds for interactions yields **36.1 seconds** on paper. Time the real character, openings, objective interaction and return on the saved Unreal map.

## Interaction schedule

- Power P0 is in plant. P1 controls ground, P2 first and P3 roof. Each installed light needs floor and circuit identifiers.
- Schedule a shutter at zone-boundary portals and external exits and identify protective shutters on perimeter glazing. Assign each door breachable and wedgeable settings. Hinged doors can take wedges. Sliding, roller and lift doors need their own blocking behavior.
- V0 marks the basement return beside the back service hall. V1 and V2 align with the staff kitchen and laundry riser. VR connects to roof plant and crawlspace. Fit traversable clearances and links in Unreal.
- A0–A2 mark alarm pulls on occupied floors. Reserve extinguishers at plant, staff kitchen, garage and the upper service landing.
- G0–G2 are guard anchors at the wellness hall, ground visitor gallery and first-floor service junction. The gate booth and roof maintenance path support separate patrol routes.
- The lift shaft aligns through four levels. Its maintenance ladder has separate access to the normal circulation. Fit and test the actual grand stair, service stair, and exterior flights.
- Assign stone to the entrance, hardwood and rugs in bedrooms, tile to wet rooms, rubber to the gym, carpet to cinema, sealed concrete in plant and garage, and paving, gravel or grass to the exterior.

## G10 defense

Use the same map hook identifiers for Attack and Defense. The briefing selects Protect VIP, Protect Asset, or Hold and Extract. Preparation reserves time for reinforcement, shutters, wedges, sensors, breakers, safe rooms and squad placement. AI attackers use the same entry routes. The 5-second Director changes attack routes and pressure. Functional coverage includes intentional wins and losses in each type, all attacker entries, attack redirection, VIP hide/move/follow and cover, and fallback extraction.

## E2 outdoor approach checkpoint

The real player can walk from the east bank to the service-side turnaround at (3950, 1150, -281.2) cm. The measured path is 21.4 m. Five Windows sessions covered approximately 39.2 m out and back in 12.6 s.

The planned E2 staff door is at (3600, 1150, 0) cm, another 3.5 m away in plan and 2.8 m above the turnaround. The landing, stairs or ramp, door, and route through the house still need to be built. The test result covers the outdoor walking segment. [Walk guide](../AI/references/mansion-service-path/route.png) · [Five tests](../AI/test_runs/mansion_fresh_service_view.md)

## E2 and E3 review progress


In the Landscape review map, E2 has a fitted service door at (36.0, 11.5), a shaped landing, and a tagged player start at (41.0, 11.5) facing the entry. Five tests walked from the already-shaped outside path through the doorway and back. The minimum measured clearance is 142.88 cm. The review starts with the leaves open. Testing poses both leaves closed to verify collision. The unfinished interior beyond this first bay remains to be connected.

The 2.40 m wide, 2.30 m high E3 passage now opens into the outdoor ditch on the Landscape review map. All five Windows tests walked from the basement to the ditch and back and confirmed the separate water bore and footpath were clear. The lower service stair now connects that basement to its ground-level landing. The route to objectives and the full Flash Run timing remain pending.

[E2 checks](../AI/test_runs/mansion_service_door.md) · [E3 checks](../AI/test_runs/mansion_checkpoint_drain.md) · [Lower stair checks](../AI/test_runs/mansion_checkpoint_stair.md)

## X1 and E3 exterior ground

The X1 player review starts at the centre of the 18 × 18 m helipad footprint, (51, 47) metres, looking toward the estate. The terrace approach and level shoulders are walkable. Paving and markings are later checklist items. [Helipad checks](../AI/test_runs/mansion_outer_helipad.md)

E3 keeps its apron-to-ditch walking link. The main 1.2 m channel leads into the separate 35 cm water crossing and a downhill receiving cut. The footpath is open. [Storm checks](../AI/test_runs/mansion_outer_storm.md)
