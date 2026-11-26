# Choosing teammates in Echo Protocol

| Reference | What to check in Echo Protocol |
|---|---|
| [Ghost Recon Breakpoint teammate update](https://news.ubisoft.com/en-ca/article/7IwZDIoW1nP1GmYSTVDWE2/tom-clancys-ghost-recon-breakpoint-teammate-experience-update) | Choose a squad size from a single place before deploying. |
| [Ghost Recon Breakpoint teammate help](https://www.ubisoft.com/en-us/help/article/000064830) | The roster needs a clear way to return to solo. |
| [Ready or Not roster](https://voidinteractive.net/ready-or-not-console/) | Confirm the player's choices against the group that appears on the map. |
| [Epic navigation system](https://dev.epicgames.com/documentation/unreal-engine/navigation-system-in-unreal-engine?lang=en-US) | Use traversable ground to plan movement. Do not teleport teammates through walls. |
| [Epic AI controllers](https://dev.epicgames.com/documentation/unreal-engine/ai-controllers-in-unreal-engine) | Give each teammate their own controller and keep its behavior separate from guards. |

The shared test is to deploy at the front, service and drain approaches and compare the chosen number with the running level. Teammates must be visible, have individual positions, start on the ground and disappear when the mission ends. The old solo route should continue working.
