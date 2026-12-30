Task: driving-2
Branch: driving (exists on origin)
Status: READY

# Rams told apart from swerves, cinematic colours, then the owner drives

Great work on `driving-1`. The ram check is solved on the server (`HitJumpSpan`, top entry of `PROGRESS.md`), so the cars keep their grip and your tuned values. The colours of light, air and picture moved from `LightingService` to each player's screen (`LookController`), with a setting. Both compile, neither has run in Studio.

## Steps
1. Ask whether map work is running or unsaved; wait if so. Pull `driving`, serve it with Rojo (CLAUDE.md, "Rojo"). Your private copy is fine for step 2; steps 3 and 4 need CarGame_MapV2 (place 101347881120570). Never the normal place.
2. **Rams, two players in a chase** (ChaseService's own log counts hits):

| Test | Target |
|---|---|
| 10 rams on a moving car, closing 25 to 60, half of them with about 150 ms lag simulated | At least 9 counted, each once |
| Shiden and Kuro Ryu: 10 hard swerves, 5 side swaps, 5 bursts of Shift taps, passing the chased car closely without touching | 0 counted |

   A target missed: change only `HitJumpSpan` (0.055 to 0.085), at most 2 rounds, then report.
3. **Colours,** solo playtest with `TestSave = true` (local, never committed). Same four spots with the setting on and off, night and day: Shinbaya Scramble, `kita_3` at the arcade, a tunnel, Sakura Coast Highway. At night shadows and haze are teal, lamps and signs still warm, roads as readable as with it off, nothing burned white. SORA > Settings > "Cinematic colours" switches at once. Low effects still turns bloom off, also right after joining. No errors. Tune only the numbers in `LookController`, at most 2 rounds. Pictures in `Assets/Previews/<date>_cinematic-look/`.
4. **City drive,** 5 minutes with the Kaze RS and the Shiden through Shinbaya, Kita and a mountain road: note every place where the car jolts, sticks or slides without reason.
5. Ask your user whether to publish CarGame_MapV2 with the test save on, so the owner can drive online. Only on his yes: check `DataService.TestSave` in a playtest, publish only that place, close its old servers, and say so in the report. `TestSave` off again afterwards.

## Limits
Don't change `Config.Handling`, car stats or the map. Don't merge. Stop after 40 minutes with what you have.

## Report
Both tables with numbers, what you changed, the list from step 4, and whether the place was published.
