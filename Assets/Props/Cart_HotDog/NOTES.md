# Cart_HotDog

Hot dog cart. No picture was given: designed for this set, look approved by Maaz. It stays in one place.

- **Size, measured on the FBX:** 9.5 wide x 8.4 deep x 11.2 high in studs = 2.67 x 2.34 x 3.13 m. The counter is about 3.4 studs high.
- **Front:** the customer side is -Y in Blender. **Pivot:** middle of the base, on the ground.
- **Triangles:** 4,004: `Base` 1,012, `Top` 2,556, `Light` 258, `Lantern` 178. No far version (LOD). The factory's budgets have no class for food carts; the limit in `prop.json` was set for this model.
- **What cars and players hit:** `Base`, one box 9.4 x 3.8, 3.5 high (studs). Roof, posts, food and lanterns are not solid.
- **Night:** `Lantern` and `Light` are Neon and glow all the time; each has one real light, two per cart (`studio.json`). If they should follow the day/night switch, tag both `StreetLight` and set the Color3 attribute `NeonColor` to the part's own colour.
- **Words:** simple Japanese food words. `Cart_Sheet_Plain.png` is the same sheet without words: use it as the ColorMap instead of `Cart_Sheet.png`.
- **Textures:** all Cart_* models share the same `Cart_Sheet*.png` files: upload them once. `Cart_HotDog_Palette*.png` is not needed in Roblox.
- Not tested in Roblox or on a phone yet (scale, collision, brightness).
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.
