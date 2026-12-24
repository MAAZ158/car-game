# Dealership pipeline: steps 4 to 7 without a prompt for each step

Written by the owner's map Claude, 24 Dec 2026. The owner asked for it after the phone test of step 3 ("smooth as butter"). It replaces "one step per run, then stop" in `Assets/City/Map/Docs/NEXT.md`; every other rule and note there, `CLAUDE.md` and `DEALERSHIP_V2_PLAN.md` still hold.

**Start or continue:** "Run DEALERSHIP_PIPELINE.md". Pull, read the table, do the first line that is not `done`, then the next, until a line says STOP.

| # | Work | State |
|---|---|---|
| A | Three small fixes, below | done |
| B | Step 4: cars on the platforms | done |
| C | Step 5: upper floors and escalators | done |
| **STOP 1** | **Phone test by the owner or the friend: own dealership with four floors and 16 cars, neon city** | prepared, waiting for the phone test |
| D | Step 6: reception and staff | open |
| E | Step 7: full test with 30 dealerships, guide texts, patch note | open |
| **STOP 2** | **The owner's big test. Merging into `map-v2` and anything for the normal place only after his yes** | open |

## A: small fixes
1. Lamp colour 160, 84, 50: warm orange, between yellow and red.
2. Garage sign plate dark bronze (45, 38, 32) instead of yellow, letters soft warm cream, no glow.
3. Plot D19 is never given to a player, with old or new dealerships: a short list of blocked plots in `Config`. It stays dark and closed.

## For every line
1. **Start:** pull, right place (`PlaceId` 101347881120570, STOP at 118121598057756), Rojo with `servePlaceIds`, backup.
2. **Build** only what the plan lists for this step.
3. **Gate:** all tests of the step from the plan, plus: start without new errors, join, car out and stored, switch to old and back, nothing lost. **All green, or it isn't done.** Test with real measurements, not by reading the code.
4. **A test fails:** find the cause, fix, test again. Twice at most, then set the line to `blocked: <one sentence>`, push what works, stop and report. Never weaken or skip a test, never go on over a red one.
5. **End:** entry in `PROGRESS.md`, pictures, state in the table, commit, push. `Config.Dealership.New` stays `false` in what is pushed. One short message to the friend (what is new, what to look at), **then go straight on, don't wait for an answer.**

## Always stop and ask
- before publishing (never do it yourself), before deleting anything you did not make, before anything in live data or a change of the save format, and for a design question the plan doesn't answer
- when usage runs low: finish or roll back the current line, push, write the state into the table. "Run DEALERSHIP_PIPELINE.md" continues there later.

## At STOP 1 and STOP 2
Prepare the test: switch on in the open place only, Rojo stopped, nothing left from tests, a way for the tester to get four floors and 16 cars (Studio dev panel or test save, not in the published game's data). Tell him what to click: File → Save, File → Publish to Roblox, check the name CarGame_MapV2. Give him five simple things to look at. After his "good", set the line to done and go on. If it is slow, use the order in note 1 of `NEXT.md`.
