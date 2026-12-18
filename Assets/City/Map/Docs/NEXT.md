# NEXT: Map M1j (data v4.11: Ryusei Falls rebuilt from the owner's reference photo)

Written by the owner's map Claude, 18 Dec 2026. M1i (`8f21723`) is reviewed. The owner saw the falls in game and said they look weird (a short flat sheet on a low wall, the stream like a straight blue strip). The owner wants the final falls to follow this photo: `Assets/Previews/2026-12-18_owner-testdrive/04_falls_reference.jpg`. Open it before you start.

## What the photo shows (the target)
- A tall, narrow fall of two ribbons, side by side, dropping from a notch high in a sheer grey rock wall at the back of a valley. The water arcs out slightly at the lip and turns white as it falls.
- A billowing mist cloud at the base, drifting to one side.
- A short, very white cascade over a rocky step, then a wide, calm, clear turquoise lake with rocks on the shore and in the shallows.
- Steep green valley sides framing it; the valley opens towards the viewer.

## Data v4.11 (the terrain is now shaped for this)
- A cirque (horseshoe of rock) cut into a mountain shoulder, open to the south. Its back wall rises to +350, with a notch at +338 where the spring stream arrives.
- The fall drops 179 studs from the notch onto a two-step rocky cascade (+159, then +152) into a lake (+145, about 220 × 127 studs). The lake drains south under the Ryusei Bridge, which is the main viewpoint, like the photo's camera.
- `markers.json` → `waterfall`: `top`, `bottom`, `width` (26), `lake` (center, size), `cascade` (3 points: step 1, step 2, lake edge), `cliff_top`, `spring`, `stream`.
- A render of the new terrain: `Assets/Previews/2026-12-18_owner-testdrive/05_falls_terrain_v4.11.jpg`. Roads are unchanged: 124 pieces, 24 dead ends; 25 plots, 48 car spawns, 35 spawns.

## Steps
Place 101347881120570 only (STOP if PlaceId == 118121598057756). src/ untouched. Branch map-v2. Backup `.rbxm` before the batch.

0. SYNC. `git pull`. MAP_BRIEF.md first line must end "(v4.11, 18 Dec 2026)" (else STOP). Replace ServerStorage.MapV2Data. Overwrite the PNG backups.
1. TERRAIN. `workspace.Terrain:Clear()`. Tell me the import steps (Position 0,460,0 | Size 9500,1000,9500 | heightmap_16bit.png + colormap.png | Import). WAIT for "terrain done". Check RB3 20.1, RB5 261.4, K1 556.8, SUMMIT 720.3, X1 19.3 (|Δ| ≤ 3, else STOP). Falls check: the raycast surface at `top` within 4 of 338, at `cascade[1]` within 4 of 159, lake center Water within 4 of 145. Report.
2. **Rewrite BuildWaterfall** for the photo (all in `City.Markers.Waterfall`, tag `MapV2Water`; it clears its own old parts first; don't touch the terrain). Greybox parts and effects only; the final art is a Blender set piece in M5.
   a. **Falls, two ribbons:** two falling sheets side by side, widths about 10 and 7 with a 4-stud gap, from `top` to `bottom`. Each is 3 stacked segments that lean slightly forward at the lip and hang straight below (the water arcs out). Bright white-blue, mostly opaque (Transparency 0.1–0.2), with a fast downward-scrolling streak texture that gets whiter lower down. Behind them, one faint wider veil (Transparency 0.75).
   b. **Mist:** a big billowing cloud at the base (large soft white particles, size 20–45, slow, lifetime 4–6 s, fading out, drifting east like the photo), plus light spray at the lip.
   c. **Cascade:** two short, wide (30–40) pure-white foaming sheets over the steps: `cascade[0]`→`cascade[1]` and `cascade[1]`→`cascade[2]`. Foam particles along each step edge.
   d. **Lake:** turquoise and clear. Don't change the global terrain water. Use a thin see-through turquoise tint (about RGB 40, 170, 160; Transparency about 0.7; CanCollide false) laid just over the lake surface, approximating the `lake` ellipse with a few flat parts, plus a lighter green-turquoise band near the shore for shallow water.
   e. **Rocks:** 15–20 grey rocks (Material Rock, rounded and irregular, sizes 6–24) around the shore, a few in the shallows, and a cluster at the falls base and on the cascade steps. Anchored; CanCollide true on the shore ones.
   f. **Sound:** the falls sound louder at the base (RollOffMaxDistance about 500), plus the existing spring sound.
   g. **Stream:** keep the spring effects. Rebuild the stream cascades and flow strips on the new bed (it now ends at the notch); make them narrower and less regular, so they don't read as one straight strip.
3. BUILD once, in order: BuildRoads, BuildMarkers, BuildDealerships, BuildMarketplace, BuildWaterfall (terrain was re-imported, so the roads must be re-conformed).
4. GATES (as M1i), one line each. Plus: Ryusei Bridge deck clear of the new terrain (0 samples of terrain above the deck); no rock or falls part within 10 studs of a road.
5. Screenshots (≤ 1600 px, < 1 MB) → Assets/Previews/2026-12-18_map-m1j/: **falls_reference_view** (from the south shore or the Ryusei Bridge, low, looking north, framed like the photo: falls centred, lake in front), falls_base_close, cascade, lake_shore_rocks, aerial (whole cirque and stream from above).
6. Tell me to save the place (File > Save). PROGRESS_ASSETS.md entry at the top. Update MAP_WORKFLOW.md. Commit "Map M1j: data v4.11, Ryusei Falls after the owner's reference". Push.

DO NOT: run tools/BuildCity.luau; edit src/; delete ServerStorage.OldMap; publish; edit this file; change Terrain.WaterColor or any global Lighting.

## REPLY FORMAT (nothing else)
## Terrain — Δ table | falls check
## BuildWaterfall — what it builds (part and emitter counts per item a–g)
## Gates — one line each
## Screenshots — paths
## Commit — hash
