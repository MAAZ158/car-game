# Brief: plan for the new dealerships in the game code

Written by the owner's map Claude, 24 Dec 2026, for the friend's Claude Code. **Deliverable: `DEALERSHIP_V2_PLAN.md` in the repo root on `map-v2`, nothing else.** No code, no place edits, until the owner has said yes to the plan.

## Goal
Every player's dealership becomes the new one: same interior everywhere, outside by district, garage beside it. Players keep everything they own. The test room on plot 28 (`BuildDealRoom.luau`) shows the finished look and all positions.

## What the plan must answer
1. **Who builds what, when.** Today each plot is a greybox that stands in the place; floors 2 to 4 are built when a player has bought them. The test room alone has about 740 parts, 411 of them show cars; up to 36 plots. What stands always (shell, garage, closed roof), what is built only for an owned plot, what is copied from a kit? Name part counts and the expected memory and frame rate for 30 owned plots, four floors each.
2. **Buying floors.** Ground floor, V2 pieces at 19, 33, 47, roof piece on top moving up, ceiling closed until bought, blossom garden where the escalators will stand (later model, plan the place). Interior of floors 2 to 4, escalators `V1` for the first and `V2` for the others.
3. **Display cars.** 16 spots keep their names `DisplaySpot1` to `16` and their meaning in saved data; new positions and directions from the test room (front pair side-on, back pair along the walls), cars 1.0 up on the platforms. Lock signs, labels through glass, buying, stealing: what depends on the old row of four?
4. **Escalators.** One up, one down, both carried by tread velocity as today; moving steps in the new dark look instead of cyan lines. Owner leaves while visitors are upstairs.
5. **Staff.** Desk becomes the round reception; staff stand inside it; new trails to all 16 cars over the escalators; the old back entrance and the office disappear. Sofas with seats.
6. **Garage.** `GarageZone`, `GarageSpawn` stay at their places; `GarageTerminal` moves to the outside wall (test room). Contract board and prompts with it. The lane is narrower than the zone: does storing still work everywhere a car can stand?
7. **Colour shop.** Stays where it is (x 5 to 50, z 0 to 40), new look later. Its door and the driveway (18 wide) must stay reachable past the wider garage.
8. **Outside by district.** Marker attribute `District` to style: Shinbaya Neon; Kirigaoka, Bamboo, Hanazono, Hanamori Japanese; Forest Lodge; Farmland, Outskirts Barn; Midtown, Ginmon, Kita City; TekkoYard, Docks Harbour (not finished yet). Player's name on the roof sign, through Roblox's text filter where the text is not a plain user name. The old street sign and its poles go.
9. **Which code line.** `map-v2`, `car-kaze-rs`, `cars`, `controllers-startup` and `main` differ. On which branch does this start, and what has to be merged first?
10. **Safety.** Saved data stays readable in both directions, or a clear step with a way back. A switch in `Config` for old and new dealerships until the owner has tested. The live place 118121598057756 is not touched.

## How the plan has to look
- **First page for the owner, in simple words, without code names:** what players will notice, what changes for people who already own floors and cars, the steps in order with a time for each (every step at most 30 minutes, testable on its own), what could go wrong, and **the decisions he has to make, at most five, each with your recommendation**.
- Second part for us: answers to the ten points, files that change, data, tests per step.
- Verify against the real code, name file and function. Say what you could not find out.
- Read `PHASE9_PLAN.md` for the old decisions. Where the new design changes one of them, list it.

## Finish
Commit and push `DEALERSHIP_V2_PLAN.md` to `map-v2`, show the owner the first page in the chat, and **STOP**. The map Claude reads the second part and answers here.
