# Gin_Flagship
Ginmon flagship store after the owner's picture, the first building made with the kit `_Building/building.py`. 16.80 x 15.68 x 20.70 m = 60 x 56 x 74 studs, front -Y, pivot at the foot.
- **Two street sides:** V1 has glass on the front and on **+x in Blender** (seen from the street: on the right; in Roblox the building's left, -X). V2 is the mirror image. Between neighbours take the variant whose glass side is free.
- **Rooms, real furniture:** ground floor showroom with two sports cars of our own, reception, sofas, plants; floor 1 boutique and lounge; floor 2 gallery and restaurant; floor 3 lounge and office. Windows are open frames without a pane. Players look in, they can't walk in.
- **Parts:** `Body` 2,648 triangles (box collision), `Panels` 20, `Rooms` 4,632, `Trim_Light` 642 (Neon 200, 120, 70). Total 7,942 / 7,944 of 8,000. Only `Body` has collision.
- **Rooms** may be left out or streamed out far away; it is more than half of the triangles.
- **Glow, by hand at import** (not in `studio.json`): `EmissiveMaskContent` = `Gin_Sheet_Emissive`, `Room_Sheet_Emissive`, `Deal_LightPanel_Emissive`. Start with strength 0.4 by day and 1 at night, tint 255, 214, 158. Without it the rooms are dark at night.
- **Textures are shared by all kit buildings,** upload once: `Gin_Sheet`, `Room_Sheet`; `Deal_LightPanel` is already in Roblox. `Gin_Flagship_Palette` is not needed.
- Checks passed, not tested in Roblox or on a phone. Red carpet comes from the map script.
