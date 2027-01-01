Task: driving-21
Branch: night-sky (exists on origin)
Status: OWNER (on the owner's laptop)

# Black that looks black

The owner approved both skies: don't touch them. "The black doesn't look black anymore, it looks grey."

**The cyan view from driving-20 is explained:** it was the alert zone of the Kitsune the test itself had spawned, a filled 600-stud disc at roof height. It is now a thin circle on the ground.

## Do
1. `game file.rbxl`, backup, Rojo for the local file only, merge `origin/night-sky`. Keep the local picture ids, TestSave and DataService. Never publish, upload nothing.
2. **Play, inside a spawn zone, by day and at night:** no tint on street or cars. The thin circle is on the ground, doesn't run through the air or over tall roofs, and goes with the spawn. Setting "Spawn alerts" off: gone. Output clean.
3. **Black Midnight car at night, seated and on foot, with no spawn zone near,** then once inside one: side, three-quarter front, behind; one place under a street lamp, one dark place. Compare `DARK_FLOOR` 0.10, 0.14 (set now) and 0.18 in one labelled sheet, with a Graphite car beside it for comparison.
4. Rule for choosing: **first it must look black at a glance, clearly darker than Graphite and never grey or blue.** Only then: door line and wheel arches just visible. If the lamps make it grey, lower `STUDIO_KEY_DARK` (22) before raising the floor. Set the best one.
5. Drive at 100 at night, and by day the same car: truly black, as in the shop.

## Show the owner
The sheet with your choice marked, and leave the place so he can press Play and see it himself (one line how).

## Report
Chosen numbers, pictures in `Assets/Previews/<date>_black/`, `PROGRESS.md`, commit with `[task driving-21]`, push `night-sky`. Ids stay out of git.
