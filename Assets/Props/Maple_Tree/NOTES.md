# Maple_Tree
Japanese maple (momiji). Japanese maple after Maaz's photos: twisting trunk that forks low, flat drooping tiers. V1 broad cone, V2 low and wide, V3 taller. Colour maps red (default), orange and green.

Colours: Maple_Leaves.png is red. Maple_Leaves_Orange.png and Maple_Leaves_Green.png fit the same leaves: swap one in for ColorMap (studio.json, ColorMapVersions).

Shared code: `../_Trees/kit.py`. Crown = separate foliage masses on branches; every card is a whole painted twig. Normals point up and out of each mass.
Only `Trunk` (the straight lower part) collides; roots, limbs and leaves do not. Leaf cards are one-sided: set DoubleSided in Studio (studio.json).
LOD files (`_LOD.fbx`) are for trees far from the road. Textures are painted by build.py; nothing is taken from the photos.
Not tested in Roblox yet.
