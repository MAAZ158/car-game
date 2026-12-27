# Nishi_StartLights
Drag race start light pole after the owner's picture (`NISHI_BUILDINGS.md` row 12). 0.84 x 0.84 x 3.64 m = 3 x 3 x 13 studs, pivot at the foot. Plain props factory (`quick.py`), own `Nishi_StartLights_Colours.png`.
- Steel post on a concrete foot, junction box, two cross bars at the top with staging bulbs (`Lamps`, warm white 255, 235, 200).
- Two columns of lamp housings, from the top: three amber, one green, one red. Each lens runs through its housing, so **the lamps look the same from both sides.**
- **Parts for the race script:** `Amber` (6 lenses, Neon 255, 168, 40), `Green` (2, Neon 40, 230, 76), `Red` (2, Neon 255, 40, 30). Switch them by `Transparency` or `Color` (e.g. dark grey when off); they are separate MeshParts.
- **Triangles:** 500 of 500. `Body` 180 (box collision), `Amber` 160, `Green` 48, `Red` 48, `Lamps` 64, no collision on the lamps.
- Simpler than the picture: six-sided lenses and square housings to stay within 500 triangles, no gussets or cable. Checks passed. Not tested in Roblox.
