# Bush_Wild
Untrimmed bushes for mountain roads and under trees. V1 low and wide, 9 x 7.1 x 4 studs; V2 tall and leaning (towards +X), 5 x 3.8 x 6. Turn and scale copies.

**Colours** (swap one in for `ColorMap`; `ColorMapVersions` in studio.json). They fit every bush:
- `Bush_Sheet.png`: green leaves; the azalea's flower clusters are dark pink.
- `Bush_Sheet_LightFlowers.png`: the same with light pink clusters (only makes a difference on the azalea).
- `Bush_Sheet_DarkPink.png`, `Bush_Sheet_LightPink.png`: the whole bush in flower, a little green showing through.
- `Bush_Sheet_Maple.png`: red leaves, to go with Maple_Tree. Not for the azalea (its flowers stay pink).

**Upload each sheet once:** the files are byte-identical in Bush_Round, Bush_Azalea, Bush_Hedge and Bush_Wild.

One mesh, one material: a closed inner body with a dense leaf picture (no see-through), leaf cards on top, a few stems. Leaf cards are one-sided: set
DoubleSided in Studio (studio.json). No collision: cars drive through. No LOD: it is already light. How it is made: `../_Bushes/bush.py`.
Textures are painted by build.py; nothing is taken from the reference pictures. Not tested in Roblox or on a phone yet.
