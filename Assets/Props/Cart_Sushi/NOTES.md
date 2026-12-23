# Cart_Sushi

Sushi stall after Maaz's pictures 1-6: tiled roof, navy wave curtain, sushi on the counter, three benches. It stays in one place.

- **Size, measured on the FBX:** 11.7 wide x 8.0 deep x 9.8 high in studs = 3.28 x 2.23 x 2.74 m. The counter is about 3.4 studs high.
- **Front:** the customer side is -Y in Blender. **Pivot:** middle of the base, on the ground.
- **Triangles:** 3,010: `Base` 260, `Top` 2,273, `Lantern` 176, `Light` 73, `Seat_1` to `Seat_3` 76 each. No far version (LOD). The factory's budgets have no class for food carts; the limit in `prop.json` was set for this model.
- **What cars and players hit:** `Base`, one box 8.9 x 4.8, 3.3 high (studs), and the seats. Roof, posts, food and lanterns are not solid.
- **Seats:** The three benches are parts of their own. Their tops are 2.1 studs high, so they can become real seats.
- **Night:** `Lantern` and `Light` are Neon and glow all the time; each has one real light, two per cart (`studio.json`). If they should follow the day/night switch, tag both `StreetLight` and set the Color3 attribute `NeonColor` to the part's own colour.
- **Words:** simple Japanese food words. `Cart_Sheet_Plain.png` is the same sheet without words: use it as the ColorMap instead of `Cart_Sheet.png`.
- **Textures:** all Cart_* models share the same `Cart_Sheet*.png` files: upload them once. `Cart_Sushi_Palette*.png` is not needed in Roblox.
- Not tested in Roblox or on a phone yet (scale, collision, brightness).
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.
