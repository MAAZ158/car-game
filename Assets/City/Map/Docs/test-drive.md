# M1 test drive: checklist (map v4.6)

Drive each checkpoint with an existing car in a Studio Play session in CarGame_MapV2 (place 101347881120570).
Write the result (OK / problem + note) in the last column. Coordinates are road-surface X, Y, Z (north = −Z).

| # | Checkpoint | X, Y, Z | What to judge | Result |
|---|---|---|---|---|
| 1 | Hill climb (hillclimb, mid) | 3757, 460, −3258 | Hairpins: can a car turn without the guard rail; grade up to 12.4%; width 36 is tight but drivable | |
| 2 | K1 hairpin (Skyline/pass) | 2652, 554, −3578 | Hairpin radius; join of skyline_mid and skyline_summit; no terrain on the road | |
| 3 | K2 hairpin | 1267, 520, −4038 | Hairpin radius; 10% grade either side | |
| 4 | K4 hairpin | −1623, 438, −3927 | Hairpin radius; Kumo Bridge west end meets the road flush | |
| 5 | Skyline descent from the summit (skyline_summit, mid) | 2814, 640, −4402 | 9% grade downhill; braking room before K1; rails where the drop is >6 | |
| 6 | Skyline descent to Shrine Rd (skyline_shrine, mid) | −4037, 247, −4272 | 9% grade downhill; width 64; end at Shrine Rd | |
| 7 | Kumo Bridge (mid) | −934, 430, −3927 | Deck clearance over the lake; 6 piers; walls; both ends flush | |
| 8 | Kaiko Bridge (mid) | 4433, 41, 1441 | Two towers clear of the lanes; abutments; south end (expected bridge end, brief §8); 4% grade | |
| 9 | Ring + Minato ramp (minato_link start) | 3483, 75, −348 | Ring deck width 70; ramp down to 4433, 33, −158 at 8.5%; walls; pillar clearance under it | |
| 10 | Kurogane Tunnel (mid) | −368, 17, −1178 | 24 clear under the roof; width 64; covered here (ground ≈ +57), no trench or wall near the Marketplace (lot north edge z −990, ~190 studs south) | |
| 11 | Yotsukado X1 | 238, 19, 3167 | Junction tops flush (no flicker); turning room in every direction | |
| 12 | Marketplace (market_access, west entry) | −577, 39.5, −871 | Road meets the lot (600×400, centre −277, 39.5, −790) flush; drive to the hall at −277, 40, −790; park on a spot | |
| 13 | Ridge circuit (lowest point) | 198, 337, −3357 | Loop follows the ground (+455 at ridge_link down to +337 here); grade up to 10%; width 48; no terrain on the road, no gaps under it | |
| 14 | HC entry (hill_climb start on Hakuren Rd) | 4053, 198, −2723 | Turn in from Hakuren Rd without hitting a rail or a step; the mouth is open | |
| 15 | IC3 foot (minato_link meets east_hwy_n) | 4425, 33, −159 | Drive from the highway up onto the Minato ramp: no lip, no wall across the lane; ramp walls start a few studs up | |
| 16 | Ryusei Bridge (shrine_rd_br1, mid) | −4130, 144, −3409 | Arches 16–18 over the river; piers; walls; both ends flush with Shrine Rd | |
| 17 | Ginmon Dori (mid) | −942, 19, 1545 | City street: edges have no dents or trenches; junctions flush | |
| 18 | U4 (ginmon_ug east portal at the ring frontage road) | 310, 18.7, 1940 | Portal face over the entrance; open cut with retaining walls; the tunnel joins the frontage road flush (no pop-up, no stop) | |
| 19 | Pier 2 (pier_2_br1, mid) | 4064, 8, 921 | Flat deck over the water; piers; walls; low kerb at the outer end | |
| 20 | Ryusei Falls (on the Ryusei Bridge, look north) | −4130, 144, −3409 | The falls 180 studs north: water sheets, mist, sound when close; the river runs from the pool under the bridge (deck 16–18 above the water) | |
| 21 | Hanamori grid (hm_1, centre) | 1357, 15, 3576 | Residential grid: crossings flush, edges without trenches, the dealership plot reachable from the street | |

Also check during the drive: the mini map draws the roads, your plot and the lot; Kaiko and Kumo clearance under the decks.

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
