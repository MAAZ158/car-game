Task: driving-25
Branch: rain (exists on origin)
Status: OWNER (on the owner's laptop)

# Reflections that look like reflections

Owner on driving-24: "Reflection look weird." Read `Assets/Look/VFX_STANDARD.md`. Targets: `Rain/Target_Shine.jpg` (drawn with the same maths as the code) and `Rain/Target_Rain.jpg`. Clear skies, black paint and driving are final.

## Ids (owner's account, uploaded 2 Jan with his yes: local only, never commit)
New line in the local `LookAssets.luau` (the other rain ids from driving-24 stay):

```lua
	RainShine = "rbxassetid://120179810213485",
```

Edit mode, wet materials (Normal is the one from driving-24):

```lua
return require(game.ServerStorage.Tools.MakeWetRoads:Clone())({
	Road = "rbxassetid://78506890924409", Pave = "rbxassetid://74340074936090",
	Normal = "rbxassetid://79018761904450", Gloss = "rbxassetid://131483380534248" })
```

A picture that stays blank may still be in Roblox's check: wait a few minutes, restart Play (or Studio for the materials), then report which one. Never replace it by a plain shape.

## Do
1. `game file.rbxl`, backup, Rojo for the local file only, merge `origin/rain`. Keep local ids, TestSave, DataService. Never publish, upload nothing. Your streak code from driving-24 is replaced on purpose; your other fixes are kept.
2. Edit mode: run the new `tools/MakeWetRoads.luau` (it removes the old six materials). Set the override by hand at night: the road must be **dark grey and readable, not black**. Compare with dry asphalt: a little darker, glossier. Too dark or too light: report by how much, and try `EnvironmentSpecularScale` only if needed.
3. Play, night, dev panel Rain, after 40 s: street with lamps, street with neon signs. Look from the car, on foot, from above, from the side and while driving at 60 and 200.

| Check | Target |
|---|---|
| One reflection | Soft sides, ripples in it, same width for the eye from near to far, under its lamp, pointing at you |
| Colour | Warm under lamps, cyan, pink, violet under signs; never a white bar |
| Picture direction | `Rain_Shine` is soft across and broken up **along** the streak. If it is the other way round, the whole picture lies on its side: say so, don't replace it by a plain beam |
| Moving | Glides with you, no jumping, no popping in; none through cars or walls |
| Puddles | Visible, different sizes, no repeat |
| Spawn circle | Thin line on the ground, no band |
| Wet switch | ms of the longest frame, first and second time. Above 200 ms: move it into the seconds of thickest haze |
| fps | Dry against rain, three times alternating, at the same spot. Then switch off one thing at a time (wet material, look, particles, reflections, rays) and write down what each costs. Target: at most 10 % |
| Not checked in driving-24 | Tunnel, garage, bridge; spray while driving; setting "Rain" off and on; Low effects; night to day during a shower; `RainSkyUp` loads now? |

4. Tune the numbers at the top of `WeatherController` until your picture stands next to the target without looking like another game. Write down the weakest point and fix it before you show anything. At most 90 minutes.

## Show the owner
Night street with lamps, neon street, behind the driving car, day: each next to the target.

## Report
Checklist yes or no, changed numbers, costs in fps, pictures in `Assets/Previews/<date>_rain2/`. `PROGRESS.md`, commit with `[task driving-25]`, push `rain`. Ids stay out of git.
