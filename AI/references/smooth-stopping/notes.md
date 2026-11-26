# Slow down smoothly

| Source | What was measured | Application in Echo Protocol |
|---|---|---|
| [Jaeger and Vanitchatchavan, ground reaction forces](https://pubmed.ncbi.nlm.nih.gov/1400524/) | People increased braking and reduced the push from the trailing step. | Reduce forward speed continuously when movement keys are released. |
| [Jian and co-authors, body trajectory and force plates](https://www.sciencedirect.com/science/article/pii/0966636293900383) | Most speed reduction came late in the stopping sequence. | Preserve a brief transition, then settle all the way to rest. |
| [Bishop and co-authors, stopping at three cadences](https://pubmed.ncbi.nlm.nih.gov/11911976/) | The lead leg supplied increased braking during planned stops. | Keep the existing movement solver and ground collision active while decelerating. |
| [Kwon and co-authors, planned and unexpected stopping](https://doi.org/10.3390/app13127323) | Planned and unplanned stops differed in time and step length. | Use a short, predictable game stop. A wall can still stop the capsule immediately. |
| [Perry and co-authors, walking to a marked stopping area](https://pubmed.ncbi.nlm.nih.gov/11532244/) | Stopping relied on stable contact and step placement. | Bound post-release travel so the player can stop precisely at doorways. |

At a full 2.7 m/s standing walk, aim for 0.20–0.32 seconds and 22–44 cm after releasing W. Those are game tuning targets. They leave room for a visible stop while keeping control in the mansion. Crouching and releasing Shift from a full sprint keep their own response.
