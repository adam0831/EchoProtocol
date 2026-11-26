# Guard search — reference

| Run | Result | Measured behavior |
|---:|---|---|
| 1 | Pass | search started = False, checked points = 0, safely resumed = True |
| 2 | Pass | search started = False, checked points = 0, safely resumed = True |
| 3 | Pass | search started = False, checked points = 0, safely resumed = True |
| 4 | Pass | search started = False, checked points = 0, safely resumed = True |
| 5 | Pass | search started = False, checked points = 0, safely resumed = True |

After losing sight, the guard checks nearby points and returns to the post.
The test moves the player to a distant floor after the first sighting to isolate the search behavior.

[Unreal trial record](echo_game_guard_search_reference.json)
