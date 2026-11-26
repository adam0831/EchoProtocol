# Climb over low cover

| Source | Observation | Game check |
|---|---|---|
| [Obstacle dimensions and toe trajectories](https://www.sciencedirect.com/science/article/pii/096663629390042Y) | Height changes how people clear obstacles. The reported average toe clearance was about 10 cm. | Measure the actual top and keep a positive clearance over it. |
| [Visually prompted steps over obstacles](https://pubmed.ncbi.nlm.nih.gov/1834781/) | People adjust depending on the obstacle position and the step available. | Use forward input plus Space when a low object is directly ahead. |
| [Minimum foot clearance during different tasks](https://pmc.ncbi.nlm.nih.gov/articles/PMC3747961/) | Clearance differs for ordinary walking, stairs and crossings. | Keep the usual jump where a safe crossing is unavailable. |
| [Measured lower-limb motion during four crossing heights](https://doi.org/10.1016/j.jbiomech.2025.112979) | Common floor obstacles have varied height and shape. | Test the actual player capsule through the whole crossing and back onto a flat landing. |
| [Epic's animation sample](https://dev.epicgames.com/documentation/unreal-engine/game-animation-sample-project-in-unreal-engine) | The demo uses separate locomotion, ledge and vault transitions. | Keep a short dedicated movement state. The original mansion character uses its own movement curve. |

The game path uses capsule sweeps to check height, width, overhead clearance and the destination. It is meant for low furniture and fixed obstacles with a same-level landing. The character has no vault hand animation yet.
