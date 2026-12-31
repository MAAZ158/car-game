# The owner's keywords for the night sky (1 Jan 2027)

"Make it midnight black with aesthetic color and not too bright." Then, after the first picture: "The color should be darker and clouds are fine during day not night." Picture of the target: `SkyTest/Target.jpg`. Reports answer each keyword: visible, yes or no.

| # | Keyword | In Roblox | Here |
|---|---|---|---|
| 1 | Volumetric atmospheric scattering | `Atmosphere` object | Night-blue air with a violet fade towards the horizon (`LookController`) |
| 2 | Procedural starfield generation | Engine stars (`StarCount`) + painted | 4,500 small ones over about 2,600 painted ones in four colours |
| 3 | Dynamic skybox rendering | Sky pictures change and turn | Day and night sky, slow turn 0.04 degrees/s (`SkyController`) |
| 4 | Moonlight global illumination | No global illumination | Moon as the light source, cool colour on what faces it, coloured shadows, light under the horizon that car sides mirror |
| 5 | Volumetric cloud rendering | Real: `Clouds` object | **By day only:** white clouds; none at night |
| 6 | Atmospheric haze simulation | `Atmosphere` haze | Haze 0.7, very dark, so neon stands out |
| 7 | HDR night sky tonemapping | The engine's own HDR and tone curve, not ours to write | Pictures painted for what is left after Roblox dims them at night |
| 8 | Sakura petal particle systems | ParticleEmitter | A few in the wind everywhere outdoors; thick ones stay at the trees (map) |
| 9 | Cinematic color grading | `ColorCorrectionEffect` | A little more contrast and colour, cooler tint; off with "Cinematic colours" |
| 10 | Procedural cloud layer blending | Own code | By day: two slow waves for cover and thickness, holes open and close |
