Task: driving-26
Branch: rain (exists on origin)
Status: OWNER (on the owner's laptop)

# Neon on the wet road

The owner approved the rain and the street lamp reflections (2 Jan): "the game is mad smooth … we did a fantastic job on the rain." **Final: rain, wet road, lamp reflections.** One weak spot is left: the neon street shows two cyan streaks, while pink signs and big glowing windows leave nothing on the road. Read `Assets/Look/VFX_STANDARD.md`. Target for the colours: `Assets/Look/Rain/Target_Shine.jpg`. No new pictures.

## New (compiled, choice tested outside Studio, never run)
- Signs are chosen by direction: the strongest in each of 12 directions ahead, by size, colour and distance, so colour lies over the whole road. Shown ones are kept (`SIGN_KEEP`).
- Signs up to 90 studs wide count; a wide one gives a wide, weaker reflection (`SIGN_WIDE`).
- Shopfronts of the rebuilt Shinbaya (tag `TokyoShop`, attribute `Shop`) give a warm one. This laptop's file has the old Shinbaya without them.
- Concrete counts as wet ground; two checks per frame.

## Do
1. `game file.rbxl`, backup, Rojo for the local file only, merge `origin/rain`. Keep local ids, TestSave, DataService, wet materials. Never publish, upload nothing.
2. Play, night, Rain, neon street around (1725, 15, 915) and two more colourful streets. From the car, on foot, looking up and down the street.

| Check | Target |
|---|---|
| Colours | At least cyan, pink or violet, and orange together on the road, left and right |
| Sources | Every streak has a sign or window above it that fits its colour |
| Big glowing windows | Wide soft warm reflection, not a bar. If they still give none, print their class, tags, `NeonColor` and size and say what they are; a merged mesh for a whole building can't work |
| Moving at 60 and 200 | Glide; signs come and go softly, no flicker |
| Lamp street | Exactly as approved: one picture from the same place as in `2027-01-02_rain2` |
| Stand-in for the new shops | In Play only: 6 models with tag `TokyoShop` and attribute `Shop` (Vector3, 9 above the pavement) along a street: warm reflections appear |
| fps | Rain at the neon street before and after, three times alternating: no measurable loss |

3. Left over from driving-25, short: spray behind the moving car; tunnel, garage and bridge (dry, rain visible outside); setting "Rain" off and on; Low effects; getting wet a second time; spawn circle thin.
4. Tune `SIGNS`, `SIGN_WIDE`, `SIGN_ANGLE`, `GLOW_STRONG` for signs only. Weakest point first, then show. At most 60 minutes.

## Report
Checklist, numbers, pictures with the target beside them in `Assets/Previews/<date>_neon/`. `PROGRESS.md`, commit with `[task driving-26]`, push `rain`. Ids stay out of git.
