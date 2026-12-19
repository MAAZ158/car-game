# NEXT: Map M2b2, smooth road surfaces, guard rails on all roads, longer underpasses (no data change)

Written by the owner's map Claude, 19 Dec 2026, after the owner's hand drive of M2b (`a36895d`). Data stays **v4.12**; **no terrain import**.

## The owner's findings
1. **The big one: on every slope, the road surface is stepped.** Wherever the height changes (seen at RB4/D2, RB5/I3, HC/J3, RB1/A5, near J1/B4, and everywhere else on hills), the slabs show as overlapping shingles with a lip at every joint, and **the car's tyres catch on them**. The grades themselves feel fine; only the joints are wrong. Cause in `BuildRoads.luau`: every slab is `OVERLAP` (4) longer than its step, so on a grade change each slab's end (and its square-cut end face) sticks up above the next slab's top. The M1 junction-step gate missed it because it sampled every 2 studs on the centreline only.
2. **Guard rails on every road, not just one.** Rails along both edges of all *roads*: classes highway, arterial, connector, circuit, pass, Skyline, K-exits and hill climb (and elevated/bridge decks keep their walls). **Not on streets:** class `local`, alleys, and anything in a town street grid.
3. **U1 and U6 feel really small.** Make each a proper underpass: longer.

## Rules
Place 101347881120570 only (STOP if PlaceId == 118121598057756). `src/` untouched. Branch `map-v2`. Backup `G:\roblox games\car-game-backups\2026-12-19_M2b2_before.rbxm` before the batch. You may edit `BuildRoads.luau` and `BuildJunctions.luau` for exactly the three items below; nothing else in them changes. Because terrain is not re-imported, BuildRoads' conform/carve passes must not run again (its header: re-running on built terrain erodes tunnel cover). **Add a flag `SURFACE_ONLY = true`** that rebuilds road parts, joints and rails but skips every terrain write; use it for this run and report that the terrain was not touched (compare 5 raycast heights before/after: RB3, RB5, K1, SUMMIT, X1 must match to 0.01).

## Steps
0. `git pull`; `MAP_BRIEF.md` line 1 must contain "(v4.12, 19 Dec 2026)".
1. **Smooth joints (BuildRoads).**
   a. Merging: a run may only continue while the heading stays within 1° **and the grade stays within 0.25%** of the run's first step (today it's heading only, plus MAX_UP 0.05).
   b. Overlap: keep `OVERLAP` on a joint only where the two slabs have the same grade (|Δgrade| < 0.1%). Where the grade changes, each slab ends **exactly** at the shared joint point (no overrun), and the joint is closed by a **hinge filler**: one WedgePart per joint, the full road width, sitting under the two slab ends, its top face matching the two slab tops so nothing sticks up (in a sag the wedge fills the V from below; at a crest the two square ends are covered by a 0.5-thick bent "cap": two thin slabs each 2 long meeting at the joint at the two grades). Horizontal bends keep the existing CurveJoint wedges; where a joint is both a bend and a grade change, both apply.
   c. Same rule for decks, ramps and tunnel floors.
   d. If you find a cleaner way that gives a continuous top surface (for example one MeshPart/EditableMesh strip per run), you may use it instead, as long as the mini map still reads the parts (Names and `RoadId` unchanged, direct children of the same folders) and the gate below passes. Say which you used.
2. **Guard rails on all roads (BuildRoads).** Replace today's rule ("Touge, where the road sits > 6 above the terrain"):
   - Every road whose class is **highway, arterial, connector, circuit, pass, skyline, exit or hillclimb**, in ground or tunnel-open-cut mode, gets a `GuardRail` (0.8 × 3, Metal, colour as today) on **both** edges, 1 stud outside the road edge, following the road's slabs (same joints rule: no gaps, no spikes).
   - **Gaps:** at every junction mouth (where another road or a junction ring/box meets the edge, opening = the other road's width + 12 each side), dealership plots and their driveways, the Marketplace access, car spawn points on the verge, turnaround pads, and OSM barriers. Rails stop 2 studs short of a tunnel portal or bridge abutment and of any wall.
   - **No rails** on class `local`, alleys, parking lots, or inside towns' street grids.
   - Rails are in the road's own folder as today (`Touge` for touge roads, otherwise `Expressway`, so the mini map ignores them). Merge straight runs (≤ 60 studs per part) to keep the count down. Report the rail part count and total length.
   - BuildJunctions' junction rails (RB5 etc.) stay, joined to the road rails without overlapping.
3. **Longer underpasses U1 and U6 (BuildJunctions).** Turn each into a covered underpass **200 studs long**, centred on the deck crossing, along the ground road: Concrete walls on both sides (2 thick, set back road width/2 + 3, height up to the deck's underside), a 2-thick Concrete roof at the deck's underside for the full 200 (joined to the deck), and a portal face at each end (concrete band 6 high above the opening, with the "16 studs" board and the underpass name: "Kirigaoka Gate" / "Dockside"). Inside: a PointLight (Brightness 1, Range 40, warm white) under the roof every 40 studs. The ground road's rails stop 2 short of the portals. Don't put terrain inside.
4. **Build:** BuildRoads (`SURFACE_ONLY = true`), then BuildJunctions. Do not rerun the other four tools unless BuildRoads removed something of theirs (report if so).
5. **Gates** (one line each, numbers):
   - **Surface lips (new, the important one):** on every road and deck, sample **every 1 stud** along the road at 3 lateral offsets (centreline and ±(width/2 − 4)); raycast down, keep only hits on road parts. **Max upward step between samples ≤ 0.10, max downward ≤ 0.10.** Report worst 5 with road id and position. This must PASS.
   - Junction step ≤ 1.2 (as before); open ends; curve joints (widest gap, terrain on wedges); mini map draws every road (JSON size, chunks).
   - Rails: none inside any road's or junction's drive corridor; every listed gap open (≥ 1 car width + 12); count/length.
   - Underpasses: headroom inside ≥ 16 the whole 200; no terrain inside.
   - Terrain untouched (5 raycasts equal to 0.01).
6. **Playtest by script AND note anything a hand drive would feel:** drive the slopes the owner flagged: Kagero Pass through RB4 and RB5, Hakuren Rd through HC and up the first 400 of the hill climb, Nagamichi through RB1, and the road at J1. Report max vertical jolt (car's vertical speed change between frames) before vs after if you can measure it.
7. **Screenshots** → `Assets/Previews/2026-12-19_map-m2b2/`: close low shots of the same kind of slope joints the owner sent (one each at D2, I3, J3, A5) after the fix; a stretch of Kagero Pass with rails; a city arterial with rails and a junction gap; U1 and U6 from the approach and from inside.
8. Tell the owner to save (File → Save). PROGRESS_ASSETS.md entry; "### M2b2 gate results" in MAP_WORKFLOW.md. Commit "Map M2b2: smooth slab joints, rails on all roads, covered underpasses U1/U6" and push to `map-v2`.

DO NOT: re-import or edit terrain; change roads.json/markers.json; touch U3, U7, IC1–IC3; edit `src/`; run `tools/BuildCity.luau`; publish; edit this file.

## REPLY FORMAT (nothing else)
## Joints: method used, parts before/after
## Rails: classes covered, count, length, gaps
## Underpasses: U1 / U6 length, headroom, lights
## Gates: one line each (surface lips first)
## Playtest: one line each
## Screenshots: paths
## Commit: hash
