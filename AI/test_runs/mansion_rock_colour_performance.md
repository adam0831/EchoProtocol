# East service approach performance

Sampled the default Windows Development game in Unreal at Player Start. The launch requested a 1920 × 1080 window and the camera faced the service path. Used the last 240 frame times from a 720-frame capture to avoid the early load frames.

| Measure | Local result |
| --- | ---: |
| Mean | 3.47 ms |
| Median | 3.43 ms |
| 95th percentile | 4.78 ms |
| Frames per second from mean frame time | 288.3 |

The capture covers the current outdoor build at idle. [Raw capture](../../Saved/Profiling/CSV/Mansion-RockColour-Checkpoint.csv) · [Launch log](../../Saved/Logs/Mansion-RockColour-Review.log)
