# bounce references

| Source | What it shows |
|---|---|
| [Cornell physical test room](https://bowers.cornell.edu/cornell-box) | Surfaces receive reflected light as well as direct light. |
| [Epic Lumen implementation](https://www.unrealengine.com/tech-blog/unreal-engine-5-goes-all-in-on-dynamic-global-illumination-with-lumen) | Diffuse interreflection lights surfaces that cannot see a source. |
| [Epic Lumen setup](https://dev.epicgames.com/documentation/unreal-engine/lumen-global-illumination-and-reflections-in-unreal-engine) | Lumen handles both indoor interreflection and exterior skylight. |
| [Epic cache details](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine) | The cache stores surface information for indirect lighting. |
| [Twinmotion physical example](https://dev.epicgames.com/documentation/twinmotion/lumen-global-illumination-overview) | The sample setups show light reaching nearby shaded surfaces. |

Check that bounced light brings out the shaded reception hall. The reference in this test temporarily disables the existing Lumen bounce without saving a change.
