Task: cars-phone-test
Branch: cars-in-game (exists on origin)
Status: READY

# Get CarGame_MapV2 ready for a test with all 17 cars. Short: no uploads

The version online is from before `cars-super`, so the four Super cars don't show there. Work only in CarGame_MapV2 (place 101347881120570), never the normal place. **You don't publish: the owner clicks it himself.**

New on this branch: the Kitsune's driver sits further inward (`SEAT_X`, your measured -0.97), silver rims are built darker, and the test save holds every car (16 on displays, the 17th in the garage).

## Steps
1. Pull, serve this branch with Rojo (CLAUDE.md, "Rojo"). Back up `ReplicatedStorage.CarModels` as `.rbxm`. Run `BuildCars` with `Only = "Kitsune,Arashikage,Kurotora,Kurokami,Shogin,Ryujin,Raiden8"`.
2. Set `Config.Dealership.TestSave = true` in the open place only, never committed.
3. In a playtest check: `DataService.TestSave` is true, $10,000,000, 17 different cars with Kitsune, Arashikage, Kurotora and Kurokami among them; the hat is inside the Kitsune; the rims of the three other Super cars look silver, not white.
4. Stop here and tell the owner: save, then publish **CarGame_MapV2** to its own place, then shut down its old servers (an old server keeps showing the old version). Wait for his word that it's done.
5. When he says the test is over: `TestSave` off in the open place, he saves, nobody publishes. Write the result in `PROGRESS.md`, commit, push.

## What the owner looks at in the test
All four Super cars on the displays, driving Kitsune and Kurokami over the Ginmon road edge (very low cars), paint in the garage, frame rate on the phone.

## Limits
If `DataService.TestSave` is not true in step 3, stop: publishing then would touch real saves.
