# Sakura_Tree_B
Cherry tree after Maaz's photos, to compare with Sakura_Tree. cherry blossom tree after Maaz's photos, light enough to line streets. Thick trunk with surface roots, dark limbs seen from below, wide dome of separate blossom masses. V1 wide dome, V2 taller, V3 low and spreading. Compare with Sakura_Tree.

Shared code: `../_Trees/kit.py`. Crown = separate foliage masses on branches; every card is a whole painted twig. Normals point up and out of each mass.
Only `Trunk` (the straight lower part) collides; roots, limbs and leaves do not. Leaf cards are one-sided: set DoubleSided in Studio (studio.json).
LOD files (`_LOD.fbx`) are for trees far from the road. Textures are painted by build.py; nothing is taken from the photos.
Not tested in Roblox yet.
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.

- **Paler blossoms (29 Dec, map Claude):** `Sakura_B_Leaves_Soft.png` and `Sakura_B_Leaves_Pale.png` are colour versions of `Sakura_B_Leaves.png` for the sakura forests, as real cherry blossom is nearly white. Same layout; normal and roughness maps stay the same. Made by script; a new build of the tree does not make them again.
