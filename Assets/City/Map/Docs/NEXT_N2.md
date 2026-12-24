# N2: bring in the finished models for the neon city. About 30 minutes

Written by the owner's map Claude, 25 Dec 2026. **Only after N1 is done.** Then N3 (`NEXT_N3.md`) places them. The owner said: use what is finished, leave out what is not.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; Rojo with `servePlaceIds`; branch `map-v2`, pull first; `src/` untouched; don't publish. Nothing in the city changes in this step, only `ServerStorage.CityKit` is added.

## Steps
1. Fetch branch `props` (read only, for example with `git worktree`). The models are `Assets/Props/<Name>/Export/*.fbx`.
2. Upload (private, 1 m = 1 stud, as for ShinKit) the 39 models in `MODELS` of `Tools/ImportCityKit.luau` and the pictures in `IMAGES` that are still 0. **Reuse** every picture that is already uploaded for another kit (Kiri_Lamp_Sheet, Kiri_Parking_Sheet, Street_Sheet and so on: look in the other Import scripts and in the progress log first). Fill in the ids.
   If uploading takes too long, this order: garage, store, court, parking lamp, festival lamp, carts, tyre wall, phone booth, capsules, bench, mirror, cone, wheel stop, taxis, vans, wall set, roof set, billboard; railway last.
3. Run `ImportCityKit.luau`. It lists sizes, what has no id, and variants with fewer parts than the list. Kiri_VendingMachine and Sakura_Tree_B are taken from KiriKit and are not in the list.
4. One of each in a row on the empty test spot, picture by day and by night, then remove the row.

## Checks (only these)
- Sizes: garage 150 x 100 x 44.6, court 103.9 x 60 x 21.4, store 56 x 40 x 17.9; feet at 0; fronts at -Z.
- **Garage:** drive the widest car (Kaze) from the entrance over all ramps to the roof and down again. If it catches anywhere, do what its `NOTES.md` says: collision off for `Decks` and `Walls`, 95 invisible boxes from `Shin_ParkingGarage_Collision.json`, inside the kit model.
- "Failed to upload TexturePack" in the log: none.

## Finish
Commit the filled in ids, entry in `Assets/PROGRESS_ASSETS.md`, previews in `Assets/Previews/2026-12-25_city-kit/`, push to `map-v2`. File → Save (ask the owner). Then N3.
