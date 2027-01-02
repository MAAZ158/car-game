# Standard for every visual effect (owner, 2 Jan 2027)

His "Universal game visual effects system", shortened. It holds for every effect in the game, by whoever builds it.

**Core:** never the bare minimum. The most impressive, physically convincing and efficient version Roblox can really support; intentionally designed, professional, cohesive with the rest.

1. **Analyse first.** What is the real phenomenon? Split it into parts: light, movement, physics, material, depth, surroundings; foreground, middle, background.
2. **Build in layers:** particles, beams, raycasts, real lights, PBR materials, atmosphere, sound.
3. **It reacts to the world:** collisions, wetness, wind, gravity, second effects (splash, ripple, spray), light it throws on things near it.
4. **Quality:** natural variation, no visible repeat, right scale and density, soft transitions, never cartoonish.
5. **Roblox:** client side, pooled objects, particle limits, less with distance, `LowEffects` version, modular script with its numbers at the top.
6. **Steps:** analyse, design, build, interactions, look at it near, far, from the side, from above and while driving; write down the weakest point and fix it; then measure fps; then show.
7. **One style:** neon night city, warm lamps, never harsh white; fits weather, time of day and materials that are there.
8. **Report:** parts of the effect, pictures needed, numbers to tune, fps before and after, checklist yes / no.

**Before the owner sees it:** put the picture next to the target. If a stranger would ask "what is that?", it isn't finished. A missing or unsuitable picture is reported, not replaced by a plain shape.
