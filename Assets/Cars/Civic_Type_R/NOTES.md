# Civic_Type_R (working name; the in-game name will be fictional)

- Reference car (private, never shown in game): Honda Civic Type R, FL5 (2022–), 5-door hatchback.
- Status: **step 4, export + Studio pipeline test** done, waiting for the owner's review. Step 3 detail accepted as
  "good enough for now" (final polish is Phase 12). Test car only in `ServerStorage.AssetTests`; nothing in the game
  uses it yet.
- `Assets/Cars/NOTES.md` (A-Chassis body spec + customization shop rules) wins over any skill.

## References (`References/`, git-ignored; originals untouched in `G:\roblox games\CAR GAME DEV\car blender\civic type r\`)
| File | What it shows |
|---|---|
| `front.png` | straight front, slight high angle |
| `side.png` | left side, studio, slight perspective (ends look shorter than they are) |
| `rear.png` | straight rear, slightly high |
| `front_three_quarter.png` | front-right three-quarter, studio |
| `top.png` | high **front** angle, not straight down |
| `wheel.png` | front wheel and brake close-up |
| `interior.png` | cabin |
| `details_grille.png`, `details_lights.png`, `details_spoiler.png` | grille badge area, headlight, wing + taillight |
| `rear_three_quarter.png` | **not a rear three-quarter**: the same wing/taillight close-up as `details_spoiler` (slightly different crop) |

The source folder also has `stats.jpeg`: a phone photo of another game's car-select screen for the 2015 Civic Type R
(different generation). Not a reference for this car, not copied.

## Reference analysis
- **Proportions:** long, low 5-door fastback. Real car 4,595 L × 1,890 W × 1,405 H mm, wheelbase 2,735 mm, track
  1,625 / 1,615 mm, tyres 265/30 R19 (≈ 642 mm diameter), ground clearance ≈ 125 mm (Honda spec sheet). Short front
  overhang for the class, long roof, rear glass running almost flat into a short hatch.
- **Silhouette:** low pointed nose → long flat hood rising gently to a steep, far-back windscreen → long roof whose
  highest point is over the B-pillar → **fastback** slope from the C-pillar straight to the hatch lip (no notch) → short
  tail. Beltline rises slightly toward the rear.
- **Signature features:**
  - **Hood scoop:** one wide, low slot in the middle of the hood, about a third of the hood width.
  - **Wide fenders:** flared front and rear arches, clearly wider than the doors; tyres fill the arches.
  - **Side skirts:** black, the full length between the arches, with a small kick at the rear.
  - **Swan-neck wing:** a large black plane held from **above** by two curved aluminium/black stands bolted to the
    hatch, plus small end plates; it sits above the roofline at the back.
  - **Triple centre exhaust:** three round tips side by side (the middle one smaller) in a black diffuser.
  - **Honeycomb grilles:** black hex mesh in the slim upper grille between the headlights and the big lower intake;
    vertical black side intakes at the bumper corners.
  - **Headlights:** thin, long, sharp-edged LED units, sweeping back into the fenders, with a DRL strip along the top.
  - **Taillights:** slim L-shaped units wrapping onto the sides, joined by a full-width light bar across the hatch
    under the rear glass.
  - **Roofline:** 5-door fastback; black B-pillar trim, black window surrounds, small shark-fin antenna at the back of
    the roof.
  - **Wheels:** 19" matte black, 10 thin twin spokes in a Y pattern, centre-lock look cap, red brake calipers behind.
  - **Other:** black mirrors on short stalks on the doors (not the A-pillar), red-accented interior with bucket seats.
- **Colour (for later):** classic white body, black trim/wing/skirts, red accents. The game uses the shop palette.

## Branding to remove (leave plain surfaces)
Step 3: nothing branded is modelled. Plates are blank white panels, the hub is a plain cap, the tyres and calipers
have no lettering, and the lights have no text. Previews are untextured.
- [x] "H" badges: front grille, hatch, wheel centre caps (plain cap).
- [x] "CIVIC" and "TYPE R" lettering: hatch, grille, front plate holder, any red "R" badges.
- [x] Number plates front and rear: blank plates (no text, no dealer frame).
- [x] Brake calipers: no brand text (plain red calipers).
- [x] Tyres: no brand or size lettering (plain sidewalls).
- [x] Lights, glass and the plate frame: no lettering or logos.

## Scale approach (approved 2026-12-14)
Wheelbase-locked: the whole car is scaled by **1.024** so the real 2.735 m wheelbase lands on our 10 studs (2.8 m at
1 stud = 0.28 m); arches sit exactly on the A-Chassis wheels and height/track stay true (5.1 / 5.9 studs). Two small
fits: **width 6.9 → 7.2 studs** (our tyres are 1.2 studs wide vs ≈ 0.97 real, so the fenders must cover them) and
**overhangs −5 %** so the length is **16.5 studs** instead of 16.8.

| | Real FL5 | ×1.024 (true proportion) | Blockout (Body_Paint) |
|---|---|---|---|
| Length | 4.595 m | 4.704 m = 16.8 studs | 4.620 m = **16.50 studs** |
| Width (no mirrors) | 1.890 m | 1.935 m = 6.9 studs | 2.016 m = **7.20 studs** |
| Height | 1.405 m | 1.438 m = 5.14 studs | 1.435 m = **5.12 studs** |
| Wheelbase | 2.735 m | 2.80 m = 10 studs | **10 studs** (A-Chassis) |
| Track | 1.625 m | 1.66 m = 5.9 studs | **5.8 studs** (A-Chassis) |
| Wheel Ø | 0.642 m | 0.657 m = 2.35 studs | **2.4 studs** (A-Chassis) |

## Blender scene (`Blender/Civic_Type_R_detail.blend`, git-ignored; step 1/2 `_blockout` and `_shape` .blends kept)
- Metres, game scale (1 stud = 0.28 m). Origin = DriveSeat. **Front = +Y, car's right = +X, up = +Z** (the FBX upload turns
  this into front +Z; Studio turns it 180°, see "Export" below). Ground at z = −0.336.
- Wheels at x ±0.812, y ±1.4, z 0 (= A-Chassis ±2.9 / ±5 studs), radius 0.336, width 0.336.
- Collections: `COL_Civic_TypeR` → `COL_Reference` (REF_Side/Front/Rear image planes, behind the car),
  `COL_Body` (Body_Paint, Glass, Trim_Black, Wing, Mirrors, Lights_Front, Lights_Rear), `COL_Wheels_Placeholder`
  (Wheel_FL/FR/RL/RR), `COL_Cutters` (arch cutters for the live booleans, hidden), `COL_PreviewCams`.
- Step 2 body: one shell lofted through 86 cross-sections (15 profile points each: underside, skirt, scallop, shoulder
  crease, belt, side glass, roof edge, roof crown), each face tagged paint / glass / black, arches cut (cutters in
  `COL_Cutters`, applied), then split into Body_Paint (painted panels only), Glass and Trim_Black (all black parts).
  Lights, grilles, intake, lip, diffuser, slots and the hood-scoop slot are projected onto the shell surface.
- Step 3 (`Blender/scripts/detail.py`, built on the step-2 shell): wider flared fenders (doors pulled in to 6.71 studs,
  fenders out to the full 7.20), crease faded at nose/tail, taller headlights (lens + DRL strip/bar + inner module),
  wider honeycomb band, full-width intake, triangular corner vents, slim swan-necks with angled end plates; seams,
  handles, fuel cap, antenna, hood scoop, wipers, blank plates; real wheels; preview materials; simple interior.
- Extra objects in step 3 (not paintable): `Exhaust` (chrome tips), `Plates` (blank, white),
  `COL_Interior` → `Interior` (dash, console, wheel, floor, door cards, headliner) + `Interior_Seats` (red).
  Wheels: `COL_Wheels_Placeholder` → `COL_Wheel_FL/FR/RL/RR`, each `Tyre_*`, `Rim_*` (mesh data named **Rim**),
  `BrakeDisc_*`, `Caliper_*`, at the exact A-Chassis wheel position (2.40 studs Ø × 1.19 wide). At import each goes
  into `Wheels/<FL|FR|RL|RR>/Parts`, the rim renamed `Rim` (shop rule).
- Triangles (evaluated): **21,294** in total, largest object **Trim_Black 6,138**; every object is far under the
  20,000-triangle MeshPart limit. Body_Paint 3,508, Wing 1,072, Interior 916, Tyre 864 ×4, Rim 800 ×4,
  Mirrors 416, Lights_Rear 368, Glass 312, BrakeDisc 256 ×4, Lights_Front 256, Exhaust 240, Interior_Seats 168,
  Caliper 52 ×4, Plates 12.
- Preview materials only (Paint_White, Trim_SatinBlack, Grille_Black, Glass_Tint, Lens_Clear, DRL_White,
  Lamp_Inner, Tail_Red, Chrome, Gloss_Black, Plate_Blank, Tyre, Rim_DarkGrey, Brake_Disc, Caliper_Red,
  Interior_Black, Seat_Red). In Roblox each MeshPart gets one colour/material, so the multi-slot objects (Trim_Black:
  trim + grille cells; Lights_Front: lens + DRL + inner) will be split or simplified at export.
- Rebuild: `detail.py`, then `refs.py`, then `render_materials.py` (Eevee, Blender's bundled studio HDRI;
  the side overlay is still a flat Workbench tint). Older steps: `shape.py` (step 2), `build.py` + `bevel.py`
  (step 1).

## Export (step 4)
- `Blender/scripts/export_prep.py` (run on `Civic_Type_R_detail.blend` in background Blender) writes
  `Blender/Civic_Type_R_export.blend`; `Blender/scripts/export.py` writes `Export/Civic_Type_R.fbx` (+ `.glb`, not
  used yet). Both git-ignored. Settings: see `Assets/PIPELINE.md`.
- **51 MeshParts, one material each, 23,265 triangles** (largest Trim_Grille 3,309; Body_Paint 3,740):
  - Paint (recolour targets, tagged `CarPaint` in Studio): `Body_Paint`, `Door_FL/FR/RL/RR`, `Tailgate`.
  - Doors: each door = `Door_XX` (paint) + `Door_XX_Glass` (its window) + `Door_XX_Trim` (handle, black frame/seam
    bits). All three have their **origin on the hinge line** (front edge, vertical, at the body side): front doors
    y 0.449 m, rear doors y −0.259 m. Cut along the door seams (bisected, so the edges are straight). The small rear
    quarter window stays on the body.
  - Tailgate = `Tailgate` (paint between the taillights + panel under the glass), `Tailgate_Glass`, `Tailgate_Trim`
    (rear wiper + the whole wing), `Tailgate_LightBar`, `Tailgate_Plate`; origin on the **top edge** (roof rear
    edge, y −1.19 m, z 1.022 m).
  - Trim split: `Trim_Black` (satin black) + `Trim_Grille` (honeycomb cells).
  - Front lights: `HeadlightL/R` (lens halves), `Light_DRL`, `Light_Inner`.
  - Rear lights: `TaillightL/R` (brake section, red), `ReverseL/R` (inner section, white), `Tailgate_LightBar`,
    `Light_Reflectors` (bumper reflectors).
  - Unchanged: Glass (windscreen + quarter windows), Mirrors, Exhaust, Plates (front), Interior, Interior_Seats,
    and per wheel Tyre, Rim, BrakeDisc, Caliper (origin = wheel centre).
- Upload: Open Cloud Model upload (asset 83304735035942, private, moderation approved), loaded with
  `game:GetObjects` (not insert_asset). A first upload (asset 100367268779160) was the same file before the
  axis/scale test; both are unused test assets.
- **v3 (2026-12-14, in the game as the "Kaze RS"):** asset **123101102300674** ("KazeRS body v3"), 51 parts,
  25,625 triangles. Changes from step 4: seam lines are continuous (`detail.py` `dense()` resamples every seam to
  1 cm steps; width 7 mm, 4 mm proud of the body) instead of dashed; glass is dark smoked grey (Blender
  (0.035, 0.037, 0.04), alpha 0.72; Studio SmoothPlastic (40, 43, 47), Transparency 0.25, Reflectance 0.08).
  In Studio it lives in `ServerStorage.CarMeshes.KazeRS` (normalised as above), and `tools/BuildCars.luau` builds
  `ReplicatedStorage.CarModels.KazeRS` from it. The driver seat offset (−1.32, 0, −1.0) is applied in game through
  the car's `SeatOffset` attribute (VehicleService shifts the SeatWeld), not in the mesh.

## Studio test (step 4, 2026-12-14)
- Import: `ServerStorage.AssetTests.Civic_Type_R_Import` (raw, normalised: `ScaleTo(1/0.28)`, turned 180° about Y,
  colours/materials set, all MeshParts Anchored/Massless/CanCollide, CanTouch and CanQuery off, CollisionFidelity
  Box). Hierarchy: one Model with 51 MeshParts, names kept; pivots = Blender origins (doors on hinges).
- Test car: `ServerStorage.AssetTests.Civic_Type_R_Test` = copy of `CarModels.PacerHatch` (its Tune, Misc,
  Wheels, DriveSeat). SideL/SideR/Cabin/Roof hidden (Transparency 1, no collision); Floor (3.2 × 1.2 × 15.5) and
  Shell (7.2 × 0.9 × 16.5) invisible collision boxes; Underglow resized to 14.5 long. The Civic parts sit in Body;
  Tyre/Rim/BrakeDisc/Caliper in `Wheels/<FL|FR|RL|RR>/Parts`; the A-Chassis wheel parts hidden (kept).
  `HeadlightL/R` and `TaillightL/R` are now the lamp meshes themselves, with the box parts' `NeonColor`,
  `Headlight` tag and SpotLight moved over (SpotLight Face = Back, because the turned mesh's front is its Back face).
- Results (solo playtest):
  - Scale/orientation: Body_Paint 7.20 × 16.50 studs, front −Z; all 4 tyres and rims on the A-Chassis wheel
    centres (±2.9, 0, ±5), 2.40 studs Ø. Normals and shading look right (no inside-out faces seen).
  - A-Chassis Initialize welded and unanchored everything; drives, accelerates (84 studs/s in 5 s), steers and
    drifts (slip up to ~126° in a spin, then recovers; tyre smoke). Rims turn and steer with the wheels. No body/wheel
    clipping seen. Two rollovers came from steering into buildings at speed (no CarHull in a test car, see below).
  - Night: headlight lenses and taillights go Neon, SpotLights on, beams light the road; reverse lights stay unlit.
  - Paint split: recolouring the 6 `CarPaint` parts and the 4 `Rim`s changed only those (glass, trim, lights,
    tyres, calipers untouched).
  - Door test: Door_FL + glass + trim turned 60° about the hinge pivot at runtime: swings out cleanly from the front
    edge (screenshot). The door is a single surface, so its inner side is open.
  - Driver camera: the DriveSeat is on the car's centre line, but the modelled LHD driver seat is at x −1.32 studs.
    With the seat as is, the first-person head is between the two seats and about 1.3 studs back (inside the
    headrest). A runtime SeatWeld offset `C0 = CFrame.new(-1.32, 0, -1.0) * C0` puts the head behind the steering
    wheel (screenshot); the footwell shows the A-Chassis springs through a gap under the dash (no firewall modelled).
  - FPS: 60 standing; **14 while driving — the stock PacerHatch gives the same 14** in this Studio playtest, so it is
    not the Civic mesh (Studio playtest + city; worth checking on a real device later).
- Screenshots: `Assets/Previews/2026-12-14_civic-studio/`.

## Integration into the real game (NOT done; for later)
1. **Model:** build `ReplicatedStorage.CarModels.<FictionalId>` like the test car (better: a `tools/BuildCars.luau`
   STYLE option such as `mesh = "Civic_Type_R"` that clones the normalised import from a stored model instead of
   making SideL/SideR/Cabin/Roof, and skips the box lights when the mesh has HeadlightL/R, TaillightL/R).
   Keep Floor/Shell invisible collision; the hull (`VehicleService.setupPhysics`) then measures length from the
   visible mesh parts.
2. **CarCatalog:** a new entry with a fictional name/id, rarity, price/value [TUNE] and stats (the Tune comes from
   `patchTune`); `ModelName` = the new CarModels model.
3. **CarLook:** paint the parts tagged `CarPaint` (or named `Paint*`/`Body_Paint`/`Door_*`/`Tailgate`) and keep
   the `BODY` list only as the fallback for greybox cars; stop painting the invisible Floor/Shell for mesh cars. The
   default paint colour comes from the template's `Body_Paint`. Rims: `AddRims` already skips a wheel that has
   a `Rim`; `Apply` only sets `Rim.Color` (read in `CarLook.luau`), so the mesh rim keeps Material Metal; with no rim
   choice it uses `Config.Customize.DefaultRim`, not the mesh's dark grey (set that default per car if wanted).
   Recolouring tested only by setting the colours directly in the playtest, not through `CarLook.Apply`.
4. **Driver seat:** the DriveSeat must stay at the origin (VehicleService and BuildCars place everything from it).
   Shift the driver instead: set the occupant's `SeatWeld.C0 = CFrame.new(-1.32, 0, -1.0) * C0` when someone sits
   (small client- or server-side change), or move the modelled seats/wheel to x 0 (not LHD-correct).
5. **Calipers:** they are in the wheel `Parts` model, so they spin with the wheel. Better: weld them to the wheel's
   steering/hub part (`Hub` inside `SuspensionGeometry`) so they steer but don't spin.
6. **Small model fixes (Phase 12 polish):** inner door skins, a firewall/footwell panel, maybe a second paint mesh
   for door inner edges.

## What Maaz needs for doors, brake lights and reverse lights (not written; no src changes)
- **Doors:** parts `Door_XX`, `Door_XX_Glass`, `Door_XX_Trim`, pivots on the hinge (vertical axis through the
  pivot). Code: on open, replace the parts' welds to the DriveSeat with one `HingeConstraint` (or a `Motor6D` /
  Weld whose C0 is tweened) per door at the pivot, axis = car up, limits 0–65° (left doors swing to −X, right to
  +X); weld the glass and trim to the door panel. Tailgate: hinge axis = car right (X) through its pivot, opens
  upward ~70°. Server-owned state + a RemoteEvent if players open doors; keep them closed while driving.
- **Brake lights:** `TaillightL/R` already have `NeonColor` + the `Headlight` tag (night glow). Brake: when the
  driver brakes (A-Chassis throttle/brake value or speed dropping with S held), set them brighter (e.g. Neon + a
  brighter red or a small SurfaceLight/PointLight) and back. Do it on the client of each viewer from a replicated
  attribute on the car (e.g. `Braking = true`), so LightingController's day/night colour isn't fought.
- **Reverse lights:** `ReverseL/R` (white, no tag, no attribute). When the gear is R (A-Chassis `Values.Gear` < 0),
  set Material Neon + white and enable a dim backward SpotLight; off otherwise. Same replicated-attribute approach.

## Checklist
- De-badged: yes (see the list above).
- Size check (studs): wheelbase 10, track 5.8, width 7.20, length 16.50, height 5.12 (checked again in Studio).
- Triangles per mesh: all ≤ 3,740; 23,265 in total (51 MeshParts).
- Export file and settings used: `Export/Civic_Type_R.fbx`, see `Assets/PIPELINE.md`.
- Imported into Studio on / result: 2026-12-14, test only in `ServerStorage.AssetTests`, drives (see above).
