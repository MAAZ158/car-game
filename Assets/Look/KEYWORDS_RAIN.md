# The owner's keywords for rain (2 Jan 2027)

From his "Master prompt: photorealistic cinematic rain system" (written for Blender; here translated to what runs live in Roblox). Target: `Rain/Target_Rain.jpg`: "Every frame should look like a professionally shot luxury car commercial." Palette: deep charcoal, cool blue, muted grey, warm amber, reflective silver. **Avoid: cartoonish drops, excessive fog, uniform puddles, plastic-looking wet surfaces, overexposed light.** Rain 30 % of every night and 30 % of every day. The road does **not** get slippery. Every report answers each row: visible, yes or no.

| Keywords | Here |
|---|---|
| Procedural, high-density, multi-layer rain; velocity variation; wind; variable intensity; GPU particles; streak blur | Three layers of streaks, one strength for everybody, gusts |
| Collision-based splashes, splash particles, ripples | Ray from above, splash and ring where it hits |
| Water accumulation, procedural wetness, dynamic roughness, micro-roughness, PBR asphalt, puddles | Three wet materials, in steps, drying slowly |
| SSR, ray-traced reflections | **Not in Roblox.** Sky in the puddles, highlights of real lamps, and light streaks where a mirror would show the street lamps |
| Anisotropic, reflection blurring, puddle distortion, Fresnel | Streaks stretch towards the viewer and tremble; Fresnel is the engine's own |
| Volumetric fog, scattering, haze, light shafts | Wet air, mist above the road, wider glow round lamps, existing headlight beams |
| Low-key lighting, HDR, warm and cool contrast, colour grading, bloom | Rain version of both looks |
| Global illumination, ray-traced shadows | Not in Roblox |
| Tyre spray, road mist, distant rain curtains, cloud coverage | Yes |
| Wind in trees | The map's own script |
| Drops on paint and glass, windscreen trails, wet leaves | **Later**, step 2 |
| Depth of field, bokeh, macro, dolly, film grain | Film camera effects. Not while driving; maybe in the showcase camera, step 2 |
| Surface displacement, refraction | No |
