# The owner's keywords for the day sky (1 Jan 2027)

"Breathtaking, highly realistic daytime sky … expansive, vibrant and immersive without appearing artificially oversaturated or cartoonish." "Just like you designed the night sky design the day sky as well." Target: `SkyTest/Target_Day.jpg`. Reports answer each row: visible, yes or no.

| Keyword | In Roblox | Here |
|---|---|---|
| Physically based, Rayleigh and Mie scattering; deep blue overhead to pale cyan | Engine has `Atmosphere`, no real scattering model | The painted sky is calculated from the optical depth of air per colour; `Atmosphere` adds the haze in the city |
| Dynamic skybox, layered textures, HDR sky, tonemapping | Pictures are not HDR; the engine's own HDR and tone curve | 4 painted pictures (sky + cirrus + far cumulus), day / night swap |
| Volumetric cumulus, procedural clouds, varying density, parallax, wind | `Clouds`, `GlobalWind`; hardly showed in the test | Big clouds calculated as 3D shapes and painted into the sky, which drifts slowly; no parallax. Roblox clouds off (`ROBLOX_CLOUDS`) |
| Cirrus, multi-layer blending | Painted | High cirrus and far clouds painted behind the moving ones |
| Cloud shadows | **Roblox clouds cast none** | Now and then a cloud "passes the sun": sunlight drops up to 20 %, everywhere at once, not as moving patches |
| Dynamic weather | Own code | Only the sunlight changes (clouds before the sun); changing cloud cover needs `ROBLOX_CLOUDS`. No rain |
| Volumetric sunlight, sun glare | `SunRaysEffect`, `Atmosphere.Glare` | Soft rays 0.05, glare 0.2; stronger in the golden light |
| Lens flare | Own code | Three faint discs, only towards an uncovered sun |
| Ambient sky light, global illumination approximation | No global illumination | `EnvironmentDiffuseScale` 0.6, blue ambient in the shade |
| Soft shadow cascades | The engine's own (Realistic) | `ShadowSoftness` 0.25 |
| Haze, horizon blending, perspective | `Atmosphere` | Haze 0.8, pale cyan |
| Colour grading, exposure, white balance, saturation | `ColorCorrectionEffect` | White sun against blue shade, +0.06 saturation, +0.08 contrast |
| Sunrise and sunset (added) | same | Warm `golden` light before 7:18 and after 16:54 |
