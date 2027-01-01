Task: driving-24
Branch: rain (exists on origin; = driving-hold + this)
Status: OWNER (on the owner's laptop)

# Rain and wet roads

Read `Assets/Look/KEYWORDS_RAIN.md` first. Compiled, never run. Clear skies, black paint, steering, drift and braking are final: only how it looks **while it rains** may be tuned.

## Ids (owner's account, uploaded 1 Jan with his yes: local only, never commit)
Into the local `LookAssets.luau`, over the same keys:

```lua
	RainDrop = "rbxassetid://110543676785053",
	RainGroup = "rbxassetid://82118554779670",
	RainSplash = "rbxassetid://132790130234246",
	RainRing = "rbxassetid://111778278004697",
	RainSkySide = "rbxassetid://90962598349110",
	RainSkyUp = "rbxassetid://136893428241728",
```

For `tools/MakeWetRoads.luau`. The image id of Wet_Stone wasn't listed yet, only its decal (138479063774255); read it in edit mode first:

```lua
local stone = game:GetService("InsertService"):LoadAsset(138479063774255):FindFirstChildWhichIsA("Decal", true).Texture
stone = "rbxassetid://" .. stone:match("%d+$")
return require(game.ServerStorage.Tools.MakeWetRoads:Clone())({
	Asphalt = "rbxassetid://115920020354173", Stone = stone, Normal = "rbxassetid://79018761904450",
	Rough1 = "rbxassetid://136947082692751", Rough2 = "rbxassetid://107445436677048", Rough3 = "rbxassetid://101845156133210" })
```

(Roblox shows Rough3 as "##########": its filter. Checked by eye, it is the one with the big puddles.) A picture that stays blank may still be in Roblox's check: wait a few minutes, start Play again, then report which one.

## Do
1. `game file.rbxl`, backup, Rojo for the local file only, merge `origin/rain`. Keep local ids, TestSave, DataService. Never publish, upload nothing.
2. Edit mode: run `tools/MakeWetRoads.luau` with the six ids. Look at a road with the override set by hand on `Wet3Asphalt`: size of the puddles, no visible repeat, dark but not black, not plastic; white lines still readable. Compare the colour of `Wet1Asphalt` with Roblox's dry asphalt: the change must not jump (then adjust the variant's look through `StudsPerTile` or report it).
3. Sound: find a calm steady rain loop in the Creator Store made by **Roblox itself** (free to use), check that it loops, put the id into `RainSound`.
4. Play; dev panel (F4), row "Rain": Rain, Dry, As planned. Check day and night:

| Check | Target |
|---|---|
| Start | Haze closes, sky is grey behind it, then rain, road wet after about 30 s. The change of the sky picture can't be seen |
| Rain | Fine streaks in three depths, slightly slanting, never like white sticks; lit up at lamps and headlights |
| Standing, at 60 and at 240 km/h | The rain doesn't stay behind or end at an edge |
| Tunnel, garage, dealership, under a bridge | Dry inside, rain visible outside, sound dull |
| Road at night | Streaks under the street lamps, towards you, not through cars or walls, no flicker; headlights and brake lights shine on it |
| `SetBaseMaterialOverride` in Play | Works on the client, no long stall (MicroProfiler: ms of the frame) |
| Splashes, ripples, spray, mist | Believable, not too much; spray only behind moving cars |
| End | Rain thins out, sky clears, road dries in about 75 s |
| Setting "Rain" off and on, Low effects, Classic colours, joining in the middle of a shower | Right each time |
| Shower while day turns to night and back | No flash, sun and stars hidden until it ends |
| Driving | Same 0-100, braking and drift in rain and dry |
| fps | Dry against rain at the busiest spot, day and night, levels 21 and 3. Target: at most 10 % less. Too slow: fewest losses first `FAR_RATE`, `SPLASHES`, `MIST_RATE` |

5. Put six pictures from Play next to `Target_Rain.jpg` and tune the numbers at the top of `WeatherController` and `rainLook` in `LookController` yourself, at most 90 minutes.

## Show the owner
Night street with lamps, behind a driving car, standing car, tunnel mouth, day, and the moment after the rain. Ask: amount of rain? shine of the road? too dark by day?

## Report
Keyword rows yes or no, changed numbers, fps, pictures in `Assets/Previews/<date>_rain/`. `PROGRESS.md`, commit with `[task driving-24]`, push `rain`. Ids stay out of git.
