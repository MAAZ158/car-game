# NEXT: build the prop factory (one-time setup) and prove it on Streetlight_Single

Branch `props` (made from `cars`; the guard hook allows pushes to `props` from it). Read `Assets/Props/_Pipeline/README.md` and
`.claude/skills/prop/SKILL.md` first; they are the spec. Reuse the car pipeline's code wherever it fits instead of rewriting it
(`Assets/Cars/_Pipeline/`: `process_car.py` for `blender()`/`tell()`/`watch()`, `watch.py`, `previews.py`, `checks.py`, `export.py` FBX settings).
Skills: `incremental-implementation` for the order, `ponytail` for size. Done = every acceptance check below passes.

## Build (in this order, each step runs before the next)
1. **`process_prop.py`**: `intake <Prop>` (inbox → `<Prop>/References/` resized ≤ 1600 px, `brief.txt`; when `References/` already has images and the inbox is empty, say so and continue) and `build <Prop> [--draft] [--watch]`
   (runs `<Prop>/build.py` → checks → previews → export to `Build/`; `Export/` only replaced when every check passes and `approved` is true; `--draft`
   writes the check sheet to `Build/` and stops before export). Blender path and window exactly like `process_car.py`.
   **Variants:** when `prop.json` has `"variants": n > 1`, run `build.py` once per variant with `VARIANT` = 1..n (seeds everything), check each,
   export `<Prop>_V1.fbx` … and their LODs; one hero preview per variant goes into a single `<prop>_variants.jpg` (side by side, same scale).
2. **`lib.py`** (imported by every `build.py`): `palette(prop)` (one cell per material in `<Prop>_Palette.png`, 8 px cells, UVs of each part into its
   cell), `part(name, objects)` (join, apply transforms, one material), `tube_along(points, r, sides)`, `lathe(profile, sides)`, `bevel(obj, w)`,
   `set_pivot(kind)`, `card(w, h, texture)` (for foliage), `seeded(name)`, `VARIANT`. Only what the pilot needs, plus `card`, `lathe` and
   `texture(name, size, fn)` (writes a PNG from a numpy function, with alpha; foliage textures are generated this way, never downloaded); small and commented.
3. **`checks.py`**: every check in the README, `STOP`/`CHECK`/`RESULT` lines like the car checks. Brand list: `.claude/guard-private.txt` plus a
   short built-in list of car and street-furniture brands.
4. **`previews.py`** (from the car one): `<prop>_hero.jpg` (three-quarter, 1.8 m grey person beside it) and `<prop>_sheet.jpg` (front, side, top,
   back + the first reference image, labelled), ≤ 1600 px, < 1 MB. Same in `--draft`, into `Build/`.
5. **`export.py`**: the car FBX settings, `<Prop>.fbx` (+ `_LOD.fbx` when `lod_triangles` is set, by Decimate), palette/textures, `studio.json` per README.
6. **`.gitignore`**: already has the props entries; check that `git status` shows no `.blend`, `Build/` or log file after a build.

## Prove it: Streetlight_Single (references and brief are already in `Assets/Props/Streetlight_Single/`)
7. Run the `plan` steps of `/prop` yourself (skip intake: the files are in place). Then run the `build` steps with `"approved": true`, as the owner
   approved this pilot in advance. Target: oval rounded lamp head, pole with a slight taper and a base sleeve, smooth quarter-circle arm, ≤ 800 triangles.
8. Acceptance: `RESULT PASS`; size within 5 % of `size_m`; `Export/` holds the FBX, palette PNG and `studio.json`; both previews committed;
   `git status` clean of big files; a second `build` gives the same triangle count (deterministic).
9. Commit (separate command, the guard checks it) and `git push origin props`. Add a dated entry at the top of `Assets/PROGRESS_ASSETS.md`
   ("Prop factory set up") and the catalog row. Delete this NEXT.md in the same commit.

## Do not
Change anything in `Assets/Cars/`, `src/` or another branch. Use the Blender MCP or Roblox Studio. Add features the pilot does not need beyond the
ones named above (no geometry nodes, no LOD tuning beyond Decimate). Build the queued `Sakura_Tree` (it waits for `/prop plan`). Loosen a check to pass.

## Reply (6 lines at most)
files added (lines each) · pilot size, parts, triangles · checks · flaws you see in the previews vs the references · commit · anything left open.
