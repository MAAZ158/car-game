---
name: prop
description: Run the prop factory. "/prop plan <Prop>" turns the reference images into prop.json + a first build and a check sheet; "/prop build <Prop>" approves it, applies the owner's corrections, builds, checks, exports, commits and pushes.
argument-hint: plan|build <Prop> [corrections]
disable-model-invocation: true
---

# /prop $ARGUMENTS

The first word is the mode, the second the prop's name (PascalCase with `_`, e.g. `Streetlight_Single`). Anything after it is the owner's
corrections. If the mode or name is missing, ask and stop. How the factory works, `prop.json` and the checks: `Assets/Props/_Pipeline/README.md`. Read it first.

## Always
- Branch `props` only. Blender only through `process_prop.py` (background, plus `--watch` for the owner's window). No Blender MCP, no Roblox Studio, no upload.
- Do not touch `src/`, `Assets/Cars/`, other branches, or another prop's files.
- The model is `Assets/Props/<Prop>/build.py`, one bpy script that builds every part from nothing. Use the shared helpers in `_Pipeline/lib.py`; add a helper there only when two props need it.
- Pick the matching skill instead of guessing technique: `hard-surface` (street furniture, signs, barriers), `procedural-modeling` / `geometry-nodes` (repeats, buildings),
  `vegetation-artist` (trees, bushes, flowers: card foliage), `materials` / `texture-workflow` (textures), `collision-proxy` (colliders). Our README wins over them.
- When a script prints `STOP` or a check fails: report the reason and stop. Never loosen a check or work around it.
- The repo is public: no account names, user IDs or email addresses anywhere. No brand names or logos on any prop.
- One deliverable per run, about 10 minutes. Quiet output: summaries, never pasted logs. At most the 2 preview images; no extra renders.

## plan <Prop>
1. `python Assets/Props/_Pipeline/process_prop.py intake <Prop>`: moves `_Inbox/<Prop>/` into `<Prop>/References/` (images resized ≤ 1600 px) and copies `brief.txt`.
2. Look at every reference and the brief. Write `prop.json` (schema in the README; `"approved": false`) and the first `build.py`.
3. `python Assets/Props/_Pipeline/process_prop.py build <Prop> --draft --watch`: builds, runs the checks, writes the check sheet (no export).
4. Report: size, parts, triangles, every `CHECK` line, and an honest list of where it differs from the references. Link the sheet. Stop and wait. No commit.

## build <Prop> [corrections]
The owner typing this approves the plan. If there is no `prop.json`, stop and say to plan first.
1. Apply every correction in the message to `prop.json` / `build.py` in one go (no separate test run before the build).
2. Set `"approved": true`, then `python Assets/Props/_Pipeline/process_prop.py build <Prop> --watch` (10 min timeout).
3. Look at both previews against the references and report every visible flaw (the checks do not see looks).
4. Write `<Prop>/NOTES.md` (what it is, parts, triangles, studio setup), add the row to `Assets/Props/CATALOG.md` and an entry at the top of `Assets/PROGRESS_ASSETS.md`.
5. Stage only this prop's folder (minus ignored files), its previews, `CATALOG.md` and the progress file. Commit in a separate command, then `git push origin props`.

Report in 6 lines at most: size (studs), parts and triangles, checks, flaws seen, files and sizes, commit.
