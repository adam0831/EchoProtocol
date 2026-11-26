# Echo Protocol roadmap

The current brief defines the facility and mission systems. Each milestone ends with a playable review.

| Milestone | Brief coverage | Playable acceptance | Unreal systems | Main risk |
| --- | --- | --- | --- | --- |
| M1 Facility | Building, routes, objectives, seals, circuits, vents and escape hooks | Traverse from each entry to the three objective positions and extraction destinations. Time the quiet route. Inspect every floor. | Static Meshes, collision, tagged actors, NavMesh, traversal markers | Vertical links, capsule clearance, quiet-route timing |
| M2 Player and camera | Bodycam FPS, movement and equipment | Walk, sprint and handle a weapon. Read ammo and wrist information in-world. | Enhanced Input, Character Movement, Camera Component, post-process materials | Camera discomfort and low-light legibility |
| M3 Enemies | Patrol, noise, alerts, cover and suppression | Create a distraction and observe patrol → search → combat. | AI Perception, StateTree, EQS, Navigation | Sound tuning and path failures |
| M4 Director | Speed, accuracy, noise and gadget use; dynamic interventions | Compare a quiet and loud run. Observe tagged shutters, lights, vents and objective changes. | Timed sampling, subsystem, gameplay tags and events | Interventions blocking every route |
| M5 Squad | 1–3 squadmates and commands | Direct squad with context pings, then verify voice intent where supported. | AI controllers, StateTree, navigation and voice recognition integration | Coordination and voice reliability |
| M6 Plan B | Breakers, night vision, door wedges, alarms and secondary extraction | Lose the squad and reach a backup exit using equipment. | Interactions, light circuits, material effects and exit volumes | Accidental soft locks |
| M7 Briefing and loadout | Intel, insertion, armor and gadgets | Select a route and loadout and spawn at its entry point. | Data Assets, game instance and spawn selection | Item balance and persistent settings |
| M8 Audio | Material and room acoustics, spatial cues and concussion | Identify gunfire location and hear distinct acoustics through rooms. | MetaSounds, Audio Volumes, attenuation and submixes | Occlusion accuracy and runtime cost |
| M9 Graphics | Photoreal facility surfaces and effects | Compare fixed captures and profile the playable level. | Poly Haven assets, Lumen as supported, Nanite, Niagara, decals and bodycam material | Platform support and frame budget |

M1 creates hooks for later systems. The facility can be tested before combat, Director behavior and the final presentation are implemented.
