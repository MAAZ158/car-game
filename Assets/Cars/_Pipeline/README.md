# Car pipeline: a Meshy car in, an export-ready car out

1. Drop the Meshy zip (FBX + textures) in `Assets/Cars/_Inbox/`, one zip at a time or named `<Car>.zip`. `<Car>` is a fictional name.
2. Paste **Propose car: \<Car\>**. The zip moves to `<Car>/Source/`, `car.json` is proposed, nothing is cut.
3. Look at the check sheet in `Assets/Previews/<date>_<car>-seams/`: door and tailgate lines, red boxes (repainted), lamps, hinges.
4. Say what is wrong ("front door line 3 cm too far back", "that red box is a vent"). Claude corrects `car.json` (metres, front +Y).
5. Paste **Build car: \<Car\>**. That is your approval. `Export/` changes only if every check passes.
6. Maaz's PC pulls `cars` and uploads `<Car>/Export/`. The paint part list is in the Kaze RS notes, "For the integration".

## Watching it work
Add `--watch` to `propose` or `build`: a Blender window opens, shows the car after every step with the step's name above it, and stays open on the
finished car. The steps themselves run as always, so the result is the same; the window may be closed at any time. Not for `--check` runs.

## The two prompts
In Claude Code, `/car propose <Car>` and `/car build <Car>` do the same (`.claude/skills/car/`).

> Propose car: \<Car\>

Claude runs `python Assets/Cars/_Pipeline/process_car.py propose <Car>`, shows the check sheet and every `CHECK` line, then waits.

> Build car: \<Car\>

Claude sets `"approved": true` in `car.json`, runs `python Assets/Cars/_Pipeline/process_car.py build <Car>`, looks at the previews (badges gone?
holes? lamps?), writes the car's `NOTES.md` and the entry in `PROGRESS_ASSETS.md`, then commits and pushes `cars`. If it stops, Claude reports why.

## Scripts
| Script | Does |
|---|---|
| `process_car.py` | The one entry point. Also `build <Car> --check`: builds and compares with `Export/` instead of replacing it, every vertex within 1 mm (only for a finished car that is itself rebuilt; owner rule: never on the other cars, also not after a change here), and `propose <Car> --again` for an approved car (writes `car.proposed.json`). Preview names after `build <Car>` (`front_34 rear_34`) render only those |
| `glb_to_source.py` | Only for a Meshy GLB, or a zip whose FBX has far more than 200,000 triangles, before `propose`: `python glb_to_source.py <file.glb or .zip> <Car>` fills `<Car>/Source/`: one mesh reduced to about 200,000 triangles, the textures with Meshy's AI identifiers unchanged |
| `raw.py` | Imports the FBX, finds the front and the four loose wheels |
| `wheels.py` | Only when Meshy fused the wheels to the body: finds the four tyres, cuts them out (2 cm margin), closes the arches with a black liner. Stops when four are not clear |
| `propose.py` | Seam finder: writes `car.json` and the check sheet |
| `split.py`, `seams.py` | Fit, badges off, cut into parts along `car.json` |
| `lowpoly.py`, `doors.py` | Reduce, bake, inner panels, jambs, hinges |
| `interior.py` | Fits the shared seats, dash and steering wheel into the cabin: at most 25 % smaller, lowered, 2 cm of air. Stops when that is not enough. A piece that already has 1.5 cm is left alone |
| `keep_xmp.js`, `export.py` | Meshy's AI identifiers back in, FBX + textures to `Build/` |
| `checks.py`, `previews.py` | Accept checks; renders, one-sided like in Roblox |
| `preview_file.py` | After each build: `<Car>/Blender/<Car>_preview.blend`, the finished car in the colours of the preview renders. Open it in Blender to look around it; not in git, not used by any step |
| `watch.py` | The window of `--watch` |
| `library.py` | Builds `library.blend` (our wheels, rims, interior, lamps) from the scripted car's scripts; runs by itself when the file is missing |

Accept checks: wheelbase 10, track 5.8, front −Z, width ≤ 7.2 studs, all parts there, ≤ 32,000 triangles, ≤ 25 MB per file, origins on the
hinges, open doors and tailgate clip nothing, Meshy identifiers kept, no brand marks in the badge boxes and no brand words.

Needs Blender 5.3 (other path: set `BLENDER`), Python 3 and Node. Propose takes about half a minute, build about 2.

## How the seam finder works
It looks at the fitted body from five sides on a 5 mm grid and marks thin dark lines and creases in the paint. Each seam is the cheapest path
between two known places (window frame to sill, lamp to the middle of the tail, along the rear window), where walking on a drawn line costs almost
nothing. The percentage on the sheet is the share of the path on a drawn line; under 45 % it also prints `CHECK`.

Five hints when it guesses wrong, after `propose <Car>` (without them nothing changes):
- `--doors 2`: one long door a side. Skips the door count and follows a back edge that curves into the sill.
- `--tail-colour brown-orange`: taillights that are not red. They also get an `outline`, because the build only knows red lamps by colour. More colours: `TINT` in `propose.py`. `smoked`: dark grey lamp panels at the very back.
- `--glass-hatch`: the rear window opens together with the lid, hinged at the roof. For cars whose wing draws a stronger line behind the window than the hatch has at the roof.
- `--engine-cover`: only a black panel on the rear deck opens, hinged at the roof end (mid-engine cars). Check that the wing's feet stand on it.
- `--mirror-lines`: the right side takes the window and door lines of the left side, for a car whose right side is badly drawn (`STOP: no way found for front door, front edge R`). Example: Shogin.

`build --check` does not run `propose.py`.

## Fixing car.json by hand
- Two doors (one long door is found by itself; otherwise): delete `rear`, `belt_rear`, `window_rear` under `doors` and the hinges `Door_RL`, `Door_RR`. `mid` is then the door's back edge.
- A badge it missed: add a box to `badges` (`x0, x1, y0, y1, z0, z1`, `fill` = `paint` or `black`; `flatten` only if it is raised). Plain repaints go in `specks`; `"exact": true` cuts them off at the box edge instead of at the nearest triangle, and their `fill` may also be a colour, like `[0.01, 0.01, 0.01]`. With `outline` (|x|, z) or `side` (y, z) an exact speck fills that polygon inside its box. With `cut` (metres) as well, the parts are cut exactly along that line and the paint this far beside it is cleaned.
- Lamps in the colour of the paint: correct `outline` (points `|x|, z`; separate lamps: a list of outlines).
- `mirrors` (owner rule, `propose` writes it for every new car): side mirrors are never separate pieces. They are body colour, glass included, and part of the paint of `Door_FL` / `Door_FR`, whose overlay covers them. Everything in the box `y`, `z` that is farther out than the line `x` [[z, |x|], ...] is mirror: reduced on its own (`triangles.MirrorL`, `MirrorR`, 220 each) and then welded to the door. The 7.2-stud limit counts the body without the mirrors, 7.6 studs counts them too. Dark remains at a mirror's foot: an exact speck. A car with one mirror, like the Raikou: `"only": "L"` (or `"R"`), the check then asks for that one. Only the Kaze RS and the Kuro have no `mirrors`; theirs are still black, in `Door_F*_Trim`.
- Opt-in extras (a car without the key is built exactly as before; examples in the Kuro's `car.json`):
  - `clean_glass_edges`: smooth window outlines (corners are rounded) with a black `frame` in metres. `side` in (y, z), both sides alike; `top` in (|x|, y) for windscreen and rear window, from the middle outwards and back.
  - `clean_sill_edge`: a straight paint/black line at height `z` between the wheels, with clean paint up to `paint` metres above it.
  - `clean_glass_edges.bars`: polygons inside those outlines that stay black, such as the bar between two side windows. `side` in (y, z), `top` in (|x|, y). Make a bar about 8 cm wide, thinner ones get pinched.
  - `glass.rear.outline`: the rear window as one outline in (|x|, y), when the lid starts below it.
  - `clean_arch` (fused wheels only): per axle, `F` or `R`, the fender ends in a circle of `radius` metres around the wheel with a new black liner behind it. `x` is how far out the old wheel is cut away. `wall` (default 1.3) is the size of the flat wall behind the wheel, times the arch radius; 1.0 keeps it from poking through a low bonnet.
  - `wheel_cut_margin` (fused wheels only): metres per axle, for loose tyre bits the normal cut leaves behind, such as with steered front wheels.
  - `chrome`: bumper outlines in (|x|, z) between two `y`. They become the part `Chrome`: bright metal, never in the shop's colour.
  - `panels`: plain black four-cornered faces that close an opening, visible from the side where the points run counter-clockwise.
  - `rim_style`: another rim from `library.py` (`STYLES`): `classic_5spoke`, `split_5spoke` (five double spokes, example: the Hayate). Still one `Rim` mesh per wheel.
  - `smooth_body`: `{"strength": 0.6, "max_move_cm": 1.5}` takes small bumps and waves out of the shop-coloured parts and cleans their shading (`smooth.py`). `strength` 0 to 1 is how far a point goes towards the smooth surface. Part borders (seams, lamps, vents), arch edges and creases do not move. The check prints the largest move. `"crease_deg"` (default 25): how sharp a bend must be to count as a crease. Use 8 for a car with long soft edges or a bonnet vent, else those turn lumpy.
  - `interior_colour`: the seats, `"black"` or `[r, g, b]`. Without it they are red.
  - `rim_colour`: the rims' default colour as bright metal, `"chrome"` or `[r, g, b]`. Without it they are dark. The shop can still colour them.
  - `behind_rim`: one dark colour `[r, g, b]` for brake discs and calipers, and the inside of the rim becomes part of the tyre, so the spokes stand out. The shop then colours only the spokes and the outer lip.
  - `lamps.head.inner`, `lamps.tail.inner`: outlines in (|x|, z) of what becomes `Headlight` or `Reverse`, instead of `strip` and `reverse_x`. Round lamps in a dark housing: give `lamps.tail.outline` a list of circles and paint the housing with an exact speck.
  - `side_lamps`: small lamps on both flanks, `outline` in (y, z) and `colour`. They stay in the trim part and do not glow. `x` (default 0.55): only trim farther out than this gets the colour; raise it when the wheel arch behind the lamp turns that colour too.
  - `exhaust`: round tips, each with `x`, `z`, `radius` (oval: `[across, up]`) and `y` (rear end, front end): bright metal (part `Chrome`), black inside.
  - `swing_gap`: metres, like 0.002. Takes the edges of the doors and the lid back by that much and moves the last points that still touch, so they touch nothing from closed to open.
  - `glass.calm`: `true` shades the windscreen as one smooth surface, so its bumps do not glint. The shape stays. Only the glass ahead of the doors' back edge.
  - `paint.clean_trim`: for white cars, a brightness like 0.2: anything brighter in the trim texture is paint that bled in and turns black.
  - `clean_normals`: true shades the reduced painted parts from the dense surface around each point, so folded edges cannot leave dark or bright wedges on the big triangles next to them. Try this before `smooth_body`.
  - `bonnet_edge` and `flat_panels` (`reshape.py`) replace Meshy's own shape. **Only with the owner's word for that car.**
    - `bonnet_edge`: the bonnet drops evenly from `from_y` back to the line `edge` [[|x|, y], ...] at the height `z` [[|x|, z], ...]. Its last `depth` metres are rebuilt, and a black strip runs from under the edge to the glass, which starts at `glass` [[|x|, y], ...].
    - `flat_panels`: list of `{"name", "outline": [[|x|, z], ...], "y": [from, to]}`: the black points inside become one even surface. `"new": true` replaces the faces instead (honeycomb holes, a raised plate); the new face reaches `grow` metres past the outline and lies `recess` metres deeper (negative: farther out).
  - `even_bonnet` (`reshape.py`, **only with the owner's word for that car**): one smooth surface, the same left and right, over the bonnet. `half` [[y, half width], ...], `y` [from, to], `blend` metres at the border, `recess` [|x|, y from, y to]: a sunk field that is filled, `above` [[y, z], ...]: what lies lower is not bonnet (wheel wells). Example: the Raikou.
  - `arch_lip` (fused wheels only): metres, like 0.8. The fender's edge is black from where it turns inwards, with a smooth border; everything closer to the middle than this |x| is black too, and the new liner stays whole. `arch_reach` (metres from the wheel centre, default 0.43) and `arch_inner` (|x|, default 0) limit this rule, for low fenders and for vents or decks close to a wheel. Example: Shiden.
  - `flatten` with `"open_below": true`: for a plate that stands proud right above an opening: the new skin follows only the paint beside and above it.
  - `painted_wing`: a wing in the body colour that opens with the lid, as part of `Tailgate`. A list of `x` (from this |x| outwards) and `above` ([[y, z], ...], just over the deck): what lies above gets no inner panel. Raise `triangles.Tailgate` for it.
  - `cabin.back_wall`: top height of the boot's back wall, for a deck lower than the shared interior.
  - `cabin.inside`: `[half width, rear end]` in metres: the shared floor and boot are pulled inside these, for a body that is narrower or shorter than they are.
  - `wheel_inner` (fused wheels only): how far out, as a share of the half width, the tyres are looked for (default 0.4). Raise it when parts under the body sit next to a tyre and `raw.py` says a wheel is not round enough.
  - `remove`: list of `{"name", "box"}`: faces Meshy added that hide the real shape, like a number plate in front of the grille. Stops when a box is empty.
  - `paint.even`: for a body Meshy painted in two colours: every texel whose colour times `weights` is above this becomes the paint colour, except on the lamps.
  - `rebuild`: new geometry in place of Meshy's, only with the owner's word for that car (`rebuild.py`, example: `Oni_R/car.json`). `bonnet`: a smooth windscreen and a clean black panel with two ribs, stripes (`stripe_colour`) and a sunk vent. `rear`: the diffuser opening with a flat tray and straight fins. Needs `clean_glass_edges`. `panel` (example: `Ryujin/car.json`): the whole black panel between the tail and the diffuser as one even surface with a flat sunk middle and one straight edge; small lamps lower than `below` are kept and laid onto it.
  - `glass.flat`: metres, like 0.05: points of the windscreen that lie closer than this to its smooth surface move onto it. Needs `clean_glass_edges`.
  - For a car whose details are modelled new (example for all of these: `Raiden_8/car.json`, **only with the owner's word for that car**):
    - `modelled` (`modelled.py`): new parts from outlines, the right side is given and mirrored. `colours` (at most 12) are flat fields in `Trim_Color`; `surfaces` are smooth surfaces the parts lie on (`view` front, side or top); `pieces` are rings and lids (`from`, `to`, `profile`), strips (`line`, `width` (one number, or a list spread along the line for a tapered strip), `section`) and free shapes (`rows`), each with the part it goes into (`*` = L and R); `wheels` is the wheel's profile. Leave `wheels` out to keep the library's wheels (`rim_style`). With `cabin.open` the shared interior goes, except its steering wheel; without it the normal interior stays. Extra parts: `Trim_Silver` (metal) and `Trim_Gloss` (glossy). `replace`: names of finished parts whose old shape goes completely, like the lid; their hinge and name stay.
    - `cutaway`: what goes to make room: a `box` with a polygon. Faces that look down under the car stay. Stops when it touches nothing.
    - `patches`: a badge or a ragged edge is cut out along a polygon and filled with one smooth surface through the skin around it. `skip`: a polygon whose points do not count for that surface. `through`: points [x, y, z] of the right side it must go through.
    - `wheels`: wheel centres and radii measured by hand, for wheels fused to the body with the front ones steered. `propose` cannot read such a car, so every line in its `car.json` is set by hand.
    - `paint.plain`: nothing of Meshy's painting stays. Black comes only from specks with `cut`. `paint.lines`: thin dark lines (`top` in (|x|, y) or `side` in (y, z), `width`; `z` [low, high] keeps a `top` line off what lies below it).
    - `cabin.door_inner`: triangles of a door's inner panel (default 250). Raise it for a deeply creased door whose panel cuts through the skin.
    - `doors.black`: `x` (least half width), `y` [from, to], `z` [from, to]: black parts on the door's skin below the window go into `Door_F*_Trim` and swing with the door. Without it they stay on the body and leave a hole in the open door. Example: Chishin X (side blades).
    - `edge_flaps`: metres, like 0.012. `swing_gap` can fold the narrow triangles at a door's edge over; slivers narrower than this that look inwards are cut off, or they darken the edge. Example: Shiden.
    - `cut_wheels`: true cuts out wheels that are loose like fused ones, so the arches get the clean edge and liner of `clean_arch`. Needs `wheels`. Example for this and the next three: Puroton.
    - `caliper_colour`: `[r, g, b]` for the calipers, which show between the spokes of open rims. `modelled.wheels.lip`: a silver ring round the spokes.
    - `cabin.wheel_drop`: metres the shared steering wheel goes down, for a lower dash.
    - A piece whose part is `Body_Paint` takes the shop colour (a wing, a piece of deck). `faces` (1 or -1) on a `patch`: which way it looks.
    - `hidden`: number of test rays per face, like 48. Faces of Meshy's body that nobody can see from outside go before anything is cut (inner walls were 70 % of the Rengoku), so the triangles go into the visible shape. Then most of Meshy's own bumpers, intakes and diffuser can stay. Try this first on every new car.
    - `paint.exact`: true, with `paint.plain` and a `cut` on every black speck: the parts are cut exactly along the outlines, however large the triangles are. No ragged borders. Example for both: `Rengoku_V12/car.json`.
    - `cabin.open`: a roadster, no shared firewall, boot or roof lining, and no door frame above this height.
    - `tailgate.black`: the whole lid is black in every shop colour. `tailgate.rear`: its straight rear end (y).
    - `mirrors.pull`: `[|x|, share]`: what of the mirrors lies farther out than |x| is pulled in to this share.
    - `glass.clear`: how dark the glass is in the previews (0 to 1, default 0.55).
    - `triangle_limit`: this car's own limit instead of 32,000.
    - `sheets` (`sheet.py`, example: `Hayate/car.json`): a new roof, rear window, deck and fender tops as two smooth surfaces, the same left and right, in place of Meshy's wavy skin. `inner` (roof, window, deck) and `outer` (side rails, fender tops) are grids of heights over (|x|, y); `line` is the border between them (y, |x|), `wall` the width of the narrow step there. `front` and `side`: where the new skin fades into Meshy's. `reach`: how far (inner, outer) Meshy's skin may lie from the new one and still move onto it. `parts`: the parts that lie on it; `step`: the size of their new triangles; `fill`: a top-view outline that becomes new skin as a whole, for places where Meshy's is torn. Adds the preview `top_rear`: close on the deck with a striped, glossy reflection, so waves show.
  - For a low car with a cab that leans far in (example: `Kitsune/car.json`):
    - `clean_glass_edges.inner`, `.lean`: how close to the middle the side windows reach (default 0.55 m) and how far they face sideways (default 0.5). Too strict, and the window frames come out torn.
    - `"last": true` on a speck: painted once more after the window edges, so no body colour is left on the frames.
    - `cabin.shoulder_drop`: metres, like 0.03. Where the door's skin lies flat, its inner side and the jamb go down instead of sideways.
    - `cabin.door_depth`: metres, default 0.05. How far the door's inner side lies behind its skin below the window. More (0.08) for a door that is hollow in the middle, else the inner side comes through.
    - `clean_arch.wall` 1.0 and `clean_arch.low`: keep the arch liner below a low bonnet and above the sill.
    - `rim_style` `"ten_spoke"`.
  - For an angular car of flat panels (example: `Kurokami/car.json`):
    - `facets`: degrees, like 20. Edges that bend more than this stay sharp in the shading, on the painted parts and the black body part. Leave out `smooth_body`. Good for wedge shapes, wrong for round ones.
    - `rim_style` `"y_spoke"`: ten spokes that split in two, with `behind_rim` so they stand out.
    - `"floor": true` on a `cutaway`: also takes faces that look down, like the fins of an old diffuser. The new pieces must then close the floor.
  - A speck, patch or cutaway takes its polygon as `outline` (|x|, z), `side` (y, z) or `top` (|x|, y).
- Too many triangles: add `"triangles": {"Trim": 5000}` (names and defaults: `TARGET` in `lowpoly.py`).
