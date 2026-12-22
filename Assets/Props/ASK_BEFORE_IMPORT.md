# Ask before importing into Roblox

**For any Claude that imports or places these props:** before you start, ask the person you work for every open question below that is about the models you are importing. Ask in simple words, show the preview, and wait for the answer. Don't choose for them. Write the answer and the date behind the question, then change `[ ]` to `[x]`.

## Owner's yes for the drafts (answered, both exported)
- [x] **White temple (`Kiri_TempleHall`):** is the look OK? Preview: `Assets/Previews/2026-12-22_kirigaoka-street/2_temple.jpg`. **Answer (2026-12-23, passed on by Maaz):** yes, on the other three temple courts. Final build done.
- [x] **Pagoda (`Kiri_Pagoda`):** is a pagoda at the shrine OK? It is not on the handover's list. Preview: `Assets/Previews/2026-12-22_kiri-pagoda-draft/both_colours.jpg`. **Answer (2026-12-23, passed on by Maaz):** yes. Final build done.

## Ask when importing or placing
- [x] **Pagoda colour:** black with a green roof, or red with a black roof? Maaz keeps both: try both on the spot and use what suits best. It is one model with two colour maps. **Answer (2026-12-23, passed on by Maaz):** black with the green roof: use `Kiri_Pagoda_Sheet.png`, not the red one.
- [ ] **Pagoda spot:** where exactly? The `SHRINE` marker is on a road junction and the map has no plot there. It needs level ground of at least 60 x 60 studs.
- [ ] **Stairs:** should players be able to walk up the temple's and the pagoda's stairs? Now they can't. If yes: `CollisionFidelity` of `Body` to `PreciseConvexDecomposition`.
- [ ] **Cherry trees:** the old `Sakura_Tree` or the new, lighter `Sakura_Tree_B`? Preview: `Assets/Previews/2026-12-22_trees/sakura_old_vs_new.jpg`.
- [ ] **Vending machine:** is the Japanese writing on its sign OK? It only says "vending machine", but the buildings list asks for no readable words.
- [ ] **Poles and wires:** which streets get them? How to place and turn them is in the `NOTES.md` of `Kiri_PowerPole` and `Kiri_PowerWires`.
- [ ] **Torii gate (`Kiri_Torii`, finished, look approved by Maaz):** may it replace the plain red torii on roundabout RB5, with its two lanterns (`Kiri_Lamp_Torii`) and night lights? This is the new gate with the blue roof and stone steps. It is as wide as the plain one (34 studs) but about 9 studs taller, and the walkway is narrower (about 10 studs). Preview: `Assets/Previews/2026-12-23_kiri-torii/night.jpg`; positions in its `NOTES.md`.
- [ ] **Petrol station (`Petrol_Station`, finished, look approved by Maaz):** do you want it in the game, with its Japanese writing? It is on no list yet, and the buildings list asks for no readable words. Preview: `Assets/Previews/2026-12-22_petrol-station/night.jpg`.
- [ ] **Petrol station spot:** where? The map has none. It needs a level plot of about 75 x 95 studs beside a road.
- [x] **Big red temple (`Kiri_GrandTemple`, finished, look approved by Maaz):** do you want it on the biggest temple court, in place of the white hall there? The other three courts would keep the white hall. It is not on the handover's list and is larger than the hall's slot (109 x 82 studs instead of 50 x 42). Preview: `Assets/Previews/2026-12-23_temples-night/red_temple.jpg`. **Answer (2026-12-23, passed on by Maaz):** yes, on the biggest court; the white hall goes on the other three.
- [x] **Big red temple, ground:** the court slopes, so it needs a level terrace of about 115 x 90 studs. Should the front face the lower street in the south? Position in its `NOTES.md`. **Answer (2026-12-23, passed on by Maaz):** front faces the lower street in the south. The terrace still has to be made (map Claude).
- [ ] **Temple lanterns and night glow (`Kiri_Lantern_Temple`, finished, look approved by Maaz):** do you want them on all three temples? It adds up to 22 light strips per temple, so test it on a phone first. Preview: `Assets/Previews/2026-12-23_temples-night/red_temple_and_pagoda.jpg`. **Partly answered (2026-12-23, passed on by Maaz):** test on a phone first. Put them on ONE temple, test it on a phone, and only add them to the other temples if it runs well. Tick this after the test.
