# M1 test drive: checklist (map v4.1)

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
| 10 | Kurogane Tunnel (mid) | −384, 6, −1179 | 40 clear under the roof; width 64; open trench beside the Marketplace north edge (wall pokes 2–7 above the lot) | |
| 11 | Yotsukado X1 | 238, 19, 3167 | Junction tops flush (no flicker); turning room in every direction | |
| 12 | Marketplace (market_access, west entry) | −580, 39, −880 | Road meets the lot flush; drive to the hall at −277, 40, −871; park on a spot | |

Also check during the drive: the mini map draws the roads, your plot and the lot; Kaiko and Kumo clearance under the decks.

## Teleport to a checkpoint (Studio command bar, Play mode, Server view)

```lua
local CP = { hill_climb = Vector3.new(3757, 466, -3258), K1 = Vector3.new(2652, 560, -3578), K2 = Vector3.new(1267, 526, -4038), K4 = Vector3.new(-1623, 444, -3927), skyline_summit = Vector3.new(2814, 646, -4402), skyline_shrine = Vector3.new(-4037, 253, -4272), kumo = Vector3.new(-934, 436, -3927), kaiko = Vector3.new(4433, 47, 1441), ring_ramp = Vector3.new(3483, 81, -348), kurogane = Vector3.new(-384, 12, -1179), X1 = Vector3.new(238, 25, 3167), marketplace = Vector3.new(-580, 45, -880) }
local name = "K1" -- change to any key above
game.Players:GetPlayers()[1].Character:PivotTo(CFrame.new(CP[name]))
```

If you are seated in a car, the car moves with you. Teleport points are 6 studs above the road.
