# Deal_Statue

White marble statue: a sports car, nose up on a slanted rock, half covered by a stone cloth, on a marble base (`DEALERSHIP_INTERIOR.md`, model 8), after Maaz's picture. Look approved by Maaz on 2026-12-24.

- **Not final yet: the size waits for the owner.** The plan says 6 x 6 x 9.3 studs; this one is 6.0 x 9.5 x 5.9, the long, low shape of the picture. After the owner's yes: set `"approved": true` and run the build. If it has to be 6 x 6, the statue must be made again.
- **Triangles:** 2,863 of 3,000. **Parts:** `Base` (box collision), `Statue` (car, rock and cloth, no collision).
- The car is invented: own nose, lights and grille, no badge.
- The small details (lamp bars, shut lines, spokes, folds) are baked into `Deal_Statue_Normal.png` and `Deal_Statue.png`. This is the first baked normal map of the factory: look at it closely in Roblox. It does not use the shared `Deal_Sheet`.
- `sculpt/` holds the scripts that made the shape; `sculpt/README.md` says how to run them. `build.py` only needs `statue.npz` and the baked maps. Until the final build puts the maps into `Export/`, they are only on Maaz's PC (`Textures/` is not in git).
- Not tested in Roblox or on a phone.
