# Guest gallery paint and light study

The requested pass covers the ceiling paint, wall paint and usable gallery light. The room remains a 24 by 3 metre route, with all eight existing framed openings. No floor-plan or door clearance change is part of this pass.

Five existing credited residential photographs in sources.json guide the finish. Benedict Canyon shows soft daylight on quiet pale soffits. Trigg shows shaded white plaster retaining shape without dark mottled patches. OSKLO separates dark joinery from calm plaster. Stradella shows warm neutral surfaces and restrained concealed light. L019 uses a limited white wall, wood and stone palette with continuous upper-floor junctions. These photos are for study only and remain outside Content.

Fresh primary project checks before construction include these galleries and their photographs.

- https://www.stephanmarialang.com/works/l019/
- https://normcph.com/project/waterfront-house/
- https://normcph.com/project/vigi-house/
- https://www.johnpawson.com/works/house/
- https://www.johnpawson.com/works/gallery

## Starting differences, biggest first

| Rank | Real rooms | Starting game | Change |
| --- | --- | --- | --- |
| 1 | White or pale paint with fine tactile variation. | The coarse White Plaster 02 scan reads as aged mottled render at full strength. | Retain the scan inputs but reduce albedo contrast and normal relief in gallery-specific instances. Keep a matte roughness response. |
| 2 | Outdoor detail remains legible through bright openings. | Automatic exposure amplifies the dim gallery and turns the openings white. | Use a fixed photographic exposure and balance actual sunlight and fixtures against it. |
| 3 | Useful room depth, with gentle ceiling and wall shadows. | Thick global haze washes out the far end. | Keep distant exterior haze but reduce its density and start it beyond the gallery. |
| 4 | Actual light fittings explain the light pattern. | No gallery fittings or dedicated room lights. | Reuse native-size slim mounted Poly Haven fixtures with downward shadow-casting light sources. No luminous placeholder planes or boxes. |

## Material decision

M_Surface_Master currently exposes texture size, world XY mapping and dirt blend, with raw diffuse, normal and roughness outputs. The installed pilot's attempted macro controls do not exist on that master. Add colour, normal and roughness contrast controls to the existing master, each defaulting to 1 so other instances keep their current output. Give the gallery its own ceiling and wall instances. The ceiling retains 10% diffuse variation and 8% normal relief; the walls retain 16% and 13%. Roughness retains 12% scan variation around matte means of 0.86 and 0.80. The warm-white reflectance values are parameters, and the Poly Haven scan continues to supply real surface variation. Nothing is replaced by a textureless default material.

The original 2K White Plaster 02 colour, DirectX normal and linear roughness textures are reused. No new source textures are invented or generated. The source material and other room instances are retained. Back up the master and map before editing.

## Fixture and light decision

The official Poly Haven API request for Modern Ceiling Lamp 01 returned HTTP 403. No account is needed for the installed alternative. Reuse Mounted Fluorescent Lights A, a slim 91.22 by 4.02 by 3.54 cm real provider fitting. Its slim form can serve as a contemporary linear retrofit fixture. Set eight at 3 m centres along the circulation line, at native scale with their tops touching the ceiling. Add downward rect lights at the diffuser face, with shadows and warm-white 3500 K output. Fix exposure, lower bloom and clear the close-range fog. Review actual rendered images before accepting the light.

## Verification

Each material step gets five fresh real-character walkthroughs and parameter/source checks. Lighting gets five fresh rendered image sets and the same full gallery walking and gap checks. Measure clipped white pixels, dark pixels and floor readability in matched views. Judge the saved pictures visually as well. These are scoped material and lighting checks; final furniture, adjoining rooms and door leaves remain separate work.


## Final tuning after the rendered trial

The initial 1100 lm / 3500 K / ISO400 combination recovered the exterior but left the floor too dark. It was rejected. The accepted setup uses 4000 lm per fixture, 4000 K, fixed ISO800 / 1/60 s / f4 (EV100 6.9069). Five fresh rendered sets pass the clipping and floor-readability checks, paired with five actual Character walks. The earlier trial and its metrics are retained.
