# Sakura_Fractal
Cherry tree grown by fractal branching (`build.py`): each branch runs on, bends through a noise field and forks into two or three thinner ones, six orders deep; thickness follows da Vinci's rule. Blossoms only at the ends, so the branches show from below. For the lake and the later sakura regions, beside `Sakura_Tree_B`.
- **V1** tall, for roads: no blossom below 3.5 m (12.5 studs) at size 1. **V2** leans far out over water, to +X in Blender, 6,504 triangles. **V3** very old, two trunks, 11,804: only for single trees (about five on the map).
- Light versions (`_LOD`) are the same trees with fewer pieces: 1,616 / 1,474 / 2,364.
- Parts `Trunk` (hull), `Branches`, `Blossom`. Bark and blossom pictures are those of `Sakura_Tree_B`; **they are uploaded already, use those ids** (Sakura_Bark, Sakura_Leaves_Pale, Sakura_Leaves_Soft).
- Checks passed, near and far. Not tested in Roblox.

**Ambient occlusion:** `build.py` counts how much blossom hides the sky above each spray; the most hidden third uses the dark half of the picture. Costs nothing in the game.
