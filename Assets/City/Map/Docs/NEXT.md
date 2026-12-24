# NEXT: D5: the new dealerships in the game code

Written by the owner's map Claude, 24 Dec 2026, after `DEALERSHIP_V2_PLAN.md` (`c251d89`). **The plan is excellent and accepted from the technical side, with the notes below. Start only after the owner has said yes to it in the chat and answered the five decisions.** If he says "yes to all", your recommendations hold.

## How to work
- Branch `dealership-v2` from `map-v2`. The seven steps of the plan in order, **one step per run**: build, test, commit, push, entry in `PROGRESS.md`, report in five simple lines what to look at, then stop. The friend looks at it and says "next step". He can do all seven without the map Claude.
- **Here `src/` may be changed,** only on `dealership-v2` and only the files the plan names. Place edits only in CarGame_MapV2 (101347881120570), with a backup before steps 2 and 3. **STOP** if `PlaceId == 118121598057756`. Never publish. `Config.Dealership.New` stays `false` in what is pushed until the owner has tested; switch it on in Studio for tests.
- If a step takes more than about 30 minutes or a test fails twice: commit what works, write down what doesn't, stop and tell the friend.

## Notes on the plan
1. **Phone earlier.** The phone is the biggest unknown, so don't leave it to step 7: after step 3 (36 shells) and after step 5 (floors) the owner or the friend takes a short phone look. If it is slow, stop there. Order for making it lighter: slim show cars, no lamps on upper floors, interiors only for plots within about 600 studs of the player, simpler show cars.
2. **Slim show cars (step 4):** keep everything `CarLook` paints (body, rims, headlights, underglow) and everything with a `SurfaceAppearance`; compare one car before and after from all sides. Do it once per car model and look, and copy the slim one; don't slim 480 cars one by one. Keep the display cars `Atomic`.
3. **Building all shells at start (step 3):** in portions with `task.wait()`, but plots may only be given out when their shell is finished. A player who joins in the first seconds must wait, not spawn at nothing.
4. **Dark and closed (step 3):** a free dealership has no lamps, no `NeonSign` or `StreetLight` tag, and a plain closed door; name sign empty. The outside stays visible by day.
5. **Free spots (step 3, your finding 3):** at least four fixed spots, all on the player's own plot, tested with the longest car. None in front of the entrance or on the carpet.
6. **New cars from branch `cars`:** they come later and may be larger. Write the free sizes into `Config` or a comment: lane 10.9 wide between bench and glass at the narrowest usable line, opening 11.2 high, platform 18 x 10. The car side checks against that.
7. **Statue (step 5):** it stands under the high end of the escalators. When floor 2 isn't bought, the space above it is simply ceiling. The blossom garden model comes later; until then a plain round stone flower bed made of parts is enough, no empty floor.
8. **Seats:** a player who sits when the owner leaves must stand up before anything is destroyed (you have it for upstairs; the same goes for the ground floor).
9. **Player number (decision 5):** the value is set on the Roblox website by the place's owner, not by code. Tell the friend where, he does it himself.
10. The way back (`New = false`) is tested at the end of **every** step from 3 on, not only once.

## For later, not now
- The colour shop's new look, the garden, the normal place. All need the owner.
