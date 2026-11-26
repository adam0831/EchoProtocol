# Front hall Windows tests (door)

Each run opens the saved map in a fresh Unreal process and walks both ways at E1 with the actual first-person character.

| Run | Result | Collision probes | Waypoints reached | Finding |
| ---: | --- | ---: | ---: | --- |
| 01 | FAIL | 401 | 0 | AssertionError: (860, 12, 8.0, <Object '/Game/Maps/UEDPIE_0_L_EchoProtocol_Mansion_Landscape.L_EchoProtocol_Mansion_Landscape:PersistentLevel.StaticMeshActor_45' (0x000002C67D249100) Class 'StaticMeshActor'>) |
