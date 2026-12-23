# Tunnel_Panel

Long light panel for tunnels and underpasses, after Maaz's picture. For the wall or, turned with its front down, under the roof.

- **Size:** 4 x 0.5 x 1.2 studs with the clips. Front -Y (the glowing side), back flat on the wall. **Triangles:** 172.
- **Real light:** none in the model, because hundreds are needed. The panels only glow. Idea: one `PointLight` (range 60) in the middle of the tunnel about every 48 studs, in the panels' colour.
- **Spacing in the preview:** walls every 8 studs, 20.4 up; two rows under the roof every 16 studs. The tunnels are wide: a bigger panel (scale 1.5) is possible.
- **On all day:** in tunnels and underpasses don't add the `StreetLight` tag, or `LightingController` switches the light off by day.
- **Where:** the four tunnels (`kurogane`, `ginmon_ug`, `south_tun_a`, `south_tun_b`; 64 wide, 24 clear) get no lamps from `BuildRoads.luau`. The underpasses have simple block lamps (`UnderpassLamp`) that these can replace.
- `Glow` is one flat face.

## Colours
The glow has no texture: only change the `Color` of the `Glow` part (and of its light, if it has one). One mesh does all colours. Any other colour works too.

| Colour | RGB |
|---|---|
| white | 255, 244, 225 |
| cool white | 225, 244, 255 |
| orange | 255, 150, 50 |
| pink | 255, 60, 150 |
| purple | 165, 70, 255 |
| blue | 50, 125, 255 |
| cyan | 60, 215, 255 |
| green | 70, 240, 95 |
| red | 255, 45, 45 |

- No collision, no words, no brand. Previews are Blender pictures with extra lights and a soft glow added; Roblox will look different. Not tested in Roblox or on a phone.
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.
