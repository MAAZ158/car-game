# Phase 4: stealing player cars (design doc §5, §6, §7)
**Done when** (doc §17): one player can steal another player's car out in the city, and every safe rule blocks stealing correctly.

## Decisions (from the owner)
1. **On foot only:** the thief must be on foot to start the unlock bar.
2. **Driven car (jack window):** the target must stay below `Steal.JackSpeedThreshold` (10 studs/s) for `Steal.JackHoldTime` (2 s), with the thief on foot within `Steal.JackRange` (15 studs). That opens the jack window. Parked or abandoned cars in the city skip this step.
3. **Owner alert:**
   - When the unlock starts, the owner gets a banner and an alarm sound.
   - The steal cancels if the car goes faster than the threshold, or if the thief and car are more than `JackRange` apart.
4. **Success:** the owner is ejected and left standing on the road next to the car. The car becomes Hot, with the thief in the seat.
5. **A Hot car can be stolen again by anyone.** The new thief's `DealershipLockTime` (120 s) starts over.
6. **Abandoned stolen player car:** with no driver for `Steal.AbandonTime` (30 s), it returns to the original owner's garage. If the original owner has left the game, it simply stays in their data. Nothing ever left it, so the model is just removed.
7. **Delivery:** after the lock time, driving it into the thief's garage moves the record from the original owner's data to the thief's. This is the only moment data changes.
8. **One `IsStealable(model)` function.** A car is stealable only if all of these hold:
   - It isn't a beginner car.
   - It isn't `InDealership` on its owner's plot.
   - `LockedUntil < now` and `ProtectedUntil < now`.
   - It isn't a chase cutscene car.
9. **Same unlock bar as Phase 3:** 5 tries, `RetryCooldown` 10 s, judged at the drawn marker time, and "Too fast!".

## Reused from Phases 1–3
- **`StealService`:**
  - `startUnlock`, `onSubmitUnlock`, `startCooldown`, `steal`.
  - `hotCars` and the abandon timer.
  - `UnlockBar.Check`, `PING_ALLOWANCE`.
- **`CarSpawnService.OnFoot`.**
- **`VehicleService`:**
  - `IsProtected` (Hot cars are never despawned), `SeatDriver`, `GetActiveCar`.
  - The Drive prompt, which follows `OwnerUserId`.
- **`DealershipService`:**
  - The `InDealership` attribute, set at 5 Hz and only on the owner's plot.
  - `CanStore` / `store`, with the Phase 3 `HotSpawnCar` delivery path.
  - `GarageHasRoom`.
- **`DataService`:** `GetData`, `AddCar`.
- **Client:** `UnlockBarController` (bar, Hot HUD, "Steal in Ns" prompt countdown) and the `GarageController` toasts.

## 1. Unlock targets: spawns and player cars (refactor in `StealService`)
- Today an attempt points at a spawn (`attempt.spawn`, cooldown keyed by `spawn.id`). It becomes a **target** with:
  - `model`.
  - `kind`: `"spawn"`, `"player"` or `"hot"`.
  - `spawn?`.
- The cooldown is keyed by the car model, and the `StealCooldownId` attribute becomes a model id attribute (`CarKey`) set on every car.
- `UnlockStarted` and `SubmitUnlock` keep their payloads; `id` becomes the target's `CarKey`.
- One "Steal" `ProximityPrompt` (key F) goes on every player car's seat, as Phase 3 spawns already have:
  - **Client:** the prompt shows only when it's useful to you. The car isn't yours; it's stealable (`Stealable` attribute set by the server); and either it's parked, or a jack window is open for you.
  - **Server:** checks everything again when the prompt is triggered.

## 2. Server: `IsStealable(model)` (`StealService`, public)
- A player car (`CarUuid` + original owner) needs the owner's record:
  - `not record.IsBeginner`.
  - `LockedUntil < os.time()` and `ProtectedUntil < os.time()`.
- The model needs:
  - `not model:GetAttribute("InDealership")`.
  - `not model:GetAttribute("CutsceneCar")`, the attribute Phase 5 will set.
- A Hot car (a player car or a Phase 3 `HotSpawnCar`) is always stealable (Q3), except as a chase cutscene car.
- The server mirrors the result onto a `Stealable` attribute at 2 Hz, so the prompt can show or hide.

## 3. Server: jack window (`StealService`, 5 Hz)
- **Tracked pairs:** every pair of (thief on foot, player car with a driver) within `JackRange`, keeping `slowSince[thief][model]`.
- **Trusted speed (anti-spoof):** the driver's client owns the car's physics, so its reported velocity can be faked. Every 5 Hz tick the server also measures how far the car really moved since the last tick (distance / time). The speed it uses is the **smaller** of the reported velocity and the measured one. A faked high velocity on a car that isn't really moving can't keep the window shut or cancel a steal. Shaking back and forth barely moves the car over 0.2 s, so it can't fake real movement either.
- **Window opens:** when that trusted speed stays under the threshold for `JackHoldTime`. The server fires `JackWindow(car, true)` to that thief.
- **Window closes:** if the car speeds up or the thief leaves range. The server fires `JackWindow(carKey, false)`.
- **Parked cars** (no driver, State `Parked`) need no window.

## 4. Server: unlock start, owner alert, cancel
- **`startUnlock` on a player car**, on top of the Phase 3 checks:
  - `IsStealable`.
  - If the car is driven, the jack window must be open for this thief.
  - The thief isn't the driver and isn't the original owner (see Q6).
- **Alert:** the server fires `StealAlert` `{ carName, thiefName, active = true }` to the **current driver**, or to the owner if the car is parked. The client shows a red banner and plays an alarm sound.
- **Cancel checks (5 Hz while the attempt runs):** the car is faster than the threshold, the thief and car are more than `JackRange` apart, or the thief is no longer on foot. Then:
  1. The attempt ends.
  2. The thief gets "The owner got away."
  3. `StealAlert active = false` goes to the alerted player.
  4. The retry cooldown starts (see Q7).

## 5. Server: success, ejection, Hot state
1. If someone is driving: remove the `SeatWeld` and set `Sit = false`. Then move the ejected player to the road beside the car: raycast down from 6 studs to the side of the seat (the clear side), then 3 studs up.
2. Set the attributes:
   - `State = "Hot"`.
   - `HotPlayerCar = true`.
   - `OriginalOwnerUserId` = the record owner. It's kept through re-steals.
   - `OwnerUserId` = the thief.
   - `StolenAt = now`. A re-steal resets it.
   - `CarUuid` = the owner's uuid. It doesn't change until delivery.
3. Seat the thief with `SeatDriver`, and add the car to `hotCars`.
4. **Owner's garage:**
   - `VehicleService` drops the car from the owner's active-car slot.
   - `onSpawnOwnedCar` refuses a uuid that's Hot in the world ("That car has been stolen.").
   - The garage menu shows it as **STOLEN**.
5. Everyone gets the toast "X stole Y's <car>!".

## 6. Server: abandon, thief leaves, delivery
- **Abandon (no driver for `AbandonTime`):** the model is removed; nothing in data changes. If the original owner is in the game, they get "Your <car> was returned to your garage." (Phase 3 spawn cars are still just removed.)
- **Thief leaves the game** with a Hot player car: same as abandon, it goes back to the owner (see Q2).
- **Delivery (`DealershipService.CanStore` / `store`), a new `HotPlayerCar` case:**
  - Allowed when `now - StolenAt >= DealershipLockTime` and the thief's garage has room.
  - `store` moves the record. With the original owner **online**:
    1. Copy their record.
    2. Remove it from their `Cars`.
    3. Add the copy to the thief as a new uuid, with `AcquiredAt = now`, `ForSale = false`, `ProtectedUntil = 0`.
    4. Then store the car as usual.
  - With the original owner **offline or in another server** (Q1 = b):
    1. The server sends `{ Type = "CarStolen", CarUuid, CarId, ThiefName }` to the owner's save with ProfileStore `MessageAsync`. A copy of the record, taken when the car was first stolen, is what goes to the thief.
    2. Once the message is written, the copy is added to the thief.
    3. The owner's `DataService` registers a `MessageHandler` as soon as their profile loads, before the profile is usable. So the car is removed before they can open the garage or spawn anything. They then get "Your <car> was stolen by X." If the owner is playing in another server, the message reaches that server: the record is removed there, and if that car is out, its model is removed too.
  - **Leaving the game never saves a stolen car:**
    - The thief's data gets the car only at delivery.
    - A thief leaving returns the car to the owner (Q2).
    - An owner leaving while their car is being unlocked doesn't make the car vanish: a car being stolen is protected from despawning.

## 7. Config / Remotes / client
- **Config:** no new values; it uses `Steal.JackSpeedThreshold`, `JackHoldTime`, `JackRange`, `DealershipLockTime`, `AbandonTime`, `RetryCooldown`, `UnlockZone`. An alarm sound id goes in `Config.Sounds.StealAlarm` (see Q8).
- **Remotes:** `JackWindow` (S→C, carKey, open) and `StealAlert` (S→C, info).
- **Client:**
  - A new `StealAlertController`: banner and alarm.
  - `UnlockBarController`:
    - The prompt is shown or hidden from `Stealable`, the jack window and parked state.
    - The Hot HUD covers `HotPlayerCar`.
  - `GarageController` shows the STOLEN tag.

## 8. Tests (real input where timing allows; positioning and setup scripted in playtest evals)
1. **Parked city car:** P2 walks up, presses real F, and the bar opens. P1 gets the banner and sound. A steal makes the car Hot under P2, and P1's garage shows STOLEN and refuses to spawn it.
2. **Driven car:** P1 drives faster than 10 → no prompt for P2. P1 slows below 10 for 2 s with P2 within 15 → the prompt shows. Real F starts the bar and P1 is alerted.
   - Success → P1 is standing on the road next to the car, and P2 is seated.
3. **Cancel:** during the unlock, P1 speeds above 10 → cancelled, both are told, and P2's cooldown starts. Then the same with P2 walking out of range.
4. **Safe rules, each blocking one by one:** beginner car; car on P1's own plot; `LockedUntil` in the future; `ProtectedUntil` in the future; `CutsceneCar` attribute (set in an eval). Each one: no prompt, and a forced remote call is refused.
5. **Re-steal:** P3 steals P2's Hot car (3-player test). `StolenAt` resets, and `OriginalOwnerUserId` is still P1.
6. **Abandon:** P2 leaves the Hot car for 30 s → it's removed, and P1 is told and can spawn it again. With P1 having left the game first → removed, and P1's data still has it after a rejoin.
7. **Thief leaves the game** → the car is back to P1 (Q2).
8. **Delivery:** early → refused. After 120 s → P1's data no longer has it, P2's data has it (value and customisation kept). After rejoins, it's still that way.
   - **Owner offline:** P1 leaves after the steal, and P2 delivers. A new playtest session starts, and P1 loads again: the car is gone from P1's garage, and P1 sees "Your <car> was stolen by P2".
8b. **Speed spoof:** set a fake high velocity on a car that isn't moving. The trusted speed stays low, so the jack window still opens and a steal isn't cancelled.
9. **Abuse:** a forced unlock start on a car outside the jack window, too far away, while seated, or by the owner; fake car keys; remote spam. All refused.
10. **Phase 3 regression:** spawn steal, bid, abandon and the dev panel still work.

## Build order (after approval, on branch `phase4-draft`)
1. Target refactor + `IsStealable` + the prompt on player cars.
2. Parked-car steal, alert, Hot state, garage STOLEN.
3. Jack window, cancel, ejection.
4. Abandon / leave return, re-steal.
5. Delivery transfer.
6. Tests, PROGRESS.md, push. No merge until you approve.

## Answers (approved by the owner)
- **Q1: (b).** Deliver even if the original owner is offline or in another server. The thief gets the car now, and it's removed from the owner with ProfileStore `MessageAsync`, applied when their profile loads, before they can spawn any car (see §6). Known risk: if the server crashes after the message is written but before the thief's save, the car is lost rather than duplicated. The message is sent first on purpose.
- **Q2:** the thief leaves → the car returns to the original owner (same as abandon).
- **Q3:** a Hot car is stealable everywhere, including the thief's plot. `InDealership` only protects cars that aren't Hot.
- **Q4:** the original owner can steal back their own Hot car with the unlock bar. It's recovered right away: no longer Hot, their active car again, and nothing changes in data.
- **Q5:** on a re-steal, both the current thief (driver) and the original owner get the alert.
- **Q6:** anyone can steal except the original owner, who uses Q4.
- **Q7:** an owner-caused cancel starts the thief's 10 s retry cooldown.
- **Q8:** I suggest 2–3 free alarm sounds from the Creator Store and play each in a playtest. The owner picks one; nothing is inserted before that. Until then `Config.Sounds.StealAlarm` is empty and the banner shows with no sound.
- **Q9:** a stolen record still counts toward the owner's `GarageSize` until delivery.
- **Q10:** the ejected owner is left on foot in Phase 4.
- **Extra:** the server checks the jack-window speed against measured position change (§3).

**Not in Phase 4:** chases, HP and the cutscene car choice (Phase 5); the freeze button (§10); buying car locks or protection (Phases 6/11). The `LockedUntil` / `ProtectedUntil` checks are built now and tested by setting the values in a playtest.
