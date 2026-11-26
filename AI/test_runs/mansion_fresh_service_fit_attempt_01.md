# Fresh mansion verification, service_fit

Each run starts a fresh Unreal editor process and runs the real player in PIE. Scope covers native-source mesh and material audit, walk, crouch, jump, landing, and Kill Z respawn. The named stage adds its own asset or terrain checks.

| Run | Result | Approved visible meshes | Walk cm | Jump cm | Finding |
| ---: | --- | ---: | ---: | ---: | --- |
| 1 | FAIL | 21 | 167.51 | 45 | NameError("name '__file__' is not defined") |
