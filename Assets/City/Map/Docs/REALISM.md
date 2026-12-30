# The ten steps of realism (owner, 29 Dec 2026)

The owner wants all map work from now on built on these ten points, step by step. Every map task says which of them it covers. **30 Dec: "utmost importance". Every task has a table with all ten, and every report answers each point.**

| # | Point | In Roblox | How we do it |
|---|---|---|---|
| 1 | Instancing | Yes, by itself, when mesh and pictures are the same | Few models, used often: same MeshId, one SurfaceAppearance prototype per look. Variety from size, turn and place, not from new pictures |
| 2 | PBR materials | Yes: `SurfaceAppearance` | Every model has colour, normal and roughness (metal where it is metal) |
| 3 | Weathering | Baked into the pictures | Worn edges, dirt in hollows, moss on top, rust and water lines, by height, slope and hollows; on the ground by material |
| 4 | Ambient occlusion | A little by the engine | Baked: darker in corners and hollows; crowns darker inside; soft dark ground under trunks and rocks (`ContactShadow`) |
| 5 | Water refraction | Yes: terrain water, at higher graphics levels. At low levels water turns opaque | A real bed under the water, shallow edges, clear water settings |
| 6 | Caustics | No | Imitated: a slowly moving light pattern on the bed in shallow water, near the camera only (`LakeLife.client.luau`) |
| 7 | Subsurface scattering | No | Imitated: petals and leaves get lighter, warmer colour where the sun is behind them (`LakeLife.client.luau`) |
| 8 | Wind simulation | `GlobalWind` moves terrain grass, particles and clouds, not mesh trees | Trees near the camera sway a little by a client script; petals and reeds follow the same wind (`LakeLife.client.luau`) |
| 9 | Volumetric light | No real one | Imitated: sun rays, haze (Atmosphere), soft light shafts between the crowns by day (`ForestLight.client.luau`) and under floodlights at night (`LightShafts.client.luau`) |
| 10 | Global illumination | No | Imitated: sky and ground colours in the ambient light, a few weak warm fill lights without shadows (`ForestLight.client.luau`) |

Limits that stay: phones first. Each step is measured at graphics level 21 and 3; below 50 fps at level 3 the newest effect is reduced first. Lighting that `src/` sets (`LightingService`) isn't changed by map tasks.
