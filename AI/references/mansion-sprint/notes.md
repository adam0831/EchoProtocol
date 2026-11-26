# Sprint input review

Technical references used to check the existing Character input pattern and the new hold/release behavior:
- https://dev.epicgames.com/documentation/unreal-engine/enhanced-input-in-unreal-engine
- https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UCharacterMovementComponent?application_version=5.8
- https://dev.epicgames.com/documentation/unreal-engine/input-overview-in-unreal-engine
- https://dev.epicgames.com/documentation/unreal-engine/setting-up-user-inputs-in-unreal-engine
- https://dev.epicgames.com/documentation/unreal-engine/implementing-your-character-in-unreal-engine

Preserve this project's working action/axis bindings. Press Left Shift to request sprint; release it to return to walk. Crouch and ladder states suppress sprint. Walk 500 cm/s is the existing baseline; sprint 750 cm/s is an editable game tuning choice, not a claimed military movement measurement. Five physical trials measured walk 500, sprint 750, release 500, crouch 235 and restored stand 500 cm/s. Binding and key mapping are verified in source/config; the measurement trials drive the same runtime sprint function rather than sending OS keyboard events. Final route trials also use sprint on both flights and through the furnished room.
