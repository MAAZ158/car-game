# Asset pipeline progress (branch `asset-pipeline`)

Newest first. Routine (CLAUDE.md → "Asset pipeline"): after every step add an entry here, save previews to
`Assets/Previews/<date>_<step>/`, then commit and push to `asset-pipeline`.

## 2027-01-02 — Shinkaze: additional Street car (branch `cars`)
**Done**
- `Cars/Shinkaze/`: a new Street car that replaces nothing. Four doors with mirrors on the front ones, and a boot lid hinged at the rear window; the big wing is part of the lid and opens with it. One shop colour, no stripes. Branding is gone, the plate is blank.
- Most of the body is Meshy's own shape: bumpers, sills, bonnet, wing and roof. New: 14-spoke rims and tyres, headlights, grille net, intercooler, nets in the bumper and the bonnet vent, front lip, the strip with the two slots under the grille, windscreen cowl and wipers, side windows, door handles, taillights, reflectors, exhaust, roof fins, wheel arch liners. All lines were measured by hand, so there is no check sheet.
- Three builds: the second one removed the dents in the bonnet, boot lid and bumpers and gave the car an even front lip; the third one made the two slots under the grille even.
- No pipeline changes.

**Tested**
- Every check passes: 44 parts, 35,374 triangles of 36,000 (this car's own limit, for its four doors and round body), 7.14 studs wide (7.55 with mirrors), Meshy identifiers kept, no branding. Approved by the owner. The other cars were not checked (owner rule).

**Problems**
- Left for Phase 12: the doors' and the boot lid's trim brush the body while opening (fully open they touch nothing), and the small flaws in `Cars/Shinkaze/NOTES.md`. Not tested in Roblox.

**Previews:** `Previews/2027-01-02_shinkaze/`. **Next:** upload as a new Street car.

## 2027-01-01 — Chishin X: battle pass car, season 1 (branch `cars`)
**Done**
- `Cars/Chishin_X/`: a new car for battle pass season 1 (build label Hyper) that replaces nothing. Closed black roof, two doors with mirrors; the engine hatch opens, hinged at the roof end, with the engine under it. The big rear wing stands on the body. One shop colour, no stripes. Branding is gone, the plate is blank.
- Most of the body is Meshy's own shape: bumpers, front lip, diffuser, wing and rear grilles included. New: rims and tyres, headlights with light strips, side grilles and mouth net, windscreen cowl, door windows, engine hatch with louvres, ribbed spine and the engine, taillights, third brake light, four round exhausts, black lip on the bonnet vent, side blades around the door seam. All lines were measured by hand, so there is no check sheet.
- Three builds: the second one cleaned the rear wheel arch, the bonnet vent, the mouth net and the side intakes; the third one set the headlights flush with the body and lets the front half of each side blade swing with its door.
- Pipeline, only used when a car asks for it: a list for `width` on a strip (tapered strips) and `doors.black` (black parts on the door's skin swing with the door) (`_Pipeline/README.md`).

**Tested**
- Every check passes: 38 parts, 31,896 triangles of 32,000, 7.06 studs wide (7.30 with mirrors), Meshy identifiers kept, no branding. Approved by the owner. The other cars were not checked (owner rule).

**Problems**
- Left for Phase 12: the doors' and the hatch's trim brush the body while opening (fully open they touch nothing), and the small flaws in `Cars/Chishin_X/NOTES.md`. Not tested in Roblox.

**Previews:** `Previews/2027-01-01_chishin_x/`. **Next:** upload as the battle pass car. No dealership price and no random spawn until the owner decides how the pass works.

## 2026-12-29 — Rengoku V12: additional Hyper car (branch `cars`)
**Done**
- `Cars/Rengoku_V12/`: a new Hyper car that replaces nothing. Closed roof, two doors with mirrors; the black engine cover opens, hinged at the roof end, with the engine under it. The tail with its spoiler lip stays on the body. One shop colour, no stripes. Branding is gone, the plate is blank.
- Most of the body is Meshy's own shape, bumpers, intakes and diffuser included. New: rims and tyres, Y light strips, headlights, radiators, front mouth, windscreen cowl, door windows, engine cover with louvres and the engine, hexagon exhausts, taillights, fins on the rear bumper, sill edges, back walls of the front mouth and the side intakes. All lines were measured by hand, so there is no check sheet.
- Two builds: the second one closed the holes in the front mouth, made both front intakes alike, put dark walls in the side intakes, gave the sills a black edge and removed stray body colour at the roof edge, the windscreen and the rear bumper.
- Pipeline, only used when a car asks for it: `hidden` (removes faces of Meshy's body that nobody can see from outside, so the triangles go into the visible shape) and `paint.exact` (cuts the parts exactly along the outlines) (`_Pipeline/README.md`).

**Tested**
- Every check passes: 38 parts, 31,420 triangles of 32,000, 7.12 studs wide (7.57 with mirrors), Meshy identifiers kept, no branding. Approved by the owner. The other cars were not checked (owner rule).

**Problems**
- Left for Phase 12: the doors' and the engine cover's trim brush the body while opening (fully open they touch nothing), and the small flaws in `Cars/Rengoku_V12/NOTES.md`. Not tested in Roblox.

**Previews:** `Previews/2026-12-29_rengoku_v12/`. **Next:** upload as a new Hyper car.

## 2026-12-27 — Puroton: additional Hyper car (branch `cars`)
**Done**
- `Cars/Puroton/`: a new Hyper car that replaces nothing. Open top with a clear windscreen in a black frame; two doors with mirrors; the black engine cover opens, hinged behind the headrests. The rear wing stays on the body. One shop colour, no stripes. Branding is gone, the plate is blank.
- New in place of Meshy's shapes: rims and tyres, lamps, windscreen, cabin, front lip and mouth, front intakes with frames, side intakes, diffuser with fins, rear wing and the deck under it, the engine cover's grilles, pipes and ribs. Acid green calipers. All lines were measured by hand, so there is no check sheet.
- Two builds: the second one gave the front intakes clean frames, closed the gap behind the rear wheel, removed a long splinter by the diffuser, evened the deck under the wing and gave the headrest hoops a clean black edge.
- Pipeline, only used when a car asks for it: `cut_wheels`, `caliper_colour`, `modelled.wheels.lip`, `cabin.wheel_drop`, `faces` on a `patch`, and new pieces in the shop colour (`Body_Paint`) (`_Pipeline/README.md`).

**Tested**
- Every check passes: 39 parts, 34,953 triangles of 36,000 (this car's own limit, for its open cabin and rims), 7.05 studs wide, also with the mirrors, Meshy identifiers kept, no branding. Approved by the owner. The other cars were not checked (owner rule).

**Problems**
- Left for Phase 12: the doors' trim and the engine cover's trim brush the body while opening (fully open they touch nothing), and the small flaws in `Cars/Puroton/NOTES.md`. The windscreen frame is low: check the driver's view. Not tested in Roblox.

**Previews:** `Previews/2026-12-27_puroton/`. **Next:** upload as a new Hyper car.

## 2026-12-26 — Shiden: Hyper car (branch `cars`)
**Done**
- `Cars/Shiden/`: the Hyper car that takes the place of the Aurex Zenith placeholder. Two doors with mirrors; the rear window opens, hinged at the roof. The gaps between the cabin and the rear wings are really open. One shop colour, no stripes. Branding is gone, the plate is blank.
- New in place of Meshy's shapes: headlights, grille with a closed tunnel behind it, front splitter, bonnet vent panels, side intakes, door windows with their frame, rear window, taillights with their panels, two round exhausts in the middle, diffuser with fins, inner edges of the wheel arches. Rims with five split spokes. All lines were measured by hand (wheels fused to the body), so there is no check sheet.
- Two builds: the second one closed holes in the front end, cleaned up the rear window's frame and made the third brake light whole.
- Pipeline, only used when a car asks for it: `arch_reach` and `arch_inner` (limits for `arch_lip`), `edge_flaps` (cuts off folded slivers at a door's edge), `cabin.door_inner` (triangles of a door's inner panel) (`_Pipeline/README.md`).

**Tested**
- Every check passes: 40 parts, 31,842 triangles of 32,000, 7.15 studs wide (7.48 with mirrors), Meshy identifiers kept, no branding. Approved by the owner. The other cars were not checked (owner rule).

**Problems**
- Left for Phase 12: a ragged top edge inside the door windows, the doors' trim and the rear window's frame brush the body while opening (fully open they touch nothing), and the small flaws in `Cars/Shiden/NOTES.md`. The lowest car so far (3.85 studs): check the driver's head. Not tested in Roblox.

**Previews:** `Previews/2026-12-26_shiden/`. **Next:** upload in place of the Aurex Zenith placeholder.

## 2026-12-26 — Fujin: additional Super car (branch `cars`)
**Done**
- `Cars/Fujin/`: a new Super car that replaces nothing. Two doors with mirrors; the rear window opens, hinged at the roof. One shop colour, no stripes. Branding is gone, the plate is blank.
- New in place of Meshy's shapes: headlights, front intakes with honeycomb, front side fins, door windows with their frame, side skirts, round taillights, black band under the spoiler, exhausts, diffuser with fins, rain light, inner edges of the wheel arches. Rims with ten slim spokes. All lines were measured by hand (wheels fused to the body), so there is no check sheet.
- Two builds: the second one closed a gap under the roof and a slit at the sill, gave the doors a clean lower edge with new side skirts, and removed dark specks on the front lip and a faint ring on the left front wing.
- Pipeline, only used when a car asks for it: `z` on a `paint.lines` entry keeps a line off what lies below it (`_Pipeline/README.md`).

**Tested**
- Every check passes: 40 parts, 31,977 triangles of 32,000, 6.95 studs wide (7.50 with mirrors), Meshy identifiers kept, no branding. Approved by the owner. The other cars were not checked (owner rule).

**Problems**
- Left for Phase 12: the doors' trim and the rear window's frame briefly brush the body while opening (fully open they touch nothing), and the small flaws in `Cars/Fujin/NOTES.md`. Not tested in Roblox.

**Previews:** `Previews/2026-12-26_fujin/`. **Next:** upload as a new Super car.

## 2026-12-26 — Kurotora: additional Super car (branch `cars`)
**Done**
- `Cars/Kurotora/`: a new Super car that replaces nothing. Two doors with mirrors; the engine cover opens with the black rear wing. Branding is gone, the plate is blank.
- New in place of Meshy's shapes: headlights, all grilles with their honeycomb, taillights, diffuser with fins, exhaust frames, wing, front lip, side blades, door windows with their frame, inner edges of the wheel arches. Rims with five split spokes. All lines were measured by hand (wheels fused to the body), so there is no check sheet.
- Two builds: the second one brought the front lip, new side blades and door windows, closed the light slits at the wheel arches and set the exhaust tips further in.
- Pipeline, only used when a car asks for it: `cabin.door_depth` (how far the door's inner side lies behind its skin, `_Pipeline/README.md`).

**Tested**
- Every check passes: 39 parts, 31,898 triangles of 32,000, 7.02 studs wide (7.24 with mirrors), Meshy identifiers kept, no branding. Approved by the owner. The other cars were not checked (owner rule).

**Problems**
- Left for Phase 12: the left door's trim briefly brushes the body at about 7 degrees while opening, and the small flaws in `Cars/Kurotora/NOTES.md`. Not tested in Roblox.

**Previews:** `Previews/2026-12-26_kurotora/`. **Next:** upload as a new Super car.

## 2026-12-26 — Arashikage: additional Super car (branch `cars`)
**Done**
- `Cars/Arashikage/`: a new Super car that replaces nothing. Two doors with mirrors; the engine cover opens with the ducktail and the big black rear wing. Branding and the side stripe are gone, the plate is blank.
- New in place of Meshy's shapes: headlights, bonnet vents, front net, light bar, the whole rear bumper, ribs on the engine cover, ducktail, wing, roof fins, blades at the wheels. Rims with ten slim spokes. All lines were measured by hand (wheels fused to the body), so there is no check sheet.
- Two builds: the second one closed an uneven slot in the ducktail and cleaned up the bonnet vents. No pipeline changes.

**Tested**
- Every check passes: 39 parts, 31,269 triangles, 7.06 studs wide (7.40 with mirrors), Meshy identifiers kept, no branding. Doors and engine cover touch nothing, even while opening. Approved by the owner. The other cars were not checked (owner rule).

**Problems**
- Left for Phase 12: small flaws at the bonnet vents, rear wheel edge, front panel line, light bar and inside the rear side windows (`Cars/Arashikage/NOTES.md`). Not tested in Roblox.

**Previews:** `Previews/2026-12-26_arashikage/`. **Next:** upload as a new Super car.

## 2026-12-25 — Kurokami: additional Super car (branch `cars`)
**Done**
- `Cars/Kurokami/`: a new Super car that replaces nothing. Two doors with mirrors, a body-colour engine cover hinged at the roof, closed black roof. Branding is gone, the plate is blank.
- New in place of Meshy's shapes: headlights, front intakes with nets, the whole rear end, engine windows. Rims with ten split spokes. All lines were measured by hand (wheels fused to the body), so there is no check sheet.
- Updated 2026-12-26 with a second build: the bonnet's front seam is an even curve, the ragged edges inside the side windows are gone, a black wall behind the seats closes the cabin, and the unneeded part `Chrome` is gone.
- Pipeline, only used when a car asks for it: `facets` (sharp creases between flat panels) and `rim_style: y_spoke` (`_Pipeline/README.md`).

**Tested**
- Every check passes: 38 parts, 31,133 triangles, 7.04 studs wide (7.53 with mirrors), Meshy identifiers kept, no branding. Approved by the owner. The other cars were not checked (owner rule).

**Problems**
- Left for Phase 12: tiny blue flecks at the rear edge of the side windows, doors and engine cover brush the black frame while they open, and the other points in `Cars/Kurokami/NOTES.md`. Not tested in Roblox.

**Previews:** `Previews/2026-12-26_kurokami/` (first build: `Previews/2026-12-25_kurokami/`). **Next:** upload as a new Super car. Idea for later: doors that open upwards.

## 2026-12-25 — Kitsune: additional Super car (branch `cars`)
**Done**
- `Cars/Kitsune/`: a new Super car that replaces nothing. Two doors with mirrors, a black lid hinged at the roof (rear window and engine cover), black cab and roof. Branding is gone, the plate is blank.
- New in place of Meshy's shapes: headlights, tail panel with red light strips, grille slats, two high exhausts, the whole rear bumper panel (plate, reflectors, blades, diffuser fins), ribs over the engine, backs of the front intakes. Rims with ten slim spokes.
- All lines were measured by hand (wheels fused to the body), so there is no check sheet.
- Two builds: the second one brought the new rear bumper.
- Pipeline, only used when a car asks for it: `clean_glass_edges.inner` and `.lean`, `last` on a speck, `cabin.shoulder_drop`, `clean_arch.low`, `floor` on a `cutaway`, `rim_style: ten_spoke` (`_Pipeline/README.md`). For every car: the distance calculation in `seams.py` was rewritten to run faster.

**Tested**
- Every check passes: 40 parts, 30,389 triangles, 7.15 studs wide (7.38 with mirrors), Meshy identifiers kept, no branding. Approved by the owner. The other cars were not checked (owner rule), so the faster `seams.py` has only been run on Kitsune here.

**Problems**
- Left for Phase 12: torn spot behind the left side window, light showing through the top of the front wheel arches, small ragged black bit at the rear bumper's lower right corner, slight waves in the roof, wiper lump at the windscreen, front tyres stick out a little, doors and lid brush the body while they open (see also `Cars/Kitsune/NOTES.md`). Not tested in Roblox.

**Previews:** `Previews/2026-12-25_kitsune/`. **Next:** upload as a new Super car. Idea for later: doors that open upwards.

## 2026-12-25 — Hayate: additional Sport car (branch `cars`)
**Done**
- `Cars/Hayate/`: a new Sport car that replaces nothing. Two doors with mirrors, a glass hatch hinged at the roof (window, deck and middle of the spoiler), black roof and spoiler. Emblems, red marks and plate text are gone.
- New and mirrored in place of Meshy's shapes: headlights, taillights with a red bar, grille slats, spoiler, diffuser fins, four exhaust tips, reflectors, cowl. Rims with five split double spokes.
- All lines were set by hand (`propose` stopped: wheels fused to the body).
- Three builds. The second one fixed what the first one's previews showed: crumpled spoiler, torn hatch edges, wavy diffuser fins, a hole at the front arch and a dark spot on the right rear fender.
- The third one, after the owner's review: roof, rear window, deck and fender tops are two new smooth surfaces, the same left and right, with straight thin gaps beside the hatch. New quarter windows with an even black frame, clean pillar edges and intake slots. The door gap at the rear top corner is closed; the door handles now belong to the doors.
- Pipeline, only used when a car asks for it: `sheets` (`sheet.py`) for such new top surfaces, with the preview `top_rear` (striped reflection, so waves show); `rim_style: split_5spoke`; `modelled` with the library's wheels and the normal interior (`_Pipeline/README.md`).

**Tested**
- Every check passes: 40 parts, 31,942 triangles, 6.71 studs wide (7.55 with mirrors), Meshy identifiers kept, no branding. The hatch was opened in steps from 0.5 to 60 degrees and touches nothing. Between the builds the cutting and reduction steps were tried out on their own. Approved by the owner. The other cars were not checked (owner rule).

**Problems**
- Left for Phase 12: small dark flecks along the windscreen pillars (a few more on the left than in build 2), the front top corners of the doors brush the body while they open, a soft crease on the fender tops, slightly ragged outer front intakes, blue flecks inside the cabin, tyres stick out a little (`Cars/Hayate/NOTES.md`). Not tested in Roblox.

**Previews:** `Previews/2026-12-25_hayate/`. **Next:** upload as a new Sport car.

## 2026-12-24 — Build label: Ryujin, Oni V8 and Raiden 8 are Sport (branch `cars`)
**Done**
- "Rarity" is now only our own build label; the game itself has none. `car.json` and `NOTES.md` of Ryujin, Oni V8 and Raiden 8 say Sport instead of Super, and the lines about a Super list are gone. Older entries below keep the old word.

**Tested:** text only, nothing was rebuilt. **Next:** Hayate, an additional Sport car.

## 2026-12-24 — Raiden 8: additional Super car, open top (branch `cars`)
**Done**
- `Cars/Raiden_8/`: a new Super car that replaces nothing. No roof, two doors with mirrors and small quarter windows, a black rear lid that opens. Logos, lettering and plates are gone.
- Its own rims, tyres, headlights, taillights, grilles and cabin, modelled new and mirrored, so both sides are the same.
- After the owner's first look: the dented rear lid and the black band between the taillights are now smooth, symmetric panels, and the loose sticks beside the mirrors became quarter windows with clear glass.
- All lines were set by hand (`propose` cannot read steered front wheels).
- Pipeline, only used when a car asks for it: `modelled.py` (new parts from outlines), `cutaway`, `patches`, `wheels`, `cabin.open`, `mirrors.pull`, `glass.clear`, `tailgate.black`, `tailgate.rear`, `paint.plain`, `triangle_limit` (`_Pipeline/README.md`).

**Tested**
- Every check passes: 39 parts, 39,962 triangles (limit 40,000 for this car only), 7.09 studs wide (7.53 with mirrors), Meshy identifiers kept, no branding. Approved by the owner. The other cars were not checked (owner rule).

**Problems**
- Left for Phase 12: taillight strips a bit thick and too orange, faint edge under each taillight's outer end, torn lower ends on the wheel arches, steering wheel without spokes, angular seat backs, lid and door trim brush the body while opening, `taillight.jpg` is an old picture (`Cars/Raiden_8/NOTES.md`). Not tested in Roblox.

**Previews:** `Previews/2026-12-24_raiden-8/`. **Next:** upload as a new Super car; the light strips need a glowing (Neon) material. Idea for later: doors that open upwards.

## 2026-12-24 — Oni V8: additional Super car (branch `cars`)
**Done**
- `Cars/Oni_V8/`: a new Super car that replaces nothing. Two doors, a glass hatch hinged at the roof, mirrors as part of the doors, four exhaust tips. Emblems and lettering are gone, plate blank.
- All door and hatch lines were set by hand (`propose` found no front door line). The black rear panel is new, smooth geometry.
- Pipeline, only used when a car asks for it: `clean_arch.<F|R>.wall`, the size of the wall behind the wheel (`_Pipeline/README.md`).

**Tested**
- Every check passes: 39 parts, 31,730 triangles, 6.81 studs wide (7.56 with mirrors), Meshy identifiers kept, no branding. Approved by the owner. The other cars were not checked (owner rule).

**Problems**
- The wheels stick out about 0.1 stud on each side; the owner accepts that.
- Left for Phase 12: rough fender vents, blue piece in the side windows near the mirrors, jagged door gap at the handles and window line, dot on the left door, fold and small gap at the rear panel's lower right, crumpled bonnet vent, uneven grille, faint wiper traces (`Cars/Oni_V8/NOTES.md`). Not tested in Roblox.

**Previews:** `Previews/2026-12-24_oni-v8/`. **Next:** upload as a new Super car.

## 2026-12-24 — Ryujin: Super car, replaces the Nyx Spectre placeholder (branch `cars`)
**Done**
- `Cars/Ryujin/` (in-game "Ryūjin"): two doors, a normal boot lid, body-colour roof panel with black roof sides, mirrors as part of the doors, two exhaust tips. Logos, lettering and plate are gone.
- After the owner's first look: the crumpled black panel at the back was replaced by one smooth, symmetric surface with a flat sunk middle and a straight edge above the diffuser. The red lamps stay; the exhaust tips are plain black inside.
- Pipeline, only used when a car asks for it: `rebuild.panel` (`_Pipeline/README.md`).

**Tested**
- Every check passes: 38 parts, 31,698 triangles, 6.69 studs wide (7.56 with mirrors), Meshy identifiers kept, no branding. Looked at straight from behind too (`rear.jpg`). The other cars were not checked (owner rule).

**Problems**
- Left for Phase 12: black slivers beside the boot lid seam, taillight upper arm short and slightly uneven, wavy reflections between the bonnet slits and along the door bottoms, chrome grille bars missing (`Cars/Ryujin/NOTES.md`). Not tested in Roblox.

**Previews:** `Previews/2026-12-24_ryujin/`. **Next:** upload in place of the Nyx Spectre.

## 2026-12-23 — Raikou: Sport car, replaces the Kestrel GT placeholder (branch `cars`)
**Done**
- `Cars/Raikou/`: two doors, a rear engine lid with ducktail and grille that opens as one piece, one mirror only (left, part of its door), two exhaust tips, plate blank. Side stripes, crest and lettering are gone.
- After the owner's first look: the lid outline is the same on both sides, the rear arches are black inside, the bonnet is one smooth symmetric surface.
- Pipeline, only used when a car asks for it: `mirrors.only` (a car with one mirror) and `even_bonnet` (`_Pipeline/README.md`).

**Tested**
- Every check passes: 38 parts, 30,663 triangles, 7.11 studs wide (7.14 with the mirror), Meshy identifiers kept, no branding. The other cars were not checked (owner rule).

**Problems**
- Left for Phase 12: black oval behind both rear arches, faint bonnet vent slot, small bonnet dent near the headlight, wipers, front ducts, headlight rings and window frames not chrome yet (`Cars/Raikou/NOTES.md`). Not tested in Roblox.

**Previews:** `Previews/2026-12-23_raikou/`. **Next:** upload in place of the Kestrel GT.

## 2026-12-23 — Shogin: additional Street car (branch `cars`)
**Done**
- `Cars/Shogin/`: a new Street car that replaces nothing. Two doors, a normal boot lid, mirrors as part of the doors, four exhaust tips, plate blank.
- After the owner's first look: cleaner boot-lid edges along the taillights, the dents where the logos were smoothed out, darker rims with dark brakes behind them.
- Pipeline, only used when a car asks for it: `propose --mirror-lines` (the right side takes the left side's door and window lines) and `behind_rim` (dark brakes, the inside of the rim goes to the tyre).

**Tested**
- Every check passes: 38 parts, 31,881 triangles, 6.85 studs wide (7.59 with mirrors), Meshy identifiers kept, no branding. The other cars were not checked (owner rule).

**Problems**
- Left for Phase 12: light patches in the fog lamp openings, rough wheel arch edges, blue specks by the wipers, small notches at the boot lid's lower corners, wavy door sill line (`Cars/Shogin/NOTES.md`). Doors and boot lid brush the body slightly while opening. Not tested in Roblox.

**Previews:** `Previews/2026-12-23_shogin/`. **Next:** upload and a new Street entry.

## 2026-12-23 — Oni R: additional Street car (branch `cars`)
**Done**
- `Cars/Oni_R/`: a new Street car that replaces nothing. Two doors, an engine cover on the rear deck with the wing on it, mirrors as part of the doors, plates blank.
- After the owner's first look: new clean bonnet panel with two ribs, stripes and a sunk vent, flat diffuser with four straight fins, cleaner black edges, wiper gone.
- Pipeline, only used when a car asks for it: `rebuild` (new `rebuild.py`), `remove`, `cut` on exact specks, `paint.even`, `glass.flat`, `wheel_inner`, `cabin.inside`, oval `exhaust` tips, `propose --engine-cover`; `glb_to_source.py` also takes a zip with a large FBX (`_Pipeline/README.md`).
- Owner rule in the README and the `/car` skill: `--check` only for a finished car that is itself rebuilt, never on the other cars.

**Tested**
- Every check passes: 38 parts, 31,329 triangles, 7.15 studs wide (7.52 with mirrors), Meshy identifiers kept, no branding.
- After that build, unused switches from dropped fixes were removed from the pipeline. That clean-up was only read through and compiled; no car was rebuilt with it, and the other cars were not checked (owner rule).

**Problems**
- Left for Phase 12: exhaust length, wavy engine-cover seam, dent at the left door's top corner, tiny dots on the bumpers (`Cars/Oni_R/NOTES.md`). Doors and cover brush the body slightly while opening. Not tested in Roblox.

**Previews:** `Previews/2026-12-23_oni-r/`. **Next:** upload and a new Street entry.

## 2026-12-23 — Side mirrors are part of the doors (branch `cars`)
**Done**
- Owner rule, now the default for every new car: side mirrors are body colour and part of `Door_FL` / `Door_FR`, never separate parts. Applied to Kaminari GT, Kuro Ryū and Shinobi (its mirrors were black).
- **For the integration:** there are no `Door_F*_Mirror` parts or overlays any more. Take them off the shop's paint list; this replaces the notes in the two entries below. All three cars must be uploaded from the new `Export/` files.
- Pipeline: the mirrors join the door mesh, the body width is measured without them (limits unchanged at 7.2 and 7.6 studs), and `propose` writes the `mirrors` line itself.

**Tested**
- Every check passes. Parts: Kaminari GT 40 → 38, Kuro Ryū 41 → 39, Shinobi 39 → 37. At most 31,894 triangles and 7.59 studs with mirrors.
- `build --check` of Kaze RS and Kuro: accepted, 0.000 mm.
- Doors and boot lids clip nothing when open. Kaminari GT and Kuro Ryū also touch nothing on the way.

**Problems**
- Shinobi still grazes its trim while opening, as before: doors up to 16°, boot lid up to 6°.
- Kaminari GT has two tiny dark specks at the mirror foot. No new car has been built from a proposed `mirrors` line yet. Not tested in Roblox.

**Previews:** `Previews/2026-12-23_kaminari-gt/`, `2026-12-23_kuro-ryu/`, `2026-12-23_shinobi/`. **Next:** upload the three cars again.

## 2026-12-22 — Kaminari GT: additional Street car (branch `cars`)
**Done**
- `Cars/Kaminari_GT/`: a new Street car that replaces nothing. Two doors, boot lid with the wing on it, three red bars a side, three projectors a side, body-coloured mirrors, plates blank.
- **For the integration:** the shop must also paint `Door_FL_Mirror` and `Door_FR_Mirror` on this car (`Cars/Kaminari_GT/NOTES.md`).
- After the owner's first look: bonnet edge lowered into one even curve, bumpers without facets, lower intake and rear panels flat.
- Pipeline, only used when a car asks for it in `car.json`: `bonnet_edge`, `flat_panels` and `clean_normals` (new `reshape.py`), `arch_lip`, `paint.clean_trim`, `side_lamps.x` (`_Pipeline/README.md`). `glass.calm` now leaves fixed rear windows alone, and `propose` no longer crashes on this body.

**Tested**
- Every check passes: 40 parts, 31,906 triangles, 6.97 studs wide (7.58 with mirrors), largest file 2.5 MB, Meshy identifiers kept, no branding.
- Doors and boot lid swept from closed to fully open at about 30 angles each: they touch nothing.
- `build --check` of Kaze RS, Kuro, Shinobi and Kuro Ryū with the final pipeline: accepted, 0.000 mm.

**Problems**
- `smooth_body` made the reflections worse on this car, so it is off. Small flaws are listed in its `NOTES.md`. Not tested in Roblox.

**Previews:** `Previews/2026-12-22_kaminari-gt/`. **Next:** upload, a new Street entry, and the mirrors in the shop's paint list.

## 2026-12-22 — Kuro Ryū: new Street car (branch `cars`)
**Done**
- `Cars/Kuro_Ryu/`: two doors, glass hatch with the wing on it, three round lamps a side in smoked housings, twin exhaust, body-coloured mirrors, logos and front plate gone, rear plate blank.
- **For the integration:** the shop must also paint `Door_FL_Mirror` and `Door_FR_Mirror` on this car (`Cars/Kuro_Ryu/NOTES.md`).
- Pipeline, only used when a car asks for it in `car.json`: `side_lamps`, `lamps.*.inner`, outlines for exact `specks`, `exhaust`, `painted_wing`, `cabin.back_wall`, `swing_gap`, `mirrors.paint`, `glass.calm`, `flatten.open_below` (`_Pipeline/README.md`).

**Tested**
- Every check passes: 41 parts, 31,752 triangles, 6.95 studs wide (7.59 with mirrors), largest file 2.3 MB, Meshy identifiers kept, no branding.
- Doors and hatch swept from closed to fully open at about 30 angles each: they touch nothing.
- `build --check` of Kuro Ryū, Kaze RS, Kuro and Shinobi with the final pipeline: accepted, 0.000 mm.

**Problems**
- Small flaws are listed in its `NOTES.md`. Not tested in Roblox.

**Previews:** `Previews/2026-12-22_kuro-ryu/`. **Next:** upload and add the mirrors to the shop's paint list.

## 2026-12-20 — Kaze RS back to v2, smoothing off (branch `cars`)
**Done**
- `smooth_body` removed from the Kaze RS's `car.json` (it made the hood scoop worse) and the car rebuilt. `Cars/Kaze_RS_Meshy/Export/` is v2 again and is the `--check` baseline. The deterministic fix in the pipeline stays.

**Tested**
- `build --check` against v2 (`ac0a62c`): accepted, 44 parts, 31,472 triangles, vertices 0.000 mm, textures identical. The same against the new export.

**Problems**
- None new; the v2 flaws in its `NOTES.md` remain. Not tested in Roblox.

**Previews:** `Previews/2026-12-20_kaze-rs-meshy/` (replaced). **Next:** owner's look, then upload.

## 2026-12-20 — Kaze RS v3: smoothed body, new check baseline (branch `cars`)
**Done**
- Kaze RS rebuilt with `smooth_body` 0.6 (`crease_deg` 8). Seats stay red. `Cars/Kaze_RS_Meshy/Export/` replaced: from now on `--check` compares with this version, not with v2.

**Tested**
- Every check passes: 44 parts, 31,440 triangles, largest move 1.25 cm (limit 1.5), nothing clips when fully open.
- `build --check` against the new baseline: accepted, 0.000 mm.

**Problems**
- The gain is small, because this body was already fairly smooth. The hood vent got flatter with a ragged left end, and there are jagged highlights above the left headlight and on the bumper. Not tested in Roblox.

**Previews:** `Previews/2026-12-20_kaze-rs-meshy/`. **Next:** owner's look: keep v3 or go back to v2 (`ac0a62c`).

## 2026-12-20 — Kuro rebuilt: smoothed, chrome rims, black seats, tail in body colour (branch `cars`)
**Done**
- Kuro: `smooth_body` 0.6, black seats, bright chrome rims by default (one `Rim` per wheel, the shop can still colour them), tail panel between the lamps in the body colour. `Cars/Kuro/Export/` replaced.
- New opt-in keys in `car.json`: `rim_colour`, and `crease_deg` inside `smooth_body`. With the normal limit of 25 degrees the Kuro's long shoulder line turned lumpy; with 8 it is nearly clean.

**Tested**
- Every check passes: 36 parts, 29,474 triangles, largest move 1.29 cm (limit 1.5), nothing clips when fully open.
- Kuro `build --check` three times in a row against the new export: accepted each time with identical output, 0.000 mm.
- Kaze RS and Shinobi `build --check` after the pipeline change: accepted, 0.000 mm.

**Problems**
- Small glints on the shoulder line and the front corners of the hood, black nicks under the spoiler, frayed rear arches. Not tested in Roblox.

**Previews:** `Previews/2026-12-20_kuro/`. **Next:** the Kaze RS with the same smoothing.

## 2026-12-20 — Car pipeline: the check gives the same answer every time (branch `cars`)
**Done**
- `_Pipeline/split.py`: a tiny crumb joins the neighbour it touches most. Three crumbs on the Kuro's doors touch paint and glass equally often, and Python's order of text sets, new on every start, decided. The tie is now settled by name.

**Tested**
- Kuro `build --check` three times in a row: the same result every time, textures included.
- All three say "not accepted" against the Kuro's current `Export/`, because that one was built with another draw of those ties. With that draw forced in a scratch copy: accepted, 0.000 mm. The rebuild that follows replaces it.
- Kaze RS `build --check`: accepted, vertices 0.000 mm (no ties there).

**Next:** rebuild the Kuro and the Kaze RS.

## 2026-12-20 — Preview file to open in Blender (branch `cars`)
**Done**
- After each build the car pipeline also saves `<Car>/Blender/<Car>_preview.blend`: the finished car in the colours of the preview renders, in Material Preview, framed (`_Pipeline/preview_file.py`). Not in git. Export and checks unchanged.
- Made for the Shinobi from its existing export file, no rebuild.

**Tested**
- Opened the Shinobi file in Blender: paint, glass and lamps show, car framed. The export file did not change. Not yet run as part of a full build.

**Next:** owner's look at the Shinobi, then upload.

## 2026-12-20 — Shinobi smoothed, black seats (branch `cars`)
**Done**
- New opt-in step `_Pipeline/smooth.py` (`smooth_body` in `car.json`): takes bumps and waves out of the shop-coloured parts and cleans their shading. Seams, lamp and vent outlines, arch edges and creases do not move.
- New opt-in key `interior_colour`. The Shinobi's seats are black.
- Shinobi is a Stock beginner car. `Cars/Shinobi/Export/` replaced.

**Tested**
- Kaze RS `build --check`: accepted, identical to v2 (44 parts, 31,472 triangles, vertices 0.000 mm).
- Shinobi: every check passes. 39 parts, 27,903 triangles, largest move 1.45 cm (limit 1.5), 95 % of the points under 0.33 cm.

**Problems**
- The crease where the front fenders meet the doors is smaller but still there: it sits on the seam, which is protected.

**Previews:** `Previews/2026-12-20_shinobi/`, before and after in `smooth_compare.jpg`. **Next:** owner's look, then upload.

## 2026-12-20 — Shinobi built, and watch mode for the car pipeline (branch `cars`)
**Done**
- New car: `Cars/Shinobi/Export/`, notes in `Cars/Shinobi/NOTES.md`. Two doors, boot lid with the spoiler on it, fixed rear window.
- Mirrors are parts of their own (`Door_FL_Mirror`, `Door_FR_Mirror`), so they swing with the doors and the shop never paints them.
- Clean window edges, straight sill, round wheel arches with a new black liner, leftover tyre bits gone.
- `process_car.py ... --watch` opens a Blender window that shows the car after every step and stays open at the end.
- Pipeline, only used when a car asks for it in `car.json`: `mirrors`, `clean_arch`, `wheel_cut_margin`, `clean_glass_edges.bars`, `glass.rear.outline` (`_Pipeline/README.md`).

**Tested**
- Kaze RS `build --check`: accepted, identical to v2 (44 parts, 31,472 triangles, vertices 0.000 mm).
- Shinobi: every check passes. 39 parts, 27,923 triangles, largest file 2.0 MB, 7.11 studs wide (7.49 with mirrors), open doors and boot lid clip nothing, Meshy identifiers kept, no branding.

**Problems**
- Kuro's `--check` was skipped: it is unreliable, the same code passes one run and fails the next.
- The doors' inner trim grazes the body in the first 18 degrees. Looks: ragged bits at the spoiler's corners, uneven front fenders, small light gaps in the open boot.

**Previews:** `Previews/2026-12-20_shinobi/`. **Next:** owner's look at the previews, then class, rarity and upload.

## 2026-12-20 — Kuro polished and rebuilt (branch `cars`)
**Done**
- `Cars/Kuro/Export/` replaced. Clean window and sill edges, four equal round headlights, one wide grille, chrome bumpers as their own part (`Chrome`), hood scoop and boot floor closed, classic 5-spoke rims.
- Last touches: wipers in one colour, the notch between the outer taillight bars is gone, the hood stripes end straight.
- Pipeline, only used when a car asks for it in `car.json`: `clean_glass_edges`, `clean_sill_edge`, `chrome`, `panels`, `rim_style`, separate lamp outlines, exact repaint boxes (`_Pipeline/README.md`).

**Tested**
- Kaze RS `build --check`: accepted, identical to v2 (44 parts, 31,472 triangles, vertices 0.000 mm, textures the same).
- Kuro: every check passes. 36 parts, 29,478 triangles, largest file 2.9 MB, open doors and boot lid clip nothing, Meshy identifiers kept, no branding. No holes left in the lamps.

**Problems**
- Looks, not checks: frayed paint edge on the rear wheel arches, dark smudges between the tail panels, a small black nick under the spoiler, tiny holes in the wipers.
- `Chrome` has no texture: it needs a metal material in Roblox, and the shop must not paint it.

**Previews:** `Previews/2026-12-20_kuro/`. **Next:** owner's look at the previews, then upload from Maaz's PC.

## 2026-12-20 — Guard hook and `/car` skill for Claude Code (branch `cars`)
**Done**
- `.claude/hooks/guard.py`, switched on in `.claude/settings.json`. On `cars` it blocks edits to `src/`, pushes to other branches, and commits with `src/`, `Source/`, files over 25 MB or a private word.
- The private words are in `.claude/guard-private.txt`, which stays on each PC. Without it, commits go through with a warning.
- `/car propose <Car>` and `/car build <Car>` run the pipeline with the standing rules. Only the owner can start them.

**Tested**
- `python .claude/hooks/test_guard.py`: all cases pass.

**Problems**
- The hook reads the command text. It stops slips, not a script that runs git by itself. Files must be staged in one command and committed in the next.

**Next:** first real use of `/car` with the next Meshy car.

## 2026-12-20 — Kuro built and exported (branch `cars`)
**Done**
- Kuro approved and built: `Cars/Kuro/Export/`, notes in `Cars/Kuro/NOTES.md`. The blobs beside the taillamps are black now.
- New shared step `_Pipeline/interior.py`: fits seats, dash and steering wheel into each cabin, and leaves out the old roof lining when it was made for another roof.
- `doors.py` finds the old door cards by each door's name and hinge. It also joins a door outline that a folded sliver had broken (Kuro's left door).
- `--check` now fails when any vertex moved more than 1 mm; before, that was only printed.

**Tested**
- Kaze RS `build --check`: accepted, identical to v2 (44 parts, 31,472 triangles, vertices 0.000 mm, textures the same).
- Kuro: every check passes. 35 parts, 27,670 triangles, largest file 3.0 MB, open doors and boot lid clip nothing, Meshy identifiers kept, no branding.

**Problems**
- Looks, not checks: wavy lower door edges, bumpers in body colour (Meshy's chrome counts as paint), a see-through hood scoop, small gaps to the ground beside the boot floor.

**Previews:** `Previews/2026-12-20_kuro/`. **Next:** owner's look at the previews, then upload from Maaz's PC.

## 2026-12-19 — Kuro: check sheet corrected by hand (branch `cars`)
**Done** (`Cars/Kuro/car.json` only, still not approved)
- Headlamps: four round ones. Taillamps: three bars per side, the innermost is the reverse light. Left and right are mirrored.
- Boot lid instead of a hatch, hinged at its front edge below the rear window. The rear window's own limits moved with it.
- Both rear pillar badges and the whole tail emblem are painted over, the number plate is blank, the false box on the left taillamp is gone.
- The right door's lower edge is at the same height as the left one.

**Tested**
- Trial cut in a temporary copy: both doors, the boot lid and all lamps come out as separate parts in the right places.

**Problems**
- The full build stops after that, in `doors.py`: Kuro's low roof squeezes the shared interior, so its old door cards are not recognised. Needs a pipeline fix.
- Meshy drew no side or rear seams for the boot lid; they are placed from the reference photos.
- Meshy added a bright blob in each black panel next to the taillamps. They are not on the real car and are left as they are.

**Next:** decide on the blobs, fix the door-card step, approve, build.

## 2026-12-19 — Fused wheels, and the first new car: Kuro proposed (branch `cars`)
**Done**
- New shared step `_Pipeline/wheels.py`: when Meshy fused the wheels to the body, it finds the four tyres, cuts them out with a 2 cm margin
  and closes the arches with a plain black liner. It stops when four clear wheels are not there.
- The seam finder now recognises a coupé with one long door per side. Four-door cars take the same route as before.
- Kuro (Stock, beginner) proposed: `Cars/Kuro/car.json`, not approved, nothing cut into parts yet.

**Tested**
- Kuro: 4 of 4 wheels cut. Two doors found, 90 to 100 % of their upright edges on drawn lines.
- Kaze RS `build --check`: accepted, identical to v2 (44 parts, 31,472 triangles, vertices and textures the same). Its proposal is identical too.

**Problems** (Kuro's `car.json` must be corrected before approval)
- Headlamps and taillamps were not found (grey on grey): they need an outline by hand. The tailgate line hangs on the taillamps, so it is wrong too.
- The round badges on the rear pillars were missed, and the left taillamp is wrongly boxed as lettering.
- The right door's lower edge sits lower than the left one (Meshy drew that line only on the left).

**Next:** correct Kuro's `car.json`, approve, build.

## 2026-12-19 — Reusable pipeline for Meshy cars (branch `cars`)
**Done** (workflow and prompts: `Cars/_Pipeline/README.md`)
- The Kaze RS scripts moved to `Cars/_Pipeline/` and are no longer tied to one car. Everything car-specific is in the car's `car.json`.
- One command: `process_car.py propose <Car>` (unzip, find the lines, check sheet, stop) and `build <Car>` (cut to export, checks, previews).
- New seam finder: proposes doors, tailgate, badges, lettering, lamps, hinges and wing, and draws them on five pictures.
- `library.blend` (our wheels, rims, interior, lamps) is built by a script. New Meshy zips go in `Cars/_Inbox/`.

**Tested**
- Kaze RS rebuilt from `car.json`: 44 parts, 31,472 triangles in the re-imported FBX (v2: the same), same names, hinges within 0.05 mm, all
  vertices and textures identical. `Export/` is untouched.
- Seam finder on the Kaze RS: its door lines lie 2 to 6 mm (average) from the hand-drawn ones. The car built from that proposal, without
  any correction, passes every check.
- A made-up second car (the same body in red, other size, direction and roof height) also goes through both steps and passes.
- The two-door, no-wing route builds and passes too (the same body without rear doors).

**Problems**
- No other real Meshy car has been tried yet, so the first new one may need corrections on the check sheet. Boot lids (saloons) are untested.
- Meshy's wheels must be separate parts, else it stops.
- Lamps in the colour of the paint (taillights on a red car, headlights on a white one) are found less exactly: check their outline.

**Previews:** `Previews/2026-12-19_kaze-rs-meshy-seams/` (check sheet sample)

**Next:** the first new car through `_Inbox/`.

## 2026-12-18 — Meshy Kaze RS v2: doors, tailgate, flaws fixed, exported (branch `cars`)
**Done** (details, hinge table and paint list: `Cars/Kaze_RS_Meshy/NOTES.md`)
- The whole pipeline runs on the laptop. `raw.py` (step 0) is new and all paths are relative now. `CLAUDE.md` has the car-export rule.
- Four doors and the tailgate are separate, each with its own glass, trim, inner panel, overlay texture and hinge origin. The
  body has jambs, B-pillars, a firewall and boot sides, so open doors show no holes.
- Smooth edges around lamps and glass, dark speck gone, lighter headlight housings.
- Exported to `Cars/Kaze_RS_Meshy/Export/`: FBX 2.5 MB + 7 textures, Meshy's AI identifier in each.

**Tested**
- Source matches the notes (225,196 triangles, same ContentID). Rebuild of v1: 30 parts, 29,467 triangles, exactly as noted.
- v2: 44 parts, 31,473 triangles (budget 32,000), body 7.15 × 16.50 studs, wheelbase 10, track 5.8. The FBX re-imports with the
  same parts and size, and the hinge origins are kept.
- Doors at 70° and tailgate at 80° clip nothing. Not tested in Studio.

**Problems**
- While opening, the left rear door grazes the sill by about 5 mm and the tailgate brushes the taillights at about 8°.
- The game dims lamp colours by day (`DAY_DIM`), so the headlights may still look a bit grey there.

**Previews:** `Previews/2026-12-18_kaze-meshy-v2/`

**Next:** upload and integration on the main PC (checklist in the car's notes).

## 2026-12-18 — Car workspace and car exports through git (branch `cars`)
**Done**
- Laptop: `cars` is checked out in its own folder (git worktree) next to the main clone. Blender's temp and render cache
  folders now point to D:.
- `.gitignore`: FBX/GLB files and PNG/JPG textures in `Assets/Cars/*/Export/` are now committed, at most 25 MB per file.
  `.blend` and `Source/` stay ignored. Rule and reason: `PIPELINE.md`, "Where things live".

**Tested:** `git check-ignore` on sample paths gives the expected result for each rule.

**Problems:** none. No exports are committed yet (the earlier ones are only on the main PC).

**Next:** the Meshy car pipeline.

## 2026-12-18 — Laptop set up as a second workstation
**Done** (specs, versions and paths: `WORKSTATION_LAPTOP.md`)
- Repo cloned, push access OK. Blender 5.3.1 and Roblox Studio were already installed.
- Added the BlenderMCP add-on, BlenderGIS 2.2.14 with the three changes from `PIPELINE.md`, Three.js 0.187.0, and the `blender`
  and `Roblox_Studio` MCP servers.
- Branch `cars` is made from this commit, for car work only. Nothing in `src/`, the game place or other branches changed.

**Tested**
- MCP round trips: Blender (cube) and Studio (part in a blank baseplate) both created and deleted.
- glTF and FBX export: a cube re-imports at the right size.
- 21/21 Blender skills listed by a new Claude Code session in the repo.
- Get OSM with certificate checks on: OK on the fourth try (three HTTP 502, server busy).
- Three.js test page renders in headless Edge; 0 vulnerabilities.
- Eevee, 25,000 triangles at 1600 × 900: 33.9 s the first time, 9.4 s the second; 2.8 GB peak RAM.

**Problems**
- **Asset ownership test failed:** Roblox refused the cube upload with HTTP 403 (account side, not the setup). Until that is
  solved, assets can't be uploaded from this laptop's account.
- Integrated GPU only, and C: had 9.8 GB free.
- Small version differences from the main PC: Blender 5.3.1 / 5.3.0, BlenderMCP add-on 2.4 / 2.1, Node 24 / 26.

**Previews:** `Previews/2026-12-18_laptop-setup/` (Get OSM top view, data © OpenStreetMap contributors; Three.js test page;
Eevee test).

**Next:** solve the upload refusal, then repeat the ownership test.

## 2026-12-15 — Meshy test: a Meshy-generated car against the scripted Kaze RS
**Goal:** decide which pipeline to use for future cars. Nothing in the game changed: the Kaze RS, `car-kaze-rs` and main are
untouched. Details, rebuild steps and source report: `Cars/Kaze_RS_Meshy/NOTES.md`.

**Comparison**

| | Meshy version | Current Kaze RS (scripted) |
|---|---|---|
| Looks vs the real car | **Much closer**: right nose, lamps, fastback, rear; surfaces flow like a real car | Recognisable type of car, but boxy; nose and rear look invented |
| Sharpness | Slightly soft: wavy edges at lamps and glass, handles are bumps | Crisp lines, real grille mesh, wipers, fuel cap |
| Triangles | 29,467 (body 20,495) in 30 parts | 25,625 in 51 parts |
| Texture memory | Two 1024 px images, about 2–3 MB (estimate, not measured) | None |
| Draw cost, 20 cars in view | 0.55 ms GPU, 89 draw calls | 0.77 ms GPU, 141 draw calls |
| FPS | No difference found (see below) | Same |
| Paint shop | Works with the game's own `CarLook`, no code change; paint + rims only | Works |
| Doors and tailgate | Not separate yet | Already cut, with hinges |
| Cleanup work | About 20 minutes in one session, testing included; most of it reusable for the next car | Three modelling steps plus fixes, and still less like the real car |
| Licence | Credit line needed in the game (CC BY 4.0) | Ours, no credit |

**Recommendation:** Meshy for the body shape plus our cleanup scripts, wheels and interior. Looks are the biggest gap and
the costs are small.

**Doors estimate:** medium work, roughly as much again as this cleanup. The door lines only exist in the texture, so each
door must be cut along them, get its own window, hinge origin and inner side. Not hard, but it is per car.

**Done**
- Fitted to the chassis (7.15 × 16.50 studs, wheelbase 10, track 5.8), Meshy's wheels swapped for ours, 225,196 → 29,467 triangles.
- Hidden inner walls removed (55 % of the body's faces), badges flattened and repainted, lettering removed.
- Split into Body_Paint, Glass, Trim_Black, Wing, HeadlightL/R, TaillightL/R, ReverseL/R, Light_HousingL/R. See-through smoked
  glass with our interior behind it.
- **Paint:** plain part colour with a transparent overlay for the door lines. The shop already sets that colour, so all 16
  colours are exact with no code change. A greyscale texture was tried and ignores the part colour.
- Credits rule and Meshy metadata rule added to `PIPELINE.md`.
- Studio (edit mode, `ServerStorage.AssetTests` only): added `Kaze_RS_Meshy_Import` and `Kaze_RS_Meshy`. Backup:
  `car-game-backups/2026-12-15_meshy-test_before.rbxm`.

**Tested** (solo playtests; the test car took the Kaze RS's place at runtime only, so the real spawn code ran on it)
- Spawns, hull 7.2 × 3.1 × 16.5, driver in the left seat, drives straight and level, front wheels steer 20°, rims spin.
- Same straight run for both cars: top 75 studs/s, 182 against 181 studs covered.
- Night: head- and taillights glow, beams light the road. Recolour: only Body_Paint and the 4 rims changed.
- **FPS:** Studio's frame rate jumped between about 15 and 60 whatever was on screen (Meshy car driving: 58, 19 and 15; scripted: 33 and
  60; an empty road: 22). So driving FPS can't separate the cars here; the draw cost in the table can.

**Not checked:** drifting, crashes, chases, the shop's screens, phones, and whether Roblox keeps Meshy's metadata after upload.

**Problems:** FBX upload loses texture transparency (uploaded separately); textured lamps don't glow (kept plain).
Small flaws left are listed in the car's NOTES.md.

**Previews:** `Previews/2026-12-15_meshy-vs-scripted/` (front 3/4, rear 3/4, side, front, night front and rear, recoloured,
driving, paint options).

**Next:** the owner compares and picks the pipeline.

## 2026-12-14 — Car 1 → "Kaze RS": model fixes, re-export, re-upload (replaces the Bolt Mini)
**Owner's decision:** the Civic test car goes into the game as the **Kaze RS** (Stock, beginner, $800), replacing
the Bolt Mini. The game-side work (CarModels, CarLook, data remap, tests) is on the game branch `car-kaze-rs`
(see its PROGRESS.md). This entry covers the model side.

**Done**
- **Seams:** continuous thin lines instead of dashed. `detail.py` gets a `dense(P, step=0.01)` resampler; side and
  top seams now default to 7 mm wide, 4 mm proud; hatch seam grids are sampled densely (41/24 points).
- **Glass:** dark smoked grey (`Glass_Tint` (0.035, 0.037, 0.04), alpha 0.72). In Studio: SmoothPlastic (40, 43, 47),
  Transparency 0.25, Reflectance 0.08.
- **Driver seat offset** (−1.32, 0, −1.0): applied in game, not in the mesh. The built car carries a `SeatOffset`
  attribute and VehicleService shifts the SeatWeld when a driver sits.
- Rebuilt in Blender (detail.py → refs.py), then export_prep.py + export.py: **51 parts, 25,625 triangles**
  (Trim_Black 3,839). FBX re-uploaded once: asset **123101102300674** ("KazeRS body v3", moderation approved).

**Tested**
- Renders: the seams read as clean continuous lines, and the glass is grey, not blue.
- In Studio (game branch tests): BODY_PAINT 7.20 × 16.50 studs; drives, gets painted in the shop, and shows on
  displays. In-game screenshots are below.

**Previews**
- `Previews/2026-12-14_kaze-fixes/`: side, front 3/4, rear 3/4, side over the reference.
- `Previews/2026-12-14_kaze-rs/` (in game):
  - beginner pick;
  - in the garage;
  - a remapped old Bolt Mini on a showroom display;
  - after painting in the shop;
  - a stolen Kaze RS being driven.

**Problems:** none on the model side.

**Next:** the owner's playtest of `car-kaze-rs`. Brake/reverse lights and the door-open button come in a separate
step (rules in NOTES.md).

## 2026-12-14 — Car 1 step 4: Civic Type R export + Studio pipeline test
**Done** (owner: step 3 "good enough for now", final polish in Phase 12)
- **Export prep** (`Blender/scripts/export_prep.py` → `Civic_Type_R_export.blend`): 51 parts, one material each,
  23,265 triangles. Doors `Door_FL/FR/RL/RR` (+ `_Glass`, `_Trim` with the handle) cut along the seams with their
  origin on the hinge line; `Tailgate` (+ glass, trim incl. wing, light bar, plate) with its origin on the top edge;
  `Trim_Black`/`Trim_Grille`; `HeadlightL/R`, `Light_DRL`, `Light_Inner`; `TaillightL/R` (brake) and `ReverseL/R`
  (white). Body_Paint + doors + tailgate are the paint parts; one `Rim` per wheel.
- **Export** (`Blender/scripts/export.py`): `Export/Civic_Type_R.fbx` (+ .glb). Settings and findings in `PIPELINE.md`.
- **Studio** (place backed up first: `car-game-backups/2026-12-14_civic-step4_before.rbxm`; only
  `ServerStorage.AssetTests` added): FBX uploaded as a private Model asset, loaded with `GetObjects` into
  `AssetTests.Civic_Type_R_Import`, normalised (ScaleTo 1/0.28, 180° turn), coloured. Test car
  `AssetTests.Civic_Type_R_Test` = PacerHatch copy with hidden boxes, invisible Floor/Shell collision, the Civic
  MeshParts in Body, tyre/rim/disc/caliper in each wheel's Parts, the lamp meshes as HeadlightL/R and TaillightL/R
  (NeonColor + Headlight tag + SpotLight). No src/, CarModels, CarCatalog or CarLook changes.

**Tested** (solo playtest, runtime only)
- Size/orientation: 7.20 × 16.50 studs, front −Z, tyres and rims exactly on the A-Chassis wheels (2.40 Ø).
- Drives, steers, drifts (tyre smoke); rims spin and steer with the wheels; no wheel clipping; lights glow at night
  with working beams; door FL swings 60° about its hinge correctly; recolouring the 6 paint parts and 4 rims changes
  nothing else; driver view correct with a SeatWeld offset (−1.32, 0, −1.0) — the DriveSeat is centred, the
  modelled LHD seat is not.
- FPS: 60 standing, 14 driving — the stock PacerHatch also gives 14 in the same playtest, so not the mesh.
- Screenshots: `Previews/2026-12-14_civic-studio/` (front/rear 3/4, side, driving/drift, night headlights and
  taillights, recolour, door open, driver view).

**Problems**
- The Open Cloud FBX upload ignores the exporter's axis/scale settings (fixed in Studio, recorded in PIPELINE.md).
- FBX colours don't import (set in Studio). glTF not tried in Studio.
- Doors are single surfaces (open inside), no firewall under the dash, calipers spin with the wheels (better welded
  to the hub). Two rollovers came from hitting buildings at speed; a test car has no CarHull (only game-spawned cars
  get one).
- Re-parenting a driven A-Chassis car (to ServerStorage and back) broke its physics: a test-harness mistake, fixed
  with a fresh clone.

**Next**
- Owner review. Integration list (CarCatalog, CarLook, BuildCars, seat offset) and the door / brake / reverse
  light notes for Maaz are in `Cars/Civic_Type_R/NOTES.md`. Owner: save the place (AssetTests is in edit mode).

## 2026-12-14 — Car 1 step 3: Civic Type R fixes + details + wheels + preview materials
**Done** (owner approved the step-2 shape as a base; "reads as a generic sedan, not a Type R")
- Script `Blender/scripts/detail.py` (step-2 shell + everything below); same body objects, names and dimensions.
- **A. Fixes:**
  - Wing: slim swan-necks (about a third of the old thickness) hooking just over the plane, wing top at about the
    roofline; angled end plates.
  - Fenders: wide flares are back. The doors are pulled in to 6.71 studs, and the front and rear fenders flare out to
    the full 7.20 and blend into the body.
  - Front: less bulbous, with flatter corners. Taller, sharper headlights (pointed inner end, tall outer end, wrapping
    round) with a smoked lens, a DRL strip plus a vertical bar, an inner module and a black housing. Wider honeycomb
    band, full-width lower intake and large triangular corner vents.
  - Rear: the corner shading is cleaned up. The crease fades out at nose and tail, the end caps are flat-shaded with
    sharp rims, and the rear flare ends before the bumper. Patches now sit along the surface normal, so the taillights,
    vents and diffuser no longer show ragged or sunken edges.
- **B. Details:** door seams, hatch and hood seams, door handles (body colour on black pockets), fuel cap, shark-fin
  antenna, raised hood scoop with a black forward opening, two front wipers and a rear wiper, blank front and rear
  plates. The honeycomb is real 3D hex cells in a lighter gloss "Grille_Black" slot, so it reads against the satin
  backing.
- **C. Wheels** (per `Assets/Cars/NOTES.md` shop rules), one collection per wheel:
  - Tyre: plain sidewalls.
  - Rim: separate mesh named `Rim`; 5 split Y-spokes, plain hub with 5 lugs, no badge.
  - Brake disc and a plain red caliper.
  - Exact A-Chassis position and size: 2.40 studs Ø, centred at ±0.812 / ±1.4 m.
- **D. Preview materials** (game recolours the paint): white paint with clear coat, satin black trim, dark tinted glass,
  smoked lenses with white DRLs, red tails, chrome exhaust tips, gloss black mirrors, dark grey rims, red calipers.
  Simple interior: two red bucket seats, dashboard, console, steering wheel (left-hand drive), floor, door cards and a
  black headliner. New non-paint objects: Exhaust, Plates, Interior, Interior_Seats (+ wheel parts).
- `.blend`: `Blender/Civic_Type_R_detail.blend` (git-ignored; the step 1 and 2 .blends are kept).

**Tested**
- Body_Paint **7.20 × 16.50 × 5.12 studs**. Tyres 2.40 studs Ø × 1.19 wide at the A-Chassis positions.
- Triangles **21,294** total (under 30,000). Largest object Trim_Black **6,138**, so every object is far under Roblox's
  20,000-triangle MeshPart limit. Per object: see `Civic_Type_R/NOTES.md`.
- No branding modelled anywhere (checklist in NOTES ticked).
- Side overlay at 50 %: still lines up (roof, glass, pillars, arches, wheels, lights, wing).
- Previews in `Assets/Previews/2026-12-14_civic-detail/`: front, side, rear, both three-quarters, top, side overlay,
  wheel close-up. Material renders use Eevee with Blender's bundled studio HDRI; all ≤ 1400 px and < 800 KB.

**Problems / known gaps**
- Preview-only: the windscreen shows a soft reflection of the body near the A-pillar (glass reflection in Eevee),
  and there is slight shadow grain on the ground.
- Rims are simple straight bars (no sculpted spoke sweep); the steering wheel and seats are low-poly boxes.
- Faint faceting remains low on the rear bumper corners.
- Roblox gives one colour/material per MeshPart, so the multi-slot objects (Trim_Black + grille cells; Lights_Front
  lens + DRL + inner) need splitting or simplifying at export. Decide that at the export step.
- The DriveSeat/driver position vs. the modelled seat (left-hand drive at x −0.37 m) needs checking in Studio.

**Next**
- Owner review. Export (FBX) and the Studio import test only after approval.

## 2026-12-14 — Car 1 step 2: Civic Type R shape pass
**Done** (owner approved the step-1 proportions and scale; this pass fixes "reads as a box")
- Body rebuilt as **one smooth shell lofted through 86 cross-sections** (`Blender/scripts/shape.py`): hood, windscreen,
  roof, rear glass and hatch are one fastback flow. Each face is tagged paint / glass / black, the arches are cut,
  then the shell is split into Body_Paint, Glass and Trim_Black. Same objects, names, collections and dimensions.
- Front: nose and hood slope down to the bumper, rounded corners in plan; slim headlights wrapping round the corners
  onto the fenders; black grille strip between them; big lower intake with honeycomb; vertical corner vents; black
  lower lip; splitter now sits under the bumper and never sticks out past it.
- Glasshouse: tumblehome, A-pillars and window surrounds black, thin black B-pillar, belt moulding, black cowl.
- Mirrors: rounded housings on short stalks into the doors at the base of the A-pillars.
- Rear: sloped, rounded tail; taillights wrapping onto the rear quarters (L-shape), joined by the thin light bar; big
  black diffuser with four fins and the triple centre exhaust; vertical corner reflector slots (black + red insert).
- Wing: swan-neck stands from the tailgate, rising behind the trailing edge and hooking over to hold the plane from
  above (as `details_spoiler`); smaller end plates.
- Arches: one cutter per wheel (outer half only, no see-through tunnel), radius 0.38 m → ~5 cm above the tyre;
  black arch liners. Wide flared fenders kept (7.20 studs).
- Sides: shoulder crease from headlight to taillight, scalloped lower doors rising to the rear, black side skirts.
- Black parts (grilles, intake, lip, splitter, diffuser, skirts, pillars, surrounds, cowl, arch liners, underbody) are
  all in Trim_Black; Body_Paint is painted panels only. No materials, rims, interior or export.
- `.blend`: `Blender/Civic_Type_R_shape.blend` (git-ignored; the step-1 blockout .blend is kept).

**Tested**
- Body_Paint **7.20 W × 16.50 L × 5.12 H studs**; wheels unchanged at the A-Chassis positions.
- Triangles (evaluated): **8,266** in total (Body_Paint 3,356, Trim_Black 2,830, Wing 560, Mirrors 416, Glass 312,
  Lights_Rear 168, Lights_Front 128, wheels 124 each), well under 20,000.
- Side overlay at 50 %: roofline, glasshouse, B-pillar, belt, arches, wheels, lights and wing line up with the photo.
- Previews in `Assets/Previews/2026-12-14_civic-shape/` (front, side, rear, both three-quarters, top, side overlay),
  all ≤ 1400 px and < 700 KB.

**Problems / known gaps**
- Some rear-corner shading is slightly wavy where the tail sections tighten; light/diffuser edges are a little ragged
  where they wrap round sharp corners. Fine at this detail level; cleaned up in the detail pass.
- Honeycomb is black on black, so it only shows as faint relief in the grey previews.
- Not modelled yet (not asked): shark-fin antenna, door handles, fuel flap, plates, rims, interior.

**Next**
- Owner review of the shape. Then details/materials/rims/export only once approved.

## 2026-12-14 — Car 1 step 1: Civic Type R (FL5) references + body blockout
**Done**
- `Assets/Cars/Civic_Type_R/` from `_Template`. Owner's photos copied (originals untouched) and renamed:
  front, side, rear, front_three_quarter, top, wheel, interior, details_grille, details_lights, details_spoiler,
  plus `rear_three_quarter` (it's really the same wing close-up as details_spoiler). `stats.jpeg` (another game's
  car-select screen, 2015 model) not copied. Photos are git-ignored.
- `Civic_Type_R/NOTES.md`: reference analysis, signature features, branding-to-remove list, published dimensions,
  scale approach, scene layout.
- **Scale:** wheelbase-locked ×1.024 (real 2.735 m wheelbase = our 10 studs), width widened 6.9 → 7.2 studs to
  cover our 1.2-stud tyres, overhangs −5 % → length 16.5 studs. Height 5.12 studs (true).
- **Blockout** built live in Blender 5.3 through the BlenderMCP add-on (socket 9876; the MCP tools weren't loaded in
  this Claude session, so commands went to the same add-on with a small client, `Blender/scripts/bl.js`). Skills
  followed: vehicle-artist (proportions first, separate systems), blender-modeler (collections, live modifiers,
  cutter collection), reference-image-match (reference planes, overlay compare).
  - Objects: Body_Paint (painted panels only: body, fender flares, roof skin), Glass, Trim_Black (splitter, grilles,
    hood-scoop slot, skirts, diffuser, triple exhaust), Wing, Mirrors, Lights_Front, Lights_Rear, Wheel_FL/FR/RL/RR
    placeholders at the exact A-Chassis positions. Collections named `COL_*`.
  - Reference planes behind the model: REF_Side (scaled so the photo's wheel centres sit on ours), REF_Front, REF_Rear.
  - Plain grey; the only materials are the reference planes' image materials.
- `.blend` saved to `Assets/Cars/Civic_Type_R/Blender/Civic_Type_R_blockout.blend` (git-ignored); the build
  scripts are committed in `Blender/scripts/` so the blockout can be rebuilt without the .blend.

**Tested**
- Body_Paint measures **7.20 W × 16.50 L × 5.12 H studs**; wheels at ±2.9 / ±5 studs, radius 1.2 studs.
- Side overlay with the photo at 50 %: wheels, arches, roofline, beltline, glasshouse and wing line up; the bumpers
  stick out a little past the photo's (deliberate: the photo's perspective shortens the ends, real overhangs used).
- ≈ 3,600 triangles in total (evaluated).
- Previews (all PNG/JPG ≤ 1400 px, < 700 KB) in `Assets/Previews/2026-12-14_civic-blockout/`: front, side, rear,
  front_three_quarter, rear_three_quarter, top, side_reference_overlay.jpg.

**Problems**
- The first fender-flare try made the exact boolean drop the whole body (overlapping solids in one mesh); fixed with
  the boolean's self-intersection option.
- Still blockout-level: body sides are flat (no shoulder line), nose and tail are boxy in front/rear view, wing
  stands are straight (not swan-neck yet), no B-pillar trim, no antenna. Left for the detail step.
- No rear three-quarter photo (the file named so is a close-up).

**Next**
- Owner reviews the blockout and the scale approach. Then (only after approval): shape pass (shoulders, nose, tail),
  details, then separate paint meshes / Rim meshes per the shop rules, materials, export test.

## 2026-12-14 — BlenderGIS Get OSM fixed (User-Agent + Overpass server)
**Done** (owner approval, 2026-12-14)
- `BlenderGIS/core/settings.json`: User-Agent changed from a fake 2016 Firefox string to
  `car-game-map-pipeline/0.1 (BlenderGIS 2.2.14; Blender 5.3)`.
- BlenderGIS preferences: `https://overpass-api.de/api/interpreter` added to the Overpass server list and selected
  (the old default lz4.overpass-api.de doesn't answer). Saved with `save_userpref`; a fresh Blender reads it back.
- Originals of both files kept outside the repo. `Assets/PIPELINE.md` updated (re-apply after any reinstall).

**Tested**
- Get OSM (`importgis.osm_query`) exactly as installed, no test-time overrides: the log shows the new User-Agent
  and server, certificate checks on. Same ~245 m square on the Shibuya crossing, buildings + highways → operator
  FINISHED, 1,398-vertex / 791-face building mesh, 1,181-vertex road ways (same as the earlier test).
  Preview (data © OpenStreetMap contributors): `Assets/Previews/2026-12-14_getosm-fixed/shibuya-crossing-top.png`.

**Problems**
- overpass-api.de was at capacity: the first run and four retries (90 s apart) got HTTP 502; the fifth worked.
  That's the public server's load, not our setup (a bad User-Agent gets 406). Large city pulls should be split into
  small tiles, or use a downloaded extract (.osm.pbf) instead of live queries.

**Next**
- Plan the real Shibuya data pull (tile it, or use an extract), then the first car test.

## 2026-12-14 — Blender skills added (arjun988/blender-skills, MIT)
**Done**
- Cloned https://github.com/arjun988/blender-skills (commit 7b6c2b1, MIT) to a temp folder outside the repo, copied
  21 skills into `.claude/skills/` (vehicle-artist, hard-surface, blender-modeler, environment-artist,
  procedural-modeling, geometry-nodes, archviz, set-dressing, scene-assembly, vegetation-artist, neon-retrofuturism,
  materials, texture-workflow, uv-workflow, realistic-style, asset-optimization, lod-pipeline, collision-proxy,
  export-pipeline, qa-review, meshy-3d) plus the shared `references/` folder, unchanged. Temp clone deleted.
- Not copied: its `.mcp.json`, `CLAUDE.md`, `site/`. Our `roblox-*` skills untouched.
- `Assets/PIPELINE.md`: source, licence, "our NOTES.md rules win", and the MCP setup they use.

**Tested**
- All 22 folders present; Markdown files only (68 .md, nothing executable).
- Every `references/...` link in the copied files resolves.
- MCP check: the skills expect BlenderMCP by ahujasid (`execute_blender_code`, `get_scene_info`, a viewport
  screenshot). Already covered here: the `blender_mcp.py` 2.1 add-on (listening on 127.0.0.1:9876 in the open
  Blender) and the `blender` MCP server in Claude Code's user config (`uvx mcp-for-blender` 2.5.3, safe mode on;
  `claude mcp list` → Connected). That server has `execute_blender_code` and `get_scene_info`; the screenshot is
  `viewport_capture`. Nothing installed.

**Problems**
- Their `.mcp.json` would start a second server (`uvx blender-mcp`, the older package name) on the same port; not
  needed and not copied.
- `meshy-3d` needs a paid Meshy API key; not set up (would go in an environment variable, never the repo).
- Some skills mention related skills we didn't copy (blender-director, lighting, rendering, lookdev, prop-artist,
  unity/unreal-export, ...). Harmless: they're just "see also" names.
- The Blender MCP tools aren't loaded in this Claude session yet (a new session picks them up).

**Next**
- Owner decisions still open: BlenderGIS User-Agent/server fix (see the entry below).
- First car test with vehicle-artist + export-pipeline against `Assets/Cars/NOTES.md`.

## 2026-12-14 — Parts A + B: pipeline set up; HTTPS patch; branch and routine
**Done**
- **Part A (read-only):** inspected the repo, the place and the reference folder for a ~12,000 × 12,000-stud
  Neo-Shibuya map and real-shape, de-badged cars. Findings went into the docs below.
- **Part B (setup):**
  - Blender 5.3.0 is used by full path (not on PATH). glTF 2.0 and FBX exporters are enabled.
  - BlenderGIS 2.2.14 installed from the owner's `BlenderGIS-master.zip` and enabled. GDAL/pyproj not installed.
  - Three.js 0.187.0 via `npm install three` in `Assets/City/Generator/`, plus a tiny local server (127.0.0.1:5173,
    serves only its own folder) and a test page (12,000-stud grid, 40 neon placeholder towers).
  - Docs: `Assets/PIPELINE.md` (tools, paths, scale 1 stud ≈ 0.28 m, export settings to test, the
    "© OpenStreetMap contributors" credit rule), `Assets/Cars/NOTES.md` (A-Chassis body spec),
    `Assets/Cars/_Template/`, `Assets/City/Shibuya/NOTES.md`.
  - Big binaries are git-ignored (.blend, .fbx, .glb, textures, OSM/elevation data, node_modules).
- **This step (owner approval, 2026-12-14):**
  - **BlenderGIS HTTPS patch applied** to the installed add-on: removed the block in `__init__.py` (old lines
    131–134) that turned off certificate checks for all of Blender's Python. No other bypass is left in the add-on
    source (grep for `_create_unverified_context`, `CERT_NONE`, `verify=False`).
  - Branch `asset-pipeline` made from `main` (87c032e). Only `Assets/`, `.gitignore` and `CLAUDE.md` changed;
    `phase9-draft` is untouched (still cfea67b, no Assets files).
  - Routine set up: this log, `Assets/Previews/` (committed via a `.gitignore` exception), and an "Asset pipeline"
    section in `CLAUDE.md`.
  - `Assets/Cars/NOTES.md`: customization shop rules from `CarLook.luau` (separate paint meshes, a `Rim` mesh per
    wheel, the CarLook change needed at integration time; CarLook not changed).
  - `Assets/City/Shibuya/NOTES.md`: dealership plot requirements from `BuildCity`, `BuildDealerships`,
    `DealershipService`, `FloorService`, `ShopService` (110 × 120 plot, up to 4 floors = roof at 61 studs, customs
    shop at x 5..50, z 0..40).

**Tested**
- BlenderGIS: a fresh Blender loads it with no errors (58 operators, 10 UI classes); offline OSM import of a small
  hand-made file → a 45.8 × 45.0 × 30.0 m building, a road and georef keys.
- HTTPS with checks on, from Blender's Python: TLS 1.3 OK to tile.openstreetmap.org, overpass-api.de,
  nominatim.openstreetmap.org, portal.opentopography.org, server.arcgisonline.com, github.com.
- After the patch: `ssl._create_default_https_context` is the verifying default inside Blender with the add-on loaded.
- FreeImage DLL the add-on downloaded on first enable: SHA-256 matches a fresh download over verified HTTPS.
- Three.js test page: index 200, three.module.js 200, dotfile and encoded `..%2F` 403; headless Edge renders
  "three r187 · 1 frames · 482 triangles". Preview: `Assets/Previews/2026-12-14_parts-a-b/threejs-test-page.png`.
- `.gitignore`: preview PNGs are tracked; a .blend inside Previews and PNGs elsewhere in Assets stay ignored.
- **Real download through BlenderGIS with checks on:** the add-on's own "Get OSM" operator (`importgis.osm_query`),
  run in Blender (window mode, scripted), scene georeferenced on the Shibuya crossing (EPSG:3857), query area a
  ~245 m square, buildings + highways. Result: "Overpass query successful", operator FINISHED, 1,398-vertex /
  791-face building mesh (extruded), road ways (1,181 vertices). Top-down preview (data © OpenStreetMap
  contributors): `Assets/Previews/2026-12-14_overpass-test/shibuya-crossing-top.png`. Test only, no data saved.

**Problems**
- **Get OSM does not work out of the box** (not caused by the patch, TLS was fine both times):
  - overpass-api.de answers the add-on's built-in User-Agent (a fake 2016 Firefox string in
    `BlenderGIS/core/settings.json`) with **HTTP 406**. The test sent an honest one
    (`car-game-map-pipeline/0.1 (BlenderGIS 2.2.14; Blender 5.3)`) set at runtime in the test script.
  - The add-on's default server **lz4.overpass-api.de did not answer** (connection timeout); kumi.systems (listed
    mirror) returned an error page instead of data; openstreetmap.fr (listed) is plain http, so not tried. The test used the main
    https://overpass-api.de/api/interpreter, also set at runtime.
  - Fix proposed, waiting for the owner: change the User-Agent in `core/settings.json` and add the main server
    to BlenderGIS's Overpass server list in its preferences.
- overpass-api.de was at capacity (HTTP 502) for the first two retries (60 s apart); fine on the third.
- The FBX/glTF export settings in PIPELINE.md are not tested in Studio yet.

**Next**
- Owner: OpenTopography API key (goes in BlenderGIS preferences only).
- First real data pull for the Shibuya area and a top-down preview; first car test (import scale and wheel
  positions against the A-Chassis spec).
