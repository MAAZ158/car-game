# Cart_Oden

Oden (hot skewers) push cart after pictures 10-13. The snow and the wreaths in the pictures were left out. It stays in one place.

- **Size, measured on the FBX:** 11.0 wide x 6.7 deep x 9.1 high in studs = 3.07 x 1.88 x 2.55 m. The counter is about 3.4 studs high.
- **Front:** the customer side is -Y in Blender. **Pivot:** middle of the base, on the ground.
- **Triangles:** 3,941: `Base` 952, `Top` 2,414, `Light` 395, `Lantern` 180. No far version (LOD). The factory's budgets have no class for food carts; the limit in `prop.json` was set for this model.
- **What cars and players hit:** `Base`, one box 9.8 x 4.4, 3.4 high (studs). Roof, posts, food and lanterns are not solid.
- **Night:** `Lantern` and `Light` are Neon and glow all the time; each has one real light, two per cart (`studio.json`). If they should follow the day/night switch, tag both `StreetLight` and set the Color3 attribute `NeonColor` to the part's own colour.
- **Words:** simple Japanese food words. `Cart_Sheet_Plain.png` is the same sheet without words: use it as the ColorMap instead of `Cart_Sheet.png`.
- **Textures:** all Cart_* models share the same `Cart_Sheet*.png` files: upload them once. `Cart_Oden_Palette*.png` is not needed in Roblox.
- Not tested in Roblox or on a phone yet (scale, collision, brightness).
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.
