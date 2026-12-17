# NEXT: owner's test drive of the M1f build (no Claude Code task yet)

Updated by the owner's map Claude, 17 Dec 2026. M1f (`39fed61`) is reviewed and accepted.

Data v4.7 is already in git (level approaches at T-junctions, for the shrine_rd_2/skyline_shrine step), but **do not build it yet**. It goes into M1g together with whatever the owner finds on the test drive, so the owner only re-imports terrain once.

If asked to help with the test drive: use the M1f build in CarGame_MapV2 (place 101347881120570) and `Docs/test-drive.md`. Write each checkpoint's result (OK, or problem + note) in its Result column. Commit "Map M1 test drive: results" and push. Do not change the place, the data or src/ while doing this.

Open decision for the owner (not a map task): the mini map JSON is 199,775 of Roblox's 200,000-character StringValue limit, so the M3 street import will break MapService unless `src/` changes first.
