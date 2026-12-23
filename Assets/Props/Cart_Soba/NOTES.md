# Cart_Soba

Soba stand (the "noodles stand" on Maaz's list) after pictures 7-9: dark panelled counter, white shelf, blue curtain, two steel pots. The two stools are an addition. It stays in one place.

- **Size, measured on the FBX:** 9.9 wide x 8.5 deep x 10.0 high in studs = 2.76 x 2.39 x 2.80 m. The counter is about 3.4 studs high.
- **Front:** the customer side is -Y in Blender. **Pivot:** middle of the base, on the ground.
- **Triangles:** 2,999: `Base` 64, `Top` 2,331, `Lantern` 288, `Light` 12, `Seat_1` and `Seat_2` 152 each. No far version (LOD). The factory's budgets have no class for food carts; the limit in `prop.json` was set for this model.
- **What cars and players hit:** `Base`, one box 9.3 x 5.5, 3.6 high (studs), and the seats. Roof, posts, food and lanterns are not solid.
- **Seats:** The two stools are parts of their own. Their tops are 2.3 studs high, so they can become real seats.
- **Night:** `Lantern` and `Light` are Neon and glow all the time; each has one real light, two per cart (`studio.json`). If they should follow the day/night switch, tag both `StreetLight` and set the Color3 attribute `NeonColor` to the part's own colour.
- **Words:** simple Japanese food words. `Cart_Sheet_Plain.png` is the same sheet without words: use it as the ColorMap instead of `Cart_Sheet.png`.
- **Textures:** all Cart_* models share the same `Cart_Sheet*.png` files: upload them once. `Cart_Soba_Palette*.png` is not needed in Roblox.
- Not tested in Roblox or on a phone yet (scale, collision, brightness).
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.
