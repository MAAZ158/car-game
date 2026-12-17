# NEXT: Map M1c (data v4.2)

Written by the owner's map Claude, 17 Dec 2026. This file is the current task. Replace nothing in it; report in the format at the end.

Place 101347881120570 only (STOP if PlaceId == 118121598057756). src/ untouched. Branch map-v2.

0. SYNC. `git pull` on map-v2. If a v4.2 zip was already unpacked locally, discard those local copies of Assets/City/Map first (`git checkout -- Assets/City/Map`); the commit holds the same files.
1. DATA v4.2. Assets/City/Map/MAP_BRIEF.md first line must end "(v4.2, 17 Dec 2026)" (else STOP). Verify: 62 roads, 25 plots, 47 car spawns, 35 spawns, marketplace size [600, 400]. Replace ServerStorage.MapV2Data (roads + markers). Read brief §8 v4.2.
   Terrain PNGs are not in git (.gitignore). Take heightmap_16bit.png, heightmap_8bit.png and colormap.png from `G:\roblox games\CAR GAME DEV\GAME MAP\Car-Game-Map-Pack.zip` (its MAP_BRIEF.md must also say v4.2, else STOP and tell me). Put them in Assets/City/Map/Data/ (ignored by git) and overwrite the PNG backups.
2. TERRAIN. workspace.Terrain:Clear(). Tell me: Terrain Editor > Import, heightmap_16bit.png + colormap.png from Assets/City/Map/Data, Position 0,460,0, Size 9500,1000,9500, click Import. WAIT for "terrain done". Re-check RB3 20.1, RB5 261.3, K1 554.2, SUMMIT 719.3, X1 19.2 (|Δ| ≤ 3, else STOP).
3. MATERIAL AUDIT (measure, don't fix). ReadVoxels on a 64-stud grid over the whole map, at the surface. Report counts per material. If Slate > 0: list up to 10 sample positions (X, Z) and STOP before any replace pass. Do NOT re-run the M1a-fix Slate→LeafyGrass pass.
4. REBUILD in order: BuildRoads, BuildMarkers, BuildDealerships, BuildMarketplace. Patch BuildMarketplace so the ParkingLot size comes from markers.json marketplace.size (600×400) and the 24 spots + hall fit inside it (show the diff). Keep the M1b tag rules: nothing in ServerStorage.OldMap may be picked up.
5. GATES: poke-through ≤ 0.5%, floating ≤ 1% (separate overpass-over-trench points as before). Ridge circuit: report min/max Y and max grade (expected about 337–455, ≤ 10%). Marketplace: only market_access touches the lot; the Kurogane trench must no longer touch it. 25 dealerships, no road overlaps.
6. Update Docs/test-drive.md: checkpoints 10 and 12 and the teleport table get the new Marketplace coordinates from markers.json; add checkpoint 13 for the ridge circuit at its lowest point.
7. Screenshots (≤ 1600 px, < 1 MB) → Assets/Previews/2026-12-17_map-m1c/: the ridge circuit from the same angle as m1b/ridge_circuit.jpg, the Marketplace with the Kurogane cut north of it, a dealership.
8. Tell me to save the place (File > Save). PROGRESS_ASSETS.md entry at the top. Commit "Map M1c: data v4.2, ridge circuit follows ground, Marketplace clear of tunnel". Push.

DO NOT: run tools/BuildCity.luau; edit src/; delete ServerStorage.OldMap; publish; edit this file.

REPLY FORMAT (nothing else):
## Terrain — Δ table
## Materials — counts | Slate samples (or "none")
## Gates — poke % | float % | ridge circuit Y min/max, max grade | Marketplace touches | dealerships
## BuildMarketplace diff
## Screenshots — paths
## Commit — hash
