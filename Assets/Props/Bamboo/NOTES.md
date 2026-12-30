# Bamboo
Tall bamboo for Bamboo Lane, after Maaz's sheet and his photo of a path that closes overhead.

| Variant | What | Size in studs | Triangles (LOD) |
|---|---|---|---|
| V1, V2 | single stalk, straight and leaning | 45 high | 176 (42) |
| V3 | clump of 13 stalks, 12 wide at the ground | 45 high, 23 wide | 1,716 (416) |
| V4, V5 | roadside clumps that arch towards -Y, over the road | 80 high, 36 wide, 61 deep | 2,354 (462) |
| V6 | tall straight clump, looks right from every side | 80 high, 34 wide | 2,112 (504) |

Dry yellow stalk: V1 or V2 with `Bamboo_Stalk_Dry.png` and `Bamboo_Leaves_Dry.png` as colour maps (normal and roughness maps stay).

## Placing it on Bamboo Lane (idea, the owner decides)
- The lane is 64 studs wide and about 2,270 long (`roads.json` on `map-v2`). The 45-stud bamboo cannot close over it, so V4 to V6 are 80 high.
- Row at the road: pivots about 42 studs from the road's centre line, behind the guard rails, one clump every 20 studs, V4 and V5 in turn, -Y towards
  the road, turned up to 7 degrees and scaled 0.94 to 1.04. The best look mixes in V6 for every third clump. Behind it one or two rows of V3, scaled 1.15 to 1.5.
- The lowest leaves over the road hang 29 studs up. V6 alone leaves the sky open over a road this wide.
- **Leave free:** the `spur` expressway, whose road surface is 48 to 58 studs above the lane at about X 587 to 710 (keep the 80-stud clumps well away; the
  45-stud ones only where they stay under the deck), dealer plot D03 (about X -367 to -251, on the plot's side), and both junction mouths
  (west of about X -889, east of about X 1168).

## Leaf litter (31 Dec)
`Export/Bamboo_Litter.png` (painted by `litter.py`): fallen leaves for the ground and the lanes, as a Decal 7 to 15 studs wide.

## In Roblox
- Only `Trunk` (the lowest 3.6 m of the stalks) is solid, one hull per clump: cars hit the clump, nothing is solid over the road.
- Leaves: `AlphaMode` Transparency and `DoubleSided` as in `studio.json`.
- Use the `_LOD` files for clumps far from the road and for the back rows. In Blender 400 studs of lane with all rows came to about 265,000 triangles, or
  60,000 with only the LOD files. **Test one stretch on a phone before planting the whole lane.** If it is heavy: fewer back rows first, then `CastShadow` off on `Leaves`.

Leaf painter and cards: `../_Trees/kit.py`. The pictures are painted by build.py; nothing is taken from the photos. Not tested in Roblox yet.
