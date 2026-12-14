# Cars: A-Chassis body spec

How a Blender car body must be built so it swaps into the game without changing `CarStats` or `VehicleService`.
Measured from the live `ReplicatedStorage.CarModels.PacerHatch` template (2026-12-14) and `tools/BuildCars.luau`.

**Owner decision (2026-12-14):** real car shapes, with every badge, logo and real name removed. The game uses
fictional names only (`src/shared/CarCatalog.luau`). Check each model for emblems, grille logos, wheel-centre caps,
lettering on lights, tyres and plates before export.

## How a car is put together
- `tools/BuildCars.luau` clones A-Chassis 1.7.2 (`ServerStorage.ChassisSource`), patches its Tune, then adds the body
  parts to `Body`, placed relative to the `DriveSeat` CFrame.
- Top level of a car model: `A-Chassis Tune`, `Misc`, `Wheels`, `Body`, `DriveSeat`.
- **The Blender mesh replaces only the box parts in `Body`.** `Wheels`, `DriveSeat`, `Misc` and the Tune stay as they are.
- Body parts start `Anchored = true` and `Massless = true`; A-Chassis Initialize welds and unanchors them and sets
  the real weight with its own weight brick.

## Axes and sizes (origin = DriveSeat)
- **Front faces −Z.** +X is the car's right, +Y up.
- Wheels (each has a `Parts` model inside):

  | Wheel | X | Y | Z |
  |---|---|---|---|
  | FL | −2.9 | 0 | −5 |
  | FR | +2.9 | 0 | −5 |
  | RL | −2.9 | 0 | +5 |
  | RR | +2.9 | 0 | +5 |

- Wheelbase **10 studs (2.8 m)**, track **5.8 studs (1.62 m)**.
- Wheel parts: **1.2 wide × 2.4 diameter** (0.34 m × 0.67 m). Wheel centres are at seat height; the ground is 1.2 studs
  below the seat.
- Current greybox body: about **7.2 wide × 5.9 tall × 15.4 long** studs (2.0 × 1.65 × 4.3 m). Catalog lengths run
  13.5–16.5 studs (3.8–4.6 m).
- Wheel arches must be centred on the wheel positions above and leave room for steering lock: a front tyre reaches
  x ≈ 1.77 at full lock (see the Floor comment in `BuildCars.luau`).

## Named parts the code looks up (must exist in `Body`)
| Part | Needed by | Requirements |
|---|---|---|
| `Shell` | `VehicleService.setupPhysics` (collision hull: top height and length come from it), `CarLook` paint | **Required.** Without it the car gets no hull (only a warning). Full body width, above the wheel tops. |
| `Floor` | collision, `CarLook` paint | Floor pan between the wheels, 3.2 wide (wider jams the steered wheels). |
| `SideL`, `SideR`, `Roof` | `CarLook` paint | Paint targets today. |
| `HeadlightL`, `HeadlightR` | `LightingController`, `CarLook` (headlight colour) | `NeonColor` attribute, `Headlight` tag, a `SpotLight` (Face Front). |
| `TaillightL`, `TaillightR` | `LightingController` | `NeonColor` attribute, `Headlight` tag. |
| `Underglow` | `LightingController`, `CarLook` (underglow), rarity glow | `NeonColor` attribute (rarity colour), `Headlight` tag. |

## Recommended swap
1. Keep `Floor` and `Shell` as **invisible collision boxes** (`Transparency = 1`), same sizes as now.
2. Add the Blender body as MeshParts in `Body`: `CanCollide = false`, `Massless = true`, `Anchored = true` (Initialize
   unanchors). Split detailed bodies into a few meshes (Roblox caps triangles per MeshPart).
3. Keep the light parts (they can sit inside the mesh's lamp shapes).
4. Custom rims/tyres go inside each wheel's `Parts` model (Initialize welds them; `CarLook.AddRims` does the same at
   runtime). Never replace the wheel parts themselves.

## Customization shop rules (Phase 9, `src/shared/CarLook.luau`)
The shop (Phase 9 step E) lets players recolour **body paint, rims, underglow and headlights** from
`Config.Customize.Palette`. How `CarLook` does it today (read on `phase9-draft`, 2026-12-14):
- `CarLook.Apply` paints every part named in `BODY = { "Floor", "Shell", "SideL", "SideR", "Roof" }` (line 14). The
  default colour of each comes from the same-named part in the `ReplicatedStorage.CarModels` template.
- Rims: `CarLook.AddRims` puts a cylinder named `Rim` into each wheel's `Parts` model, **only if no `Rim` is there
  yet**. `Apply` then colours every `Wheels/<wheel>/Parts/Rim`.
- Underglow and headlights: the `NeonColor` attribute (and the `SpotLight` colour) of `Underglow`,
  `HeadlightL`, `HeadlightR`.

What every Blender car must therefore have:
1. **Paintable body panels are their own mesh(es)**, separate from glass, black trim, lights, grille, tyres and
   interior. Only the paint meshes get recoloured, so anything else in the same mesh would turn the player's colour
   too. Name them `Paint`, `Paint2`, ... (or tag them `CarPaint`) and keep their default colour in the template.
2. **Each wheel gets its own rim mesh named `Rim`**, inside that wheel's `Parts` model (`Wheels/FL/Parts/Rim`, ...),
   separate from the tyre mesh. Then `AddRims` skips its cylinder and the rim colour still applies.
3. Keep the light parts named as in the table above, so underglow and headlight colours still work.

**CarLook change needed at integration time (NOT done now):**
- Paint: target the new paint meshes (parts named `Paint*` or tagged `CarPaint`), falling back to the `BODY` list
  for greybox cars that have none. The invisible collision `Shell`/`Floor` must then no longer be painted.
- Rims: already skips wheels that have a `Rim` (`not parts:FindFirstChild("Rim")`). Check that a mesh `Rim` keeps its
  own material when `Apply` colours it, and that it is `Massless` / `CanCollide = false` like the generated one.

## Per-car folder
Copy `_Template/` to `Assets/Cars/<CarName>/` (fictional name):
`References/` (photos), `Blender/` (.blend), `Export/` (.fbx/.glb), `Textures/`, plus a `NOTES.md` with the source car,
what was de-badged, triangle count and export settings used. All binaries are git-ignored.
