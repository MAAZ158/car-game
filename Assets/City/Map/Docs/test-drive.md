# M1 test drive: checklist (map v4.6)

Drive each checkpoint with an existing car in a Studio Play session in CarGame_MapV2 (place 101347881120570).
Write the result (OK / problem + note) in the last column. Coordinates are road-surface X, Y, Z (north = −Z).

Results below: Claude Code, 17 Dec 2026, on the M1f build (`39fed61`), with an automated drive check (method at the end).
"Tool fix" = fixed in `Tools/BuildRoads.luau`, verified in a playtest rebuild, goes live with the M1g build.
"Data" = needs a roads.json change (list for the map Claude below).

| # | Checkpoint | X, Y, Z | What to judge | Result |
|---|---|---|---|---|
| 1 | Hill climb (hillclimb, mid) | 3757, 460, −3258 | Hairpins: can a car turn without the guard rail; grade up to 12.4%; width 36 is tight but drivable | OK: hairpin radius ≥ 69 (centreline), no rail on the lane, steps ≤ 0.7. Problem at the top: ~40 studs unpaved where it meets skyline_summit (tool fix, shot 01) |
| 2 | K1 hairpin (Skyline/pass) | 2652, 554, −3578 | Hairpin radius; join of skyline_mid and skyline_summit; no terrain on the road | OK: radius 68, no terrain on the road, turns in every direction clean; k1/kagero_pass step 0.9 nearby (minor) |
| 3 | K2 hairpin | 1267, 520, −4038 | Hairpin radius; 10% grade either side | OK: radius 69, no steps |
| 4 | K4 hairpin | −1623, 438, −3927 | Hairpin radius; Kumo Bridge west end meets the road flush | OK: radius 69, bridge end flush |
| 5 | Skyline descent from the summit (skyline_summit, mid) | 2814, 640, −4402 | 9% grade downhill; braking room before K1; rails where the drop is >6 | OK on the road; summit gap as #1 (tool fix). Small terrain patches on the outside of tight bends (outer lane edge, cosmetic) |
| 6 | Skyline descent to Shrine Rd (skyline_shrine, mid) | −4037, 247, −4272 | 9% grade downhill; width 64; end at Shrine Rd | Problem: top end had an unpaved wedge at skyline_w (tool fix, shot 09); bottom junction step 2.79 at Shrine Rd (data, v4.7); step 1.6 at −3407, −3633 |
| 7 | Kumo Bridge (mid) | −934, 430, −3927 | Deck clearance over the lake; 6 piers; walls; both ends flush | OK: 6 piers, walls; east end lane edge step 1.0 (minor) |
| 8 | Kaiko Bridge (mid) | 4433, 41, 1441 | Two towers clear of the lanes; abutments; south end (expected bridge end, brief §8); 4% grade | OK: towers 2 studs outside the deck edges, abutments, no steps |
| 9 | Ring + Minato ramp (minato_link start) | 3483, 75, −348 | Ring deck width 70; ramp down to 4433, 33, −158 at 8.5%; walls; pillar clearance under it | OK: ramp start flush with the ring, walls. 7 ring/ring_cross/spur pillars stood in ground-road lanes elsewhere (tool fix, shot 08) |
| 10 | Kurogane Tunnel (mid) | −368, 17, −1178 | 24 clear under the roof; width 64; covered here (ground ≈ +57), no trench or wall near the Marketplace (lot north edge z −990, ~190 studs south) | OK at mid. Problem at the west portal: tunnel walls stood up through hz_s1 (tool fix, shot 04); hz_s1 runs along the cut edge 10–15 above it with 7–10 headroom (data) |
| 11 | Yotsukado X1 | 238, 19, 3167 | Junction tops flush (no flicker); turning room in every direction | OK: every turn drives clean |
| 12 | Marketplace (market_access, west entry) | −577, 39.5, −871 | Road meets the lot (600×400, centre −277, 39.5, −790) flush; drive to the hall at −277, 40, −790; park on a spot | OK: road meets the lot flush; 24 spots. Not driven to the hall with a real car |
| 13 | Ridge circuit (lowest point) | 198, 337, −3357 | Loop follows the ground (+455 at ridge_link down to +337 here); grade up to 10%; width 48; no terrain on the road, no gaps under it | OK: radius ≥ 152, no terrain, no gaps |
| 14 | HC entry (hill_climb start on Hakuren Rd) | 4053, 198, −2723 | Turn in from Hakuren Rd without hitting a rail or a step; the mouth is open | OK: mouth open, no rail; step 0.7 at the stem (minor) |
| 15 | IC3 foot (minato_link meets east_hwy_n) | 4425, 33, −159 | Drive from the highway up onto the Minato ramp: no lip, no wall across the lane; ramp walls start a few studs up | OK: no lip, no wall across |
| 16 | Ryusei Bridge (shrine_rd_br1, mid) | −4130, 144, −3409 | Arches 16–18 over the river; piers; walls; both ends flush with Shrine Rd | Problem: the river bank rose 4–5 onto the deck's north edge, grass blades through the deck (tool fix, shot 07) |
| 17 | Ginmon Dori (mid) | −942, 19, 1545 | City street: edges have no dents or trenches; junctions flush | OK |
| 18 | U4 (ginmon_ug east portal at the ring frontage road) | 310, 18.7, 1940 | Portal face over the entrance; open cut with retaining walls; the tunnel joins the frontage road flush (no pop-up, no stop) | OK at the portal. Problem: wall stubs 1.8 high on the midtown_n2_br1 bridge end over the cut (tool fix, shot 06) |
| 19 | Pier 2 (pier_2_br1, mid) | 4064, 8, 921 | Flat deck over the water; piers; walls; low kerb at the outer end | OK: kerb at the end, piers |
| 20 | Ryusei Falls (on the Ryusei Bridge, look north) | −4130, 144, −3409 | The falls 180 studs north: water sheets, mist, sound when close; the river runs from the pool under the bridge (deck 16–18 above the water) | OK: sheets, mist emitter, looping sound (heard from 20–300 studs). Sound not listened to |
| 21 | Hanamori grid (hm_1, centre) | 1357, 15, 3576 | Residential grid: crossings flush, edges without trenches, the dealership plot reachable from the street | OK: crossings flush; hm_4 step 1.06 at 3461, 3172 (minor) |

Also check during the drive: the mini map draws the roads, your plot and the lot; Kaiko and Kumo clearance under the decks.

## Tool fixes (BuildRoads, M1g) with screenshots

Before = the M1f build in the place. After = the fixed BuildRoads, rebuilt in a playtest (the saved place is unchanged).
Screenshots: `Assets/Previews/2026-12-17_map-m1-testdrive/`.

| # | Problem | Cause | Fix | Shots |
|---|---|---|---|---|
| 01 | Summit: ~40 studs unpaved between hill_climb and skyline_summit | Where roads END at one node, the yielding road was cut back round the node, but the other road's slab ends square, so a wedge behind it stayed bare. Same at skyline_w/skyline_shrine, hakuren_rd/kagero_pass, east_hwy_s/sakura_coast and both nagamichi corners | `JunctionPad`: a disc of the road's width in its end-slab plane at each such node (10); heights beyond a road end follow its end grade, so the cut road ends flush | 01_summit_gap_before/after |
| 02 | ginmon_back: 75 studs of its south half missing beside midtown_3 | A road running alongside another (< 30°) was cut wherever its centreline was inside the other, though only half of it was covered (also farm_link, alley_k1) | Cut only where the other road covers the whole width | 02_ginmon_back_notch_before/after |
| 03 | fm_1: Ginmon UG cut wall 2.7 high across all lanes | Tunnel retaining walls were built full height everywhere | Walls stop under any other road's slab | 03_fm1_tunnel_walls_before/after |
| 04 | hz_s1: Kurogane walls through the road (2.4–2.7) | Same | Same | 04_hz_s1_walls_through_road_before/after |
| 05 | Sakura Coast: south_tun_a/b walls 4 high on the outer lane | Same | Same | 05_sakura_coast_wall_on_lane_before/after |
| 06 | U4: wall stubs 1.8 high on the midtown_n2_br1 bridge end | Same | Same | 06_u4_bridge_wall_stubs_before/after |
| 07 | Ryusei: bank 4–5 on the deck, grass through it | Bridge decks checked for terrain only on the centreline | Decks also check both edges; grass under decks becomes plain ground | 07_ryusei_bank_on_deck_before/after |
| 08 | 7 pillars standing in ground-road lanes (kirigaoka_gate ×2, central_ave, circuit_rd, th_1, kn_1, bamboo_lane) | Pillars were placed every 150 studs without looking below | A pillar moves up to 4 points along the deck to a spot clear of other roads (none clear → none) | 08_pillar_in_central_ave_before/after |
| 09 | skyline_w/skyline_shrine corner wedge | As 01 | As 01 | 09_skyline_w_corner_gap_before/after |
| — | hz_s1: 10–15 drop into the Kurogane cut with no rail | Ground-road rails gave way to any road within 15 height (meant for junction mouths) | Rails give way only to roads within 6 | not verified (the playtest rebuild runs on already-built terrain, so the drop check differs) |

Verified in the playtest rebuild: full ride check of all 127 roads, the 6 chain nodes driven both ways (no unpaved patch),
pillars in lanes 0, terrain over the Ryusei deck 0, junction-step gate unchanged from M1f (68 pairs > 0.5, 0.04 %, max 2.79).

## Data items for the map Claude (M1g)

1. shrine_rd_2/skyline_shrine step 2.79 at −3616, −3368 (v4.7 should fix it; check after the build).
2. torii_lane meets shrine_rd_2 with a 4.3 step at −2476, 121, −3093.
3. kirigaoka_n meets kagero_pass with a 2.3 step at 2681, 273, −2659.
4. fm_1 crosses Ginmon UG's west approach at grade (−2800, 30, 1940): the ramp is 1–2 below fm_1 to the west and 5–7 below to the east, so there is a lip and a 6-stud drop (and with the rail fix, a rail along fm_1's east edge). Needs a bridge with clearance, or the ramp to start east of fm_1.
5. hz_s1 runs along the north edge of the Kurogane west cut (−1925, −1200), 10–15 above it; the hz_s1 slab overhangs the tunnel lane with 7–10 headroom.
6. farm_lane_s and farm_link overlap for ~150 studs (−2480 … −2335, z 1767–1789); farm_lane_s's north half sticks out unpaved at its end. farm_lane_s should end at farm_link.
7. Known: spur/kagero_pass step 1.9 and terrain 1.4 at 789, 265, −2892; r7_access/market_st cliff above kn_1.
8. Smaller steps (1–2): hz_e2/lake_loop_2 1.7, kita_3 end 1.8, alley_k1 end 1.7, fm_2 end 1.4, hanazono_rd/hz_s1 1.3, hz_w3 end 1.2, hm_4 1.1.
9. Mini map: still 199,775 of 200,000 characters (the pads are in Expressway, so not counted).

## How it was checked

A car footprint (4 wheels, 7 × 12 studs) swept along every road on 3 lanes (centre and ±(width/2 − 8)) every 4 studs, plus
every junction turn (stem → both directions): per wheel a ray down for the road surface and for anything above it (terrain,
walls), a ray up for headroom, and the height change against the road's grade (> 0.5 = step). Extra checks: hairpin radii,
pillars/piers/towers overlapping ground-road slabs, the waterfall parts and sound, kerbs. Not done: driving a real A-Chassis
car through each checkpoint (feel, grip, braking), listening to the sound, and the mini map view.

## New street areas (Street Plan v2, data v4.5): what to look at

- **Hanazono around the lake** (hz_w1–hz_w3, hz_s1, hz_e2, hz_e3): junctions with the lake loop sit flush (hz_e2/lake_loop_2 and hanazono_rd/hz_s1 still have small steps); no terrain on the road along the shore.
- **Kita North** (kita_1–kita_3, kita_r1): grades on the hillside streets; mouths onto market_st open and level.
- **Tunnel Hill** (th_1, th_2): th_2 crosses over the Kurogane tunnel with no dip or hump above the roof, and meets kn_1 and the ring frontage flush.
- **Hanamori grid** (hm_1–hm_5, checkpoint 21): every crossing flush; long straight streets without slab steps.
- **Sakura Forest Drive and Kaiko View Road** (sf_1, sf_2): the junctions with the coast highway (small steps at sakura_coast/sf_1); edges in the forest without dents.
- **Hanamori II** (h2_1, h2_2): steep hillside streets (10%) from Kirigaoka E down to east_hwy_n; rails only where the drop is real.
- **Farmland** (farm_rd, farm_lane_n/s/x, farm_link, farm_ug_appr): long straight lanes; the Ginmon UG approach dropping into the west portal (x ≈ −2850).

## Teleport to a checkpoint (Studio command bar, Play mode, Server view)

```lua
local CP = { hill_climb = Vector3.new(3757, 466, -3258), K1 = Vector3.new(2652, 560, -3578), K2 = Vector3.new(1267, 526, -4038), K4 = Vector3.new(-1623, 444, -3927), skyline_summit = Vector3.new(2814, 646, -4402), skyline_shrine = Vector3.new(-4037, 253, -4272), kumo = Vector3.new(-934, 436, -3927), kaiko = Vector3.new(4433, 47, 1441), ring_ramp = Vector3.new(3483, 81, -348), kurogane = Vector3.new(-368, 23, -1178), X1 = Vector3.new(238, 25, 3167), marketplace = Vector3.new(-577, 45.5, -871), ridge_low = Vector3.new(198, 343, -3357), hc_entry = Vector3.new(4053, 204, -2723), ic3_foot = Vector3.new(4425, 39, -159), ryusei = Vector3.new(-4130, 150, -3409), ginmon_dori = Vector3.new(-942, 25, 1545), U4 = Vector3.new(310, 24.7, 1940), pier_2 = Vector3.new(4064, 14, 921), ryusei_falls = Vector3.new(-4130, 150, -3409), hanamori = Vector3.new(1357, 21, 3576) }
local name = "K1" -- change to any key above
game.Players:GetPlayers()[1].Character:PivotTo(CFrame.new(CP[name]))
```

If you are seated in a car, the car moves with you. Teleport points are 6 studs above the road.

## Teleport with your car (Studio command bar, Play mode, Server view)

Sit in the car first. This keeps the car's heading, loads the area around the destination, holds the car still for 1 s so the ground streams in, then lets go. Same method as the game's flip.

```lua
local CP = { hill_climb = Vector3.new(3757, 466, -3258), K1 = Vector3.new(2652, 560, -3578), K2 = Vector3.new(1267, 526, -4038), K4 = Vector3.new(-1623, 444, -3927), skyline_summit = Vector3.new(2814, 646, -4402), skyline_shrine = Vector3.new(-4037, 253, -4272), kumo = Vector3.new(-934, 436, -3927), kaiko = Vector3.new(4433, 47, 1441), ring_ramp = Vector3.new(3483, 81, -348), kurogane = Vector3.new(-368, 23, -1178), X1 = Vector3.new(238, 25, 3167), marketplace = Vector3.new(-577, 45.5, -871), ridge_low = Vector3.new(198, 343, -3357), hc_entry = Vector3.new(4053, 204, -2723), ic3_foot = Vector3.new(4425, 39, -159), ryusei = Vector3.new(-4130, 150, -3409), ginmon_dori = Vector3.new(-942, 25, 1545), U4 = Vector3.new(310, 24.7, 1940), pier_2 = Vector3.new(4064, 14, 921), ryusei_falls = Vector3.new(-4130, 150, -3409), hanamori = Vector3.new(1357, 21, 3576) }
local name = "K1" -- change to any key above
local plr = game.Players:GetPlayers()[1]
local seat = plr.Character:FindFirstChildOfClass("Humanoid").SeatPart
assert(seat, "sit in a car first")
local car = seat
while car.Parent ~= workspace and not car.Parent:IsA("Folder") do car = car.Parent end
local pos = CP[name] + Vector3.new(0, 2, 0)
pcall(plr.RequestStreamAroundAsync, plr, pos)
seat.Anchored = true
car:PivotTo(CFrame.new(pos) * seat.CFrame.Rotation)
for _, p in car:GetDescendants() do if p:IsA("BasePart") then p.AssemblyLinearVelocity, p.AssemblyAngularVelocity = Vector3.zero, Vector3.zero end end
task.wait(1)
seat.Anchored = false
```
