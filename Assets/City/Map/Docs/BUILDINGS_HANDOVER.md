# Handover: Kirigaoka buildings (stage M4), version 2

**What changed on 22 Dec, 17:00:** the owner approved a new layout: buildings line every street, and the middles of the blocks are parks, yards and temple courts.
- **Dropped:** `Kiri_BackHouse` and `Kiri_CarPark`. Don't build them.
- **New, for Maaz's agent:** `Kiri_TempleHall` and `Kiri_PlayerHome`.
- **Done:** `Kiri_Shop` and the shared sheet. Maaz's agent can start now.
- No other size changed.

Written 22 Dec 2026 by the map Claude, for the **two agents** that make the building models: one works for the owner, one for Maaz. This file is complete on its own: the briefs are in section 12.

## 1. Your job
You are in charge of designing and generating **your half** of the building models (see "Who builds what") for **Kirigaoka**, a hillside old town in a Roblox car-stealing game. It's based on Yanaka in Tokyo. The map, streets and house positions are finished. **You make the buildings; you don't place them.**

The owner's complaint about the placeholder boxes was that they "look really plain and basic". So the goal is **detail that shows from a car at street level**, at a low cost for phones.

**Done means:** all the models on your list are approved, exported and pushed to `props`, with their catalog rows and notes.

### Who builds what
| Owner's agent (4) | Maaz's agent (5) |
|---|---|
| 1. `Kiri_Shop` (done) | 1. `Kiri_ModernHouse` |
| 2. `Kiri_RowHouse` | 2. `Kiri_Storehouse` |
| 3. `Kiri_CornerStore` | 3. `Kiri_Apartment` |
| 4. `Kiri_OldHouse` | 4. `Kiri_PlayerHome` |
| **and the shared texture sheet** (done) | 5. `Kiri_TempleHall` |

If you don't know which agent you are, ask. **Never build or edit a model on the other list.**

| Who | Does what |
|---|---|
| **Owner** | Approves the look of all 9, photos for his 4 |
| **Maaz** | Photos for his 5, imports all 9 into Roblox Studio |
| **The two agents** | Design, model, texture, check, export |
| **Map Claude** | House positions, foundations, street poles and lanterns |

## 2. Start here
1. Work on branch **`props`** of `github.com/MAAZ158/car-game`. On the owner's laptop that is the `Props/` worktree. On Maaz's PC, check it out in its **own folder** (a git worktree), so the map work on `map-v2` isn't disturbed. If Blender or a factory script doesn't run there, report it and stop.
2. Read these before anything else:
   - `Assets/Props/_Pipeline/README.md` (the factory: `prop.json`, `build.py`, checks, outputs)
   - `.claude/skills/prop/SKILL.md` (the `/prop plan` and `/prop build` flow)
   - `Streetlight_Single` and `Sakura_Tree` in `Assets/Props/` (finished examples)
3. If the owner gives you the preview images (`Kirigaoka_1` to `_6`), they show **size, layout and mood only**. Don't copy their style: they are plain boxes. You can start without them.
4. For each building on **your** list, make the folder `Assets/Props/_Inbox/<Name>/` and save its brief from section 12 there as `brief.txt`. **The photos still have to be added** (section 8).

**If this file and the factory README disagree, the README wins.** Tell the owner about the conflict.

## 3. What you decide, and what you don't
**You decide:** the design of each building, how to split the geometry, the colours, and small details.

**Ask the owner first:**
- anything that changes a footprint in section 5 (positions are already calculated from them)
- going over a triangle limit
- changing the factory's existing checks

**Never:**
- touch `src/`, `Assets/Cars/`, `Assets/City/`, or any other branch
- open Roblox Studio or edit the game place
- use real brands, real shop names, logos, or names of real temples
- put account names, IDs or emails in files (the repo is public)
- loosen a check to make it pass

## 4. Approvals
The factory's own flow stays: `/prop plan <Name>` makes a draft and a check sheet, the owner corrects it, and `/prop build <Name>` approves it.

The owner approves the look of all 9. For Maaz's models, Maaz sends him the check sheet and types `/prop build` after his yes.

**Order**
1. The texture sheet and `Kiri_Shop` are done. They set the style: look at the shop's previews before you design anything.
2. **Both agents work at the same time now**, each down its own list.
3. **Street test:** the shopping street is being built with plain boxes where a model is missing. Each finished model replaces its boxes, so push every building as soon as it's approved. The owner drives the street and tests it on a phone. Triangle limits may change after this.

### Two agents on one branch
- Run `git pull --rebase origin props` before you start a model and again before you push.
- Commit only your own model's folder and previews, plus your lines in `CATALOG.md` and `PROGRESS_ASSETS.md`. If those two files conflict, **keep both sides**.
- **Only the owner's agent edits `_Pipeline/` and the texture sheet.** If Maaz's agent needs a new strip or a fix there, it writes down exactly what, and Maaz passes it on.
- Never force-push.

## 5. The buildings
Metres, Z up. **Footprint** means the walls at ground level. Height includes the roof. 1 stud = 0.28 m.

| # | Name | What | Width × depth | Height | Max triangles | Used |
|---|---|---|---|---|---|---|
| 1 | `Kiri_Shop` | Shop below, home above, fabric awning | 5.60 × 8.40 | 7.0 | 2,000 | 348 |
| 2 | `Kiri_RowHouse` | Two-storey wooden row house (machiya) | 5.60 × 9.52 | 6.7 | 1,200 | 260 |
| 3 | `Kiri_CornerStore` | Small convenience or liquor store | 7.84 × 7.84 | 6.2 | 2,000 | 171 |
| 4 | `Kiri_OldHouse` | Old house behind a garden wall with a gate | 8.40 × 8.40 | 6.2 | 1,400 | 169 |
| 5 | `Kiri_ModernHouse` | Narrow modern house, three floors | 6.72 × 7.84 | 8.1 | 900 | 228 |
| 6 | `Kiri_Apartment` | Small apartment block, three floors | 12.88 × 8.96 | 9.5 | 1,600 | 64 |
| 7 | `Kiri_Storehouse` | White plaster storehouse (kura) | 5.04 × 6.72 | 6.2 | 600 | 93 |
| 8 | `Kiri_PlayerHome` | Small home with an open garage or carport; players start here | 9.52 × 8.40 | 6.0 | 1,500 | 10 |
| 9 | `Kiri_TempleHall` | Buddhist-style temple hall on a low stone platform, big curved tiled roof | 14.00 × 11.76 | 11.0 | 6,000 | 4 |

**Later, not yet:** a temple gate and a bell tower. The map Claude will confirm those sizes first.

### Space around the walls
Neighbours stand as little as **0.22 m** apart, and streets are close.

| Side | How far you may go past the footprint |
|---|---|
| Left and right (eaves, pipes, AC units) | 0.10 m |
| Back | 0.40 m |
| Front, below 2.3 m: **Shop** (stalls, signs) | 0.75 m |
| Front, below 2.3 m: all others (steps, pots, meters) | 0.40 m |
| Front, above 2.3 m (awnings, balconies, eaves) | 1.70 m |

The 0.10 m side limit applies to every building except the temple hall, which stands alone. For the hall, the footprint is the stone platform and **the roof must stay inside it**. In the preview images the roofs stick out further; don't copy that.

`Kiri_OldHouse` and `Kiri_PlayerHome`: the garden wall, carport and paving are part of the footprint.

## 6. Technical rules for these buildings
- **Front faces −Y** (`"front": "-Y"`).
- **Pivot:** use `"pivot": "foot"`. It centres on the lowest points, so awnings don't shift it. For that to work, **only the walls touch z = 0**. Stalls, steps and pots start at z = 0.02 or higher and touch the building.
- **No foundation.** The hill slopes, so the map Claude puts a plain block under every building. Your walls end flat at z = 0.
- **`size_m` is the full bounding box**, awnings and eaves included. The factory checks it within 5 %, so work it out from your design, not from the footprint table.
- **At most 3 parts per building:**
  - `Body`: walls, roof, doors, frames, signs (one material, the shared texture below)
  - `Windows`: the glass that glows at night (`"neon": true`)
  - `Awning`: only on Shop and Corner Store
- **Collision:** `box` for `Body`, `none` for `Windows` and `Awning`. For the player home and the old house the open space must stay usable, so use `precise` there.
- **`kind`:** `hard`. **`tags`:** `["KiriBuilding"]`.
- Roblox lowers distant detail by itself, so set `lod_triangles` to `null`.

### One shared texture (important for phones)
**The owner's agent makes this with `Kiri_Shop`; Maaz's agent only uses it.** It must include the strips for all 9 buildings from the start.

Every building uses the **same** 1024 px texture sheet, `Kirigaoka_Sheet.png`, plus its normal and roughness maps. That way the game loads it once.
- Put the generator in `_Pipeline/lib.py`, since several props need it. It must write an identical file for every building.
- Lay it out as **horizontal strips** that repeat sideways: roof tiles, dark planks, light planks, cream plaster, white plaster, concrete, wooden lattice, sliding doors, shutters, metal, railings, diagonal storehouse tiles, asphalt with a white line, sign boards.
- Roof tiles need several rows. Split the roof into 2 or 3 bands that each use the same strip.
- Use the height channel of `lib.texture` so tiles, planks and lattice get real depth from the normal map. This is where most of the detail comes from.

### Colour versions
One model must look like several buildings. Buildings 1 to 6 in the table each get **3 colour versions of the sheet** (`Kirigaoka_Sheet_A`, `_B`, `_C`: different wood, plaster and roof tones). The mesh stays the same. The factory has no option for this yet: add the smallest opt-in setting that works, and record it in the README. Awnings are a plain light colour, so the game can tint them.

## 7. What makes them look good
Model the big shapes. Leave the fine detail to the texture.

**On every front:**
- Depth: recess the windows and doors 0.10 to 0.15 m. Flat fronts are what looked plain.
- A clear roof edge: thick eaves, a ridge cap, and end tiles.
- Something small that breaks the symmetry: a meter box, a drainpipe, an AC unit, a pot.
- Light wear: darker wood near the ground, stains under windows.

**Per building:**
- **Shop:** open front with a lit interior wall, wooden display counters with crates, a striped or plain awning, a big blank sign board above it, a small vertical sign, lattice windows upstairs, one round lantern. Goods are simple shapes. Signs use invented words or simple symbols.
- **Row house:** dark wood, a lattice window by the door, a short tiled roof between the floors, a fabric door curtain (noren), a lattice across the upper floor, plant pots.
- **Corner store:** wide lit windows, flat coloured band above, sliding glass doors, 2 vending machines, a bin, a rooftop box sign.
- **Old house:** plaster garden wall with a tiled top, a small roofed gate, a tree top showing over the wall (simple shapes), the house set back.
- **Modern house:** plain light walls, a garage door, two small balconies, an AC unit, a meter box. Quiet on purpose.
- **Apartment:** outdoor walkways with railings, 4 doors per floor, an outside staircase, a roof water tank.
- **Storehouse:** thick white walls, a dark base with a diagonal tile pattern (texture), a small high window with heavy shutters.
- **Player home:** a small, friendly two-storey house on one side and an open carport on the other. The carport opens to the front and fits a car: at least 2.8 m wide, 5.5 m deep and 2.2 m high, with nothing on the ground in the way. A warm porch light, a mailbox, a low wall.
- **Temple hall:** the landmark. A large sweeping roof with upturned corners, thick wooden posts, wide steps at the front, sliding lattice doors that glow, a rope and an offering box. No real temple's name or crest.

**Colours:** dark brown wood, cream plaster and grey-blue roof tiles overall. Bright colours only on awnings, curtains, signs and vending machines. The game has a day-night cycle, so check that the windows look right glowing.

## 8. Reference photos
Each building needs one **three-quarter view** (required), and if possible a straight front view and a close-up of the wood, roof or window. If a folder has no photo, ask for it before planning. Photos are for reference only; don't use them as textures.

Useful searches:
- Shop: "Yanaka Ginza shop front", "shotengai old shop"
- Row house: "machiya facade", "Yanaka wooden house"
- Corner store: "Japanese corner liquor store", "old tobacco shop Japan"
- Old house: "Japanese house garden wall gate"
- Storehouse: "kura storehouse namako wall"
- Modern house: "narrow house Tokyo exterior"
- Apartment: "Japanese apartment exterior walkway"
- Player home: "Japanese house carport"
- Temple hall: "small Buddhist temple hall Japan", "Yanaka temple"

## 9. Before you call a building finished
- [ ] Every factory check passes, with no `STOP` and every `CHECK` line explained
- [ ] Walls at ground level match the footprint in section 5 to within 2 cm
- [ ] Nothing passes the limits in "Space around the walls"
- [ ] At most 3 parts, and within the triangle limit
- [ ] The texture sheet is byte-identical to the other buildings' sheet
- [ ] Looked at from eye level at 13 m next to the reference: say honestly what still looks weak
- [ ] No brands, real names or readable real words

## 10. Report after each building
Keep it short: name, size in studs, parts, triangles, checks, what still looks weak, commit hash. The factory also adds the `CATALOG.md` row, `NOTES.md` and the `PROGRESS_ASSETS.md` entry.

**For `Kiri_Shop` only,** add this note for Maaz: "Test import: confirm the scale (1 stud = 0.28 m), that the front faces the right way, and that the texture and glow arrive." Orientation in Studio has not been tested for buildings yet.

## 11. Open points
- **Triangle limits** are my estimate. At these numbers the whole district is about 1.9 million triangles if everything loads at once, which is a lot for phones. The street test in section 4 decides whether they go down.
- **House positions** are on the `map-v2` branch (`Assets/City/Map/Data/kirigaoka_buildings.json`). You don't need them.
- Street poles, lanterns across the street and vending machines standing alone are separate props, not part of this job.

## 12. Briefs
Save each block as `Assets/Props/_Inbox/<Name>/brief.txt`. Only make the ones on your list.

### Owner's agent

**`Kiri_Shop`**
```text
what: small old Japanese shop with a home above it, open front, fabric awning
where: Kirigaoka shopping street
size: walls 5.60 m wide, 8.40 m deep, about 7.0 m tall with the roof
colours: dark brown wood, cream plaster upstairs, grey-blue roof tiles; awning plain and light so it can be tinted
glows: the shop interior, the upstairs windows, one lantern
cars hit it: yes
variants: 1
notes: see the handover, sections 5 to 7. Max 2,000 triangles, 3 parts. Blank or invented signs only.
```

**`Kiri_RowHouse`**
```text
what: two-storey wooden row house (machiya) with lattice windows
where: Kirigaoka back lanes and shopping street
size: walls 5.60 m wide, 9.52 m deep, about 6.7 m tall with the roof
colours: dark brown wood, cream plaster, grey-blue roof tiles, one bright door curtain
glows: the windows behind the lattice
cars hit it: yes
variants: 1
notes: see the handover, sections 5 to 7. Max 1,200 triangles, 2 parts. Used 420 times, so keep it light.
```

**`Kiri_CornerStore`**
```text
what: small Japanese corner store with wide lit windows and 2 vending machines
where: Kirigaoka street corners and avenues
size: walls 7.84 m wide, 7.84 m deep, about 6.2 m tall
colours: cream or grey walls, one coloured band above the windows, red and white vending machines
glows: shop windows, vending machine fronts, the box sign
cars hit it: yes
variants: 1
notes: see the handover, sections 5 to 7. Max 2,000 triangles, 3 parts. No real brands or logos.
```

**`Kiri_OldHouse`**
```text
what: old Japanese house set back behind a plaster garden wall with a small roofed gate
where: Kirigaoka back lanes and temple quarter
size: whole lot 8.40 m wide, 8.40 m deep, about 6.2 m tall with the roof
colours: cream plaster, dark wood, grey-blue roof tiles, green tree top over the wall
glows: the windows
cars hit it: yes
variants: 1
notes: see the handover, sections 5 to 7. Max 1,400 triangles, 2 parts. The wall and garden are inside the footprint.
```

### Maaz's agent

**`Kiri_ModernHouse`**
```text
what: narrow modern Japanese house, three floors, garage door and small balconies
where: Kirigaoka avenues and lanes
size: walls 6.72 m wide, 7.84 m deep, about 8.1 m tall
colours: light grey, white or beige walls, dark window frames, flat roof edge
glows: the windows
cars hit it: yes
variants: 1
notes: see the handover, sections 5 to 7. Max 900 triangles, 2 parts. Quiet on purpose.
```

**`Kiri_Storehouse`**
```text
what: white plaster storehouse (kura) with a tiled gable roof and a small high window
where: Kirigaoka back lanes and temple quarter
size: walls 5.04 m wide, 6.72 m deep, about 6.2 m tall with the roof
colours: white plaster, dark base with a diagonal tile pattern, grey-blue roof tiles
glows: the small window, faintly
cars hit it: yes
variants: 1
notes: see the handover, sections 5 to 7. Max 600 triangles, 2 parts.
```

**`Kiri_Apartment`**
```text
what: small Japanese apartment block, three floors, outdoor walkways with railings, outside staircase
where: Kirigaoka wide avenues
size: walls 12.88 m wide, 8.96 m deep, about 9.5 m tall
colours: beige, cream or light brown walls, grey railings
glows: the windows beside the doors
cars hit it: yes
variants: 1
notes: see the handover, sections 5 to 7. Max 1,600 triangles, 2 parts. The walkways and staircase are inside the footprint.
```

**`Kiri_PlayerHome`**
```text
what: small two-storey Japanese home with an open carport, where players start
where: Kirigaoka, 10 spots in the street rows
size: whole lot 9.52 m wide, 8.40 m deep, about 6.0 m tall with the roof
colours: cream plaster, warm wood, grey-blue roof tiles, one friendly accent colour on the door
glows: the windows and a porch light
cars hit it: yes
variants: 1
notes: see the handover, sections 5 to 7. Max 1,500 triangles, 2 parts. The carport must fit a car (2.8 x 5.5 x 2.2 m) and stay open at the front.
```

**`Kiri_TempleHall`**
```text
what: small Japanese temple hall on a low stone platform with a big curved tiled roof
where: the middle of 4 temple courts in Kirigaoka
size: platform 14.00 m wide, 11.76 m deep, about 11.0 m tall
colours: dark red-brown wood, white plaster, grey-green or grey-blue roof tiles, grey stone
glows: the lattice doors
cars hit it: yes
variants: 1
notes: see the handover, sections 5 to 7. Max 6,000 triangles, 2 parts. The roof stays inside the platform's outline. No real temple's name or crest.
```

## 13. Starting prompts
**Owner's agent:**
> Read this handover. You are the owner's agent. Make the inbox folders and briefs for your 4 buildings, tell me which photos you need, then plan Kiri_RowHouse.

**Maaz's agent:**
> Read this handover. You are Maaz's agent. Check that Blender and the prop factory run on this PC, make the inbox folders and briefs for your 5 buildings, and tell me which photos you need. Kiri_Shop and the shared sheet are already on the props branch: use that sheet, and start with Kiri_ModernHouse.
