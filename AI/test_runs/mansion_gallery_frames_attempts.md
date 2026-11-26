# Frame test correction history

Attempt 1, run 01 failed at the front hall floor join, X930 Y995. The source frame included a separate sill 2 cm above the finished floor. No run was counted as passing.

Fix applied to all gallery frame copies: remove only the separate sill island. Retain original jamb feet, header profile, UVs and source scale. Keep the shared original provider asset unchanged. Restart all five fresh runs from zero.

Attempt 2, run 01 stopped because the test tried to read editor-only license metadata during play. Unreal rejects that API during PIE. Corrected the test to verify the saved source and license before play, then match every runtime frame to those validated package paths. The asset manifest already showed CC0-1.0 and the correct provider URL for all six meshes. No level change for this test correction. Restarted five runs from zero.

Attempt 3, run 01 found 30 directional collision misses along the service frame seams. The measured width was correct, but thin provider faces needed collision from both sides. Enabled double-sided triangle collision on gallery-specific copies, added reverse-direction seam probes, and restarted all five runs from zero.
