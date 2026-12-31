Task: driving-10
Branch: driving-look-wip (exists on origin)
Status: OWNER (the owner does this one on his own laptop; on any other PC there is no new task)

# A night sky the paint can mirror: a short proof (25 minutes)

Rounds 1 to 3 showed: more lamps mostly light the road. Outdoors Roblox paint mirrors the **skybox**, and at night that is nearly black. `origin/driving-sky` (made from `driving-look-wip`) brings a sky with city-lit clouds and a warm horizon. Pictures: `Assets/Look/Sky_Side.png` (all four sides), `Sky_Up.png`, `Sky_Down.png`. **Not uploaded:** prove it in edit mode first, where local pictures do load.

## Steps
1. Laptop, local copy, backup. Merge `origin/driving-sky` into `driving-look-wip`. Never publish, upload nothing.
2. **Fix the graphics quality** in Studio (level 10 of 10 in edit and in Play, not Automatic) for all pictures. In round 3 the fresh playtest pictures `10` and `12` show no highlights and bright rims, as in Soft: a lower automatic quality may be the reason, and not the lamp code. Check that, and say yes or no.
3. Copy the three pictures into Studio's `content/textures/carlook`. In **edit mode**: same Midtown street, night values of `LookController` set by hand, `LightingStyle` Realistic, studio lamps off. Black Kitsune in Midnight (18,18,24) and in (30,32,42), white Kaze RS, red Shiden.
4. Pictures with Roblox's own night sky and with the new one (`Sky` faces as `rbxasset://textures/carlook/...`), same camera: front three-quarter, side, rear three-quarter; one wide street picture to judge the sky itself.
5. If the sky helps but is too weak or too strong, try these and note what looks best: `ExposureCompensation` stays; brightness of the pictures x 1.5 and x 2 (a copy, local), paint roughness 0.17 against 0.3 (a copy of `Paint_Rough`).
6. Put everything back: no `rbxasset://` id stays in the place or in git.

Also check whether `Light_Shaft` (70723832126186) loads now; it failed on 30 Dec.

## Report
Does the black car's shape read from all sides without lamps: yes or no. Before and after side by side in `Assets/Previews/<date>_sky/`, answers to step 2 and 5, `PROGRESS.md`, push `driving-look-wip`. Then show the owner.
