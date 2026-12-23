# Cart_IceCream

Ice cream cart. No picture was given: designed for this set, look approved by Maaz. It stays in one place.

- **Size, measured on the FBX:** 9.8 wide x 5.3 deep x 12.3 high in studs = 2.73 x 1.49 x 3.44 m. The counter is about 3.4 studs high.
- **Front:** the customer side is -Y in Blender. **Pivot:** middle of the base, on the ground.
- **Triangles:** 4,516: `Base` 995, `Top` 3,128, `Light` 213, `Lantern` 180. No far version (LOD). The factory's budgets have no class for food carts; the limit in `prop.json` was set for this model.
- **What cars and players hit:** `Base`, one box 8.2 x 4.0, 3.6 high (studs). Roof, posts, food and lanterns are not solid.
- **Night:** `Lantern` and `Light` are Neon and glow all the time; each has one real light, two per cart (`studio.json`). If they should follow the day/night switch, tag both `StreetLight` and set the Color3 attribute `NeonColor` to the part's own colour.
- **Words:** simple Japanese food words. `Cart_Sheet_Plain.png` is the same sheet without words: use it as the ColorMap instead of `Cart_Sheet.png`.
- **Textures:** all Cart_* models share the same `Cart_Sheet*.png` files: upload them once. `Cart_IceCream_Palette*.png` is not needed in Roblox.
- Not tested in Roblox or on a phone yet (scale, collision, brightness).
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.
