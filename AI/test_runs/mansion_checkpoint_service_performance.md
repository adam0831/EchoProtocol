# East service approach performance

Sampled the default Windows Development game in Unreal at Player Start. The launch requested a 1920 × 1080 window and the camera faced the service path. Used the last 240 frame times from a 720-frame capture to avoid the early load frames.

| Measure | Local result |
| --- | ---: |
| Mean | 3.20 ms |
| Median | 3.07 ms |
| 95th percentile | 5.34 ms |
| Frames per second from mean frame time | 312.8 |

The capture covers the current outdoor build at idle. It establishes a local baseline for future rooms and combat tests. [Raw capture](../../Saved/Profiling/CSV/Mansion-East-Service-Checkpoint.csv) · [Launch log](../../Saved/Logs/Mansion-Live-Playtest-Windows.log)
