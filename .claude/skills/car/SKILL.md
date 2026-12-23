---
name: car
description: Run the Meshy car pipeline. "/car propose <Car>" finds seams and makes the check sheet; "/car build <Car>" approves that sheet, builds, checks, exports, commits and pushes.
argument-hint: propose|build <Car>
disable-model-invocation: true
---

# /car $ARGUMENTS

The first word is the mode, the second the car's name. If either is missing or the mode is something else, ask and stop.
How the pipeline works and how to correct `car.json`: `Assets/Cars/_Pipeline/README.md`. Read it first.

## Always
- Branch `cars` only. Background Blender through `process_car.py` only: no Blender MCP, no Roblox Studio, no upload, no game place.
- Do not touch `src/`, other branches, or another car's files. Do not remodel Meshy's shapes or remove Meshy's AI identifiers.
- `<Car>` is a fictional name. The real car is named only in the notes field of its `car.json`.
- Always pass `--watch` to propose and build (not to a `--check`). Leave the Blender window open for the owner.
- When a script prints `STOP` or a check fails: report the reason and stop. Do not loosen a check or work around it.
- The repo is public: no account names, user IDs or email addresses in any file or commit message.

## propose <Car>
1. `python Assets/Cars/_Pipeline/process_car.py propose <Car> --watch`, plus any switches the owner typed (`--doors 2`, `--tail-colour brown-orange`)
2. Look at the check sheet in `Assets/Previews/<date>_<car>-seams/` yourself.
3. Report every `CHECK` line, what looks wrong (seams, badges, lamps, hinges), and link the sheet.
4. Stop and wait. No approval, no build, no commit. The check sheet is never committed.

When the owner sends corrections, change only `car.json`.

## build <Car>
The owner typing this is the approval of the check sheet. If there is no `car.json`, stop and say to propose first.
1. Never run `--check` on other cars, also not after a change in `_Pipeline/` (owner rule). Only when this car is already finished (in the last commit) and is rebuilt: `process_car.py build <Car> --check` compares it with its saved version.
2. Set `"approved": true` in the car's `car.json`.
3. `python Assets/Cars/_Pipeline/process_car.py build <Car> front_34 rear_34 --watch` (about 2 minutes, so give it a 10 minute timeout).
4. Look at both previews: badges gone, no holes, lamps right, door edges clean, bumpers and trim the right colour. The checks do not see these, so report every flaw.
5. Write the car's `NOTES.md` (like `Assets/Cars/Kuro/NOTES.md`) and a new entry at the top of `Assets/PROGRESS_ASSETS.md`.
6. Stage only this car's `car.json`, `NOTES.md` and `Export/`, its two previews and the progress file. Commit in a separate command (the guard hook requires it), then `git push origin cars`.

Report in 6 lines at most: interior fit, parts and triangles, checks, flaws seen, files and sizes, commit.
