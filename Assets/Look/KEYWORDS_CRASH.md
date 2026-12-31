# The owner's keywords for wall crashes (31 Dec 2026)

Every report about crashes answers each one: visible or felt, yes or no, and what is missing.

| # | Keyword | In Roblox | Here |
|---|---|---|---|
| 1 | Rigid body collision dynamics | Real, the engine's | `CarBumper` box against the world, flying bits with real physics |
| 2 | Procedural vehicle deformation | Real with EditableMesh, for meshes the place's owner owns; online only with "Allow Mesh / Image APIs" on | `CarDents`: paint, trim and doors bend at the point of the hit. Without permission: parts shift and tilt |
| 3 | Impulse-based collision response | Own code | `WallCrashController.respond`: small bounce, turn when hit off-centre |
| 4 | GPU particle systems | ParticleEmitter | Sparks and dust |
| 5 | Directional spark emission | Real | Along the way the car slides, away from the wall; steady while scraping a rail |
| 6 | Procedural debris instancing | Own code | 36 small parts used again and again: wall chips, paint, black plastic, glass |
| 7 | PBR damage textures | Decals with normal, roughness and metal maps | Mark on the wall, bare-metal scratch on the car (6 pictures, not uploaded yet) |
| 8 | Dynamic dust simulation | No fluid simulation: animated particles with drag | In the wall's colour, more the harder the hit |
| 9 | Impact camera shake | Own code | Kick away from the wall, smooth tremble 0.55 s. Setting "Crash camera shake" |
| 10 | Motion blur | No per-object blur: whole picture, very short | 0.28 s on hard hits only. Setting "Speed effects" |
