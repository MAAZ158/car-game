# Sakura_Fractal
Cherry tree grown by fractal branching (`build.py`): each branch runs on, bends through a noise field and forks into two or three thinner ones, six orders deep; thickness follows da Vinci's rule. Blossoms only at the ends, so the branches show from below. For the lake and the later sakura regions, beside `Sakura_Tree_B`.
- **V1** tall, for roads: no blossom below 3.5 m (12.5 studs) at size 1. **V2** leans far out over water, to +X in Blender, 7,730 triangles. **V3** very old, two trunks, 13,918: only for single trees (about five on the map).
- Light versions (`_LOD`) are the same trees with fewer pieces: 2,336 / 2,194 / 3,084.
- Parts `Trunk` (hull), `Branches`, `Blossom`. Bark pictures are those of `Sakura_Tree_B` (uploaded already); blossom pictures: `Sakura_Blossom/Export`.
- Checks passed, near and far. Not tested in Roblox.

**Ambient occlusion:** `build.py` counts how much blossom hides the sky above each spray; the most hidden third uses the dark half of the picture. Costs nothing in the game.

**30 Dec, new crowns:** small twigs in round clusters that point all ways (before: large flat sheets), blossom picture `Sakura_Blossom`. Branches unchanged.

**30 Dec, sakura polish:** the twigs turn their faces outwards to the viewer (`seen` in `_Trees/kit.py`) instead of up to the light: they lay flat and were seen edge-on from the road, as bright streaks. Same names, sizes and triangles, new files: upload them again.
