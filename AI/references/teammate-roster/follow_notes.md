# Asking the team to follow

| Reference | What it informed |
|---|---|
| [Ghost Recon Breakpoint teammate announcement](https://news.ubisoft.com/en-us/article/2MN544RvXSwQvBlqscyouB/ghost-recon-breakpoint-ai-teammates-new-event-arriving) | Teammates follow normal movement between explicit orders. |
| [Ghost Recon Breakpoint developer interview](https://news.ubisoft.com/en-us/article/4SyaGiGbgskidYNiaxKGx4/ghost-recon-breakpoint-its-the-best-time-to-jump-back-in) | Regroup should be one action and close the distance without further input. |
| [Ready or Not team command](https://voidinteractive.net/ready-or-not-console/) | Separate the team roster from the commands sent after deployment. |
| [Epic Navigation System](https://dev.epicgames.com/documentation/unreal-engine/navigation-system-in-unreal-engine) | A teammate should walk on the same playable surfaces and avoid blocked paths. |
| [Epic AI Controllers](https://dev.epicgames.com/documentation/unreal-engine/ai-controllers-in-unreal-engine) | Stopping an order stops the controller's movement request. |

The check uses the approach at the front entrance. The player tells both teammates to hold, walks away, and then asks them to follow. Measure where both teammates stood before and after the order. Confirm they still touch the floor and use their walking animation.
