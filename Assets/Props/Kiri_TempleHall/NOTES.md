# Kiri_TempleHall

Temple hall for three of the 4 temple courts, after Maaz's photos. The biggest court gets `Kiri_GrandTemple` instead.

- 50.0 x 42.0 x 39.3 studs, front -Y; platform 14.00 x 11.76 m, the roof stays inside it. White plaster, brown wood, railed veranda, wooden front steps 21 studs wide. A second, red-brown version was dropped (Maaz chose this one); it is in commit `a941804`.
- **Spots (answered 2026-12-23):** `temples[1]` to `temples[3]` in `kirigaoka_buildings.json`: middles at (2766.6, -2318.4), (2423.4, -946.8) and (3346.6, -2374.3). The last one is tight: 33.6 studs free from its middle, and the hall's corners reach 32.7.
- **Parts:** `Body` (box collider, shared Kirigaoka sheet), `Windows` (neon: doors, windows, two hanging lanterns).
- **Sheet:** use `Kirigaoka_Sheet_B.png` (warmer wood); the previews of the draft show it. The default sheet and C also fit.
- No name board. Offering box and bell rope added as the handover asks.
- The box collider covers the steps and veranda: players can't walk up. Set `precise` on `Body` if they should.
- **Night:** lanterns and the glow under the roofs: `../Kiri_Lantern_Temple/NOTES.md`.
- Not tested in Roblox yet (scale, facing, SurfaceAppearance, glow).
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.
