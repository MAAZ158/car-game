# Civic_Type_R (working name; the in-game name will be fictional)

- Reference car (private, never shown in game): Honda Civic Type R, FL5 (2022–), 5-door hatchback.
- Status: **step 2, shape pass** done, waiting for the owner's review (step 1 proportions + scale approved
  2026-12-14). No details, materials, rims, interior or export yet.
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
- [ ] "H" badges: front grille, hatch, wheel centre caps (plain cap).
- [ ] "CIVIC" and "TYPE R" lettering: hatch, grille, front plate holder, any red "R" badges.
- [ ] Number plates front and rear: blank plates (no text, no dealer frame).
- [ ] Brake calipers: no brand text (plain red calipers).
- [ ] Tyres: no brand or size lettering (plain sidewalls).
- [ ] Lights, glass and the plate frame: no lettering or logos.

## Scale approach (owner to approve)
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

## Blender scene (`Blender/Civic_Type_R_shape.blend`, git-ignored; step-1 `Civic_Type_R_blockout.blend` kept)
- Metres, game scale (1 stud = 0.28 m). Origin = DriveSeat. **Front = +Y, car's right = +X, up = +Z** (FBX export
  Forward −Z / Up Y turns this into Roblox's front −Z; to be checked at export). Ground at z = −0.336.
- Wheels at x ±0.812, y ±1.4, z 0 (= A-Chassis ±2.9 / ±5 studs), radius 0.336, width 0.336.
- Collections: `COL_Civic_TypeR` → `COL_Reference` (REF_Side/Front/Rear image planes, behind the car),
  `COL_Body` (Body_Paint, Glass, Trim_Black, Wing, Mirrors, Lights_Front, Lights_Rear), `COL_Wheels_Placeholder`
  (Wheel_FL/FR/RL/RR), `COL_Cutters` (arch cutters for the live booleans, hidden), `COL_PreviewCams`.
- Step 2 body: one shell lofted through 86 cross-sections (15 profile points each: underside, skirt, scallop, shoulder
  crease, belt, side glass, roof edge, roof crown), each face tagged paint / glass / black, arches cut (cutters in
  `COL_Cutters`, applied), then split into Body_Paint (painted panels only), Glass and Trim_Black (all black parts).
  Lights, grilles, intake, lip, diffuser, slots and the hood-scoop slot are projected onto the shell surface.
- Triangles (evaluated): **8,266** in total (Body_Paint 3,356, Trim_Black 2,830, Wing 560, Mirrors 416, Glass 312,
  Lights 128 + 168, wheels 124 each).
- Rebuild from scratch: `Blender/scripts/shape.py`, then `refs.py`, then `render.py` for the previews, sent to the
  running Blender with `node bl.js <file>.py` through the BlenderMCP add-on. (`build.py` + `bevel.py` = the step-1
  blockout.)

## Checklist (template)
- De-badged: see the list above (nothing modelled yet).
- Size check (studs): wheelbase 10, track 5.8, width 7.20, length 16.50, height 5.12.
- Triangles per mesh: see above (shape pass).
- Export file and settings used: not yet.
- Imported into Studio on / result: not yet.
