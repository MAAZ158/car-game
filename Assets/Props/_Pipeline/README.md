# Prop factory: reference images in, a Roblox-ready prop out

Same shape as the car factory (`Assets/Cars/_Pipeline/`), but nothing comes from Meshy: Claude Code writes one Blender script per prop
(`<Prop>/build.py`) that builds every part from nothing, and the pipeline checks, previews and exports it.

1. The owner drops reference images and a `brief.txt` into `Assets/Props/_Inbox/<Prop>/` (see "What to drop in the inbox").
2. **`/prop plan <Prop>`** → `prop.json`, a first `build.py`, a draft build in the Blender window and a check sheet. Nothing is exported or committed.
3. The owner looks at the sheet and writes corrections ("arm 20 % longer", "head rounder", "darker grey").
4. **`/prop build <Prop> <corrections>`** → that is the approval. Corrections applied, built, checked, exported, committed, pushed to `props`.
5. Maaz's PC pulls `props` and imports `<Prop>/Export/` the same way as a car export, then applies `Export/studio.json` (see "Studio side").

**In one go: `/quick`** (`.claude/skills/quick/SKILL.md`). The owner pastes a picture into Claude Code; it builds, checks, looks once, commits, pushes and opens
`Build/<prop>_look.jpg` on the screen. No inbox, no brief, no draft. Helpers: `quick.py` (closed solids, up to 16 colours or patterns in one part, hidden
joins made automatically) and `look.py` (day, night, back, close-up in one picture).

**Buildings in one go: `/building`** (`.claude/skills/building/SKILL.md`). `_Building/building.py` is a kit: the front is described as bays per floor, the rooms by theme
(showroom, boutique, lounge, office ...), and it makes walls, window frames, doors, glowing panels and real furniture. Shared textures, byte-identical for every building, upload
once: `Gin_Sheet` (marble, bronze) and `Room_Sheet` (all rooms), both with `_Emissive`, plus `Deal_LightPanel` of the dealerships. Example: `Gin_Flagship`.

## What to drop in the inbox
`Assets/Props/_Inbox/<Prop>/` (on the laptop: `D:\Claude\projects\Rblx car game\cars\Assets\Props\_Inbox\<Prop>\`):
- **Images** (jpg/png, any size): one **main view at three-quarters** (required). Helpful extras: straight **front**, **side**, **top**, and
  **close-ups** of details (a lamp head, a joint, a texture). Several different objects in one image are fine: say in the brief which one.
- **`brief.txt`**: copy `_Inbox/_TEMPLATE_brief.txt`. Every line is optional except the first.

## prop.json
```json
{
  "name": "Streetlight_Single",
  "notes": "single curved-arm streetlight, city streets (Ginmon, Midtown)",
  "kind": "hard",                       // hard | organic | foliage  (foliage = textured cards with see-through gaps)
  "size_m": [1.9, 0.4, 8.0],            // x, y, z bounding box in metres, within 5 %; or one [x, y, z] per variant (lib.SIZE is this variant's)
  "pivot": "foot",                      // foot = origin at the point that touches the ground (pole foot, trunk base); base_centre = centre of the footprint
  "front": "-Y",                        // the side that faces the road / the viewer
  "parts": [
    {"name": "Pole",  "material": "metal_dark", "collision": "hull"},
    {"name": "Light", "material": "lamp_warm",  "collision": "none", "neon": true, "light": {"type": "SpotLight", "face": "Bottom", "range": 45, "angle": 100, "brightness": 2}}
  ],
  "materials": {"metal_dark": {"colour": [0.18, 0.18, 0.2], "metal": 0.8, "rough": 0.45}, "lamp_warm": {"colour": [1, 0.94, 0.82]}},
  "triangles": 800,                     // total budget; every part also ≤ 20,000 (Roblox)
  "lod_triangles": null,                // or a number: build.py runs again with lib.LOD = True (its cheap version), exported as <Prop>_LOD.fbx
  "variants": 1,                        // n > 1: build.py runs n times with VARIANT = 1..n, exports <Prop>_V1.fbx …
  "tags": ["StreetLight"],
  "approved": false
}
```
Budgets by kind of prop: small street furniture ≤ 800, signs and gates ≤ 2,500, foliage ≤ 6,000 (LOD ≤ 1,500), buildings ≤ 15,000 split into
parts ≤ 2,048 studs on every axis.

**Material `"versions"`** (opt-in): a list of other colour maps that fit the same UVs, e.g. `"versions": ["Kirigaoka_Sheet_B.png", "Kirigaoka_Sheet_C.png"]`.
export.py copies them to `Export/` and studio.json lists them per part as `ColorMapVersions`: swap one in for `ColorMap`; the normal and roughness
maps stay the same.

**Material `"tint"`** (opt-in): `[r, g, b]` multiplied over the colour map, written to studio.json as `SurfaceAppearance.Color` (the part's
Color is hidden behind a SurfaceAppearance) and shown the same way in the Blender material and previews. For light textures the game recolours.

**Kirigaoka sheet** (`lib.kirigaoka_sheet()`, all Kirigaoka buildings): one 1024 px trim sheet, `Kirigaoka_Sheet.png` with `_Normal` and `_Rough`,
plus `Kirigaoka_Sheet_B.png` and `_C.png` (other wood, plaster and roof tones, same normal and roughness). Byte-identical for every building
(fixed seeds, nothing from prop.json). Strips repeat sideways (roof tiles, tile ends, dark and light planks, cream and white plaster, concrete,
lattice, sliding doors, shutter, metal, railing, storehouse tiles, asphalt with a white line); a row of cells below (sign, banner, standing sign,
goods, light cloth, door curtain, vending machine front, leaves, 27 flat colours). `lib.sheet_uv(region, a, b)` gives the uv: strips take metres
sideways, cells 0..1. No lettering: signs carry simple pictures (hill, waves, sun, leaf). **Upload each sheet file to Roblox once and reuse its asset id for every building.**

## Rules for build.py
- Metres, Z up, real-world size. 1 stud = 0.28 m. Origin by `pivot`, the ground at z = 0.
- One part = one mesh = one material (Roblox: one material per MeshPart). Join pieces of the same material into one part.
- Colour comes from a **palette texture** (`lib.palette`): every material is a cell of `<Prop>_Palette.png` (FBX vertex/material colours arrive grey
  in Roblox). Foliage and real surface detail use their own texture in `Textures/` (≤ 1024 px). See-through cards need `"alpha": true` on the material.
- **PBR maps** for every colour map: `<name>_Normal.png` (tangent space, OpenGL, green = +V), `<name>_Rough.png`, and `<name>_Metal.png` when the
  material sets `"metal"`. `lib.texture`'s function may return a 5th channel, height: it drives the normal map (material `"normal"`: typical tilt,
  0.3 soft to 1 strong) and the roughness (`"rough"`: a value or `[lo, hi]`, raised parts get lo). Without height: flat normal, even roughness.
  Cards are single-sided (DoubleSided in Roblox, via studio.json).
- No hidden faces, nothing floating (every piece touches the part it belongs to), normals outward, UVs on everything.
- Round things: 8 to 16 sides, decided by size. Small bevels only where they show from a car.
- LOD (`lod_triangles` set): when `lib.LOD` is true, build the far version yourself (fewer, bigger cards; fewer sides), checked against `lod_triangles`. No Decimate: it wrecks cards.
- Deterministic: the same `build.py` gives the same mesh (seeded randomness). Variants differ only through `VARIANT` (shape, height, density).
- Foliage: branches as tapered tubes, blossom as clusters of crossed textured cards (`lib.card`) with a generated alpha texture (`lib.texture`),
  never single flowers as geometry and never solid blobs. Collision only on the trunk.

## Checks (`checks.py`, every build; `CHECK` lines are warnings, `STOP` lines fail the build)
size within 5 % of `size_m` · pivot as declared · every part in `parts` present and nothing else · triangles within budget and ≤ 20,000 a part ·
≤ 2,048 studs a part on every axis · one material a part · UVs on every part · no loose piece under 1 cm away from its part (hard, organic) ·
every material's normal/roughness(/metal) maps exist, match its colour map's size, normal map RGB with mean blue > 0.7 ·
textures ≤ 1024 px · every file ≤ 25 MB · no brand words (`.claude/guard-private.txt` and a list of car and street-furniture brands).

## Outputs (`<Prop>/`)
| File | In git | What |
|---|---|---|
| `References/`, `brief.txt` | yes | the owner's images (≤ 1600 px) and brief |
| `prop.json`, `build.py`, `NOTES.md` | yes | the recipe, the model script, the notes |
| `Export/<Prop>.fbx` (+ `_LOD.fbx`), `Export/*.png`, `Export/studio.json` | yes | what Maaz's PC imports |
| `Blender/<Prop>.blend` | no | the finished file, to open and look around |
| `Build/`, `Blender/*.log` | no | unchecked builds and logs |
Previews: `Assets/Previews/<date>_<prop>/` → `<prop>_hero.jpg` (three-quarter view at eye level, 1.7 m high and 13.5 m away, with a 1.8 m person for scale) and `<prop>_sheet.jpg`
(front, side, top, back, plus the main reference). The check sheet of a draft goes to `Build/` and is never committed.

## Studio side (`Export/studio.json`, applied by Maaz's Claude Code at import)
Per part: Material (`Neon` for `neon` parts), CollisionFidelity (`none` → CanCollide false, `box`, `hull`, `precise`), CastShadow false on parts
under 1 stud, a SurfaceAppearance (ColorMap, NormalMap, RoughnessMap, MetalnessMap if any; AlphaMode Transparency and DoubleSided for `alpha`
materials) on every part except `neon` ones (they glow in their Color), the `light` object, and the CollectionService `tags`. The FBX is
triangulated and carries tangents. Everything Anchored, CanTouch false. Same FBX settings as the cars, so the import path is the one that already works.

## Commands
`python Assets/Props/_Pipeline/process_prop.py intake <Prop>` · `build <Prop> --draft` (checks + check sheet, no export) · `build <Prop>` (needs
`"approved": true`) · add `--watch` to see each step in a Blender window that stays open on the finished prop.
