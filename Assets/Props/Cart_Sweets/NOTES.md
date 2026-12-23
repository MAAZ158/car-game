# Cart_Sweets

Dessert cart after pictures 14-17: buns, mochi, waffles, parfaits. Own drawings and plain food words instead of the logos in the pictures. It stays in one place.

- **Size, measured on the FBX:** 11.6 wide x 5.5 deep x 9.6 high in studs = 3.25 x 1.55 x 2.68 m. The counter is about 3.4 studs high.
- **Front:** the customer side is -Y in Blender. **Pivot:** middle of the base, on the ground.
- **Triangles:** 5,047: `Base` 908, `Top` 3,918, `Lantern` 180, `Light` 41. No far version (LOD). The factory's budgets have no class for food carts; the limit in `prop.json` was set for this model.
- **What cars and players hit:** `Base`, one box 9.2 x 3.9, 3.4 high (studs). Roof, posts, food and lanterns are not solid.
- **Night:** `Lantern` and `Light` are Neon and glow all the time; each has one real light, two per cart (`studio.json`). If they should follow the day/night switch, tag both `StreetLight` and set the Color3 attribute `NeonColor` to the part's own colour.
- **Words:** simple Japanese food words. `Cart_Sheet_Plain.png` is the same sheet without words: use it as the ColorMap instead of `Cart_Sheet.png`.
- **Textures:** all Cart_* models share the same `Cart_Sheet*.png` files: upload them once. `Cart_Sweets_Palette*.png` is not needed in Roblox.
- Not tested in Roblox or on a phone yet (scale, collision, brightness).
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.
