Task: driving-look-1
Branch: driving-look (exists on origin; made from driving)
Status: WAITING (the planner copies this to tasks/NEXT.md on main when driving-1 is done)

# Visuals step 1: cinematic colours (teal night, warm signs), on by default, with a setting

Compiled, never run in Studio. The colours of light, air and picture moved from the server (`LightingService`) to each player's screen (`LookController`), because the look is now a setting. Only CarGame_MapV2 (101347881120570).

## Steps
1. If `driving` has commits this branch lacks, merge `origin/driving` into it. Serve this branch with Rojo (CLAUDE.md).
2. Solo playtest, `TestSave = true` locally, never committed. Screenshots at the same four spots, setting on and off, at night (dev panel) and by day: Shinbaya Scramble, `kita_3` at the arcade, a tunnel, the Sakura Coast Highway.
3. Check: at night shadows and haze are teal, lamps and signs still warm; roads as readable as with the setting off; nothing burned white. SORA > Settings > "Cinematic colours" switches at once and stays after a rejoin. Low effects still turns bloom off. Day to night fades over 4 s. No errors.
4. Too dark, too green or too bright: tune only the numbers in `LookController`, at most 2 rounds.

## Report
What you changed, and pictures in `Assets/Previews/<date>_cinematic-look/`. Don't publish, don't merge.
