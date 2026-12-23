# Tunnel_Lamp

Small flood lamp on a bracket for tunnel and underpass walls, after Maaz's picture.

- **Size:** 1.6 x 1 x 1 studs. Front -Y (the glowing side), the bracket's back flat on the wall. **Triangles:** 186.
- **Real light:** a `SpotLight` out of the front (range 30, angle 110). Check after importing that it points away from the wall. Leave it out where too many lights are near each other.
- **Spacing in the preview:** 13.5 up, every 48 studs on both walls.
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
