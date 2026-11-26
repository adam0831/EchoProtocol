# 1080p timing references

| Source | What it shows |
|---|---|
| [Epic CSV Profiler](https://dev.epicgames.com/documentation/unreal-engine/csv-profiler?application_version=4.27) | Per-frame capture provides raw milliseconds. |
| [Epic Stat Unit](https://dev.epicgames.com/documentation/unreal-engine/stat-commands-in-unreal-engine?lang=en-US) | Frame time is distinct from game-thread and GPU time. |
| [Epic Timing Insights](https://dev.epicgames.com/documentation/unreal-engine/timing-insights-in-unreal-engine) | Inspect the frame distribution over a selected sample. |
| [AMD Unreal optimization guide](https://gpuopen.com/learn/unreal-engine-performance-guide/) | Use steady repeated measurements to assess sustained performance. |
| [Intel Unreal optimization guide](https://www.intel.com/content/www/us/en/developer/articles/technical/unreal-engine-optimization-chapter-2.html) | Runtime samples differ from replay and should describe capture conditions. |

Measure 1080p at the real Player Start. Compare frame time with a 16.7 ms budget for 60 FPS. The 95th percentile is evaluated in five independent launches per step.
