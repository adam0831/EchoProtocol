# Sending one teammate to wait

| Reference | What to carry into Echo Protocol |
|---|---|
| [Ghost Recon Breakpoint developer interview](https://news.ubisoft.com/en-us/article/4SyaGiGbgskidYNiaxKGx4/ghost-recon-breakpoint-its-the-best-time-to-jump-back-in) | Separate a location order from regrouping. |
| [Ghost Recon Breakpoint roster update](https://news.ubisoft.com/en-ca/article/7IwZDIoW1nP1GmYSTVDWE2/tom-clancys-ghost-recon-breakpoint-teammate-experience-update) | Keep the team selection while one member has a separate job. |
| [Arma Reforger 1.2](https://reforger.armaplatform.com/news/update-june-26-2024-2) | The player can send a unit to one point, then call it back. |
| [Unreal MoveToLocation](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/AIModule/AAIController/MoveToLocation?application_version=5.8) | Send the character to a floor point with a full walkable route. |
| [Unreal move task settings](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-behavior-tree-node-reference-tasks) | Discard destinations the level cannot reach. |

Choose a clear position beside a doorway. In the old build, both teammates keep their normal assignment. In the new build, one teammate waits at the selected spot and the other remains with the player. Recall the waiting teammate and check the two teammates take the same follow order.

For the hallway command, compare where the teammate faces after stopping. The teammate should look along the hallway even when they approached from the side.
