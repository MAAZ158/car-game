# New props for the whole map: work list

Written by the owner's map Claude, 24 Dec 2026. **The friend's Claude Code can work through this alone, top to bottom, one prop per run.** None of these exists yet (checked against `CATALOG.md`). The friend approves each look himself; the owner looks at the previews later.

## How to work
1. Take the next line without a tick. The friend makes a reference picture (prompt at the end) and puts it into `_Inbox/<Name>/`.
2. `/prop plan <Name>`, the friend looks, `/prop build <Name>`. Tick the line here in the same commit. Pull before every push.
3. **Only make them, don't place or import them.** The map Claude places everything later with a script. No questions about spots are needed.
4. Sizes are metres (x wide, y deep, z high). Triangles are upper limits; fewer is better, because most of these stand around dozens of times.
5. Share sheets: `Street_Sheet` for Road, Race and Street, the Shinbaya sheet for Shin. One new sheet each for Traffic, Dock, Farm with Nature, and Tekko. Every glowing part is its own neon part; warm lamps 200, 120, 70, never glaring white.
6. No real brands, logos or real car models. Japanese writing only as ordinary words, or blank.
7. Small things a car should knock over or drive through (cones, bins, boxes) get no collision; walls, vehicles and posts get a box.

## 0. Neon city, asked for by the owner on 25 Dec 2026 (most important after the race pieces)
Places: `Assets/Previews/2026-12-25_shinbaya-lanes-plan/` on `map-v2`. Shinbaya sheet unless noted. Vending machines, phone booths, food carts, power poles and wires are finished already.
- [ ] `Shin_ParkingGarage` multi-storey car park, three open decks, cars drive in, up the ramps and park; clear height 3.4 m, ramps at most 15 %, blank blue sign | 42.0 × 28.0 × 12.5 | 4,500
- [x] `Shin_ConvenienceStore` small 24-hour shop, bright warm glass front, shelves as a picture behind the glass, lit band with invented colours, no words | 15.7 × 11.2 × 5.0 | 1,800
- [ ] `Shin_BasketballCourt` street court: painted floor (own pattern), two hoops, wire fence on three sides, two lamps | 29.1 × 16.8 × 6.0 | 2,000
- [ ] `Rail_Track` elevated railway for two tracks, V1 straight piece 11.2 m long that repeats, V2 pillar pair that stands beside a 18 m wide street, V3 platform with a roof and stairs | 7.3 wide, underside 8.4 above the street | 500 / 300 / 2,500
- [ ] `Rail_Train` one middle and one end car, invented design, silver with one colour stripe, lit windows | 2.8 × 16.0 × 3.6 each | 1,500 each
- [ ] `Shin_WallSet` for bare walls: V1 air conditioning units on brackets, V2 drain pipe that repeats, V3 posters and stickers, our own pictures and simple Japanese words | V1 2.4 × 0.5 × 1.8, V2 0.2 × 0.2 × 4.0, V3 flat 2.0 × 1.5 | 250 / 60 / 4
- [ ] `Street_Newsstand` small newspaper kiosk, open front, magazines as a picture | 2.4 × 1.4 × 2.5 | 700
- [ ] `Road_SignSet` Japanese road signs on one post: V1 speed limit, V2 no parking, V3 one way, V4 parking | 0.6 × 0.1 × 2.8 | 80 each
- [ ] `Graffiti_Set` six flat wall pictures, our own art, no tags or names of real artists, see-through edges | 6.0 × 3.0 each, 1024 px for two | 2 each

Already further down in this list and wanted for the same place: `Shin_Capsule` (gachapon), `Street_Bicycle`, `Road_CurveMirror`, `Road_Cone`, `Street_GuardRail`, `Shin_RoofSet`.

## 1. Roads and racing (first: they matter most for driving)
- [x] `Road_Cone` V1 cone, V2 tall barrel, red and white | 0.4 × 0.4 × 0.7 / 0.6 × 0.6 × 1.0 | 120 each
- [x] `Road_Barrier` plastic barrier, red and white, joins end to end | 2.0 × 0.5 × 0.8 | 150
- [x] `Road_Works` folding barrier with two orange lamps and a blank sign | 1.8 × 0.6 × 1.3 | 350
- [x] `Road_Chevron` curve arrow sign, reflecting, V1 left, V2 right | 0.8 × 0.1 × 1.8 | 100
- [x] `Road_CurveMirror` orange round traffic mirror on a post, for Kirigaoka's tight corners | 0.9 × 0.4 × 3.0 | 300
- [x] `Road_Gantry` steel arch with two large blank signs, V1 over 18 m, V2 on one post | 18.5 × 0.8 × 7.5 / 6.0 × 0.8 × 7.0 | 1,200 / 600
- [x] `Race_Gate` start and finish arch, blank banner, neon edge, free width 18 m, free height 6 m | 20.0 × 1.2 × 8.0 | 1,500
- [x] `Race_TyreWall` stacked tyres, red and white, joins end to end | 2.4 × 0.6 × 1.2 | 500

## 2. City streets
- [x] `Street_GuardRail` pavement railing for pedestrians, joins end to end | 2.0 × 0.1 × 0.8 | 120
- [ ] `Street_PostBox` red Japanese post box | 0.5 × 0.5 × 1.3 | 250
- [ ] `Street_Hydrant` red hydrant with its round red sign | 0.5 × 0.4 × 2.2 | 300
- [ ] `Street_Planter` stone flower box, V1 long, V2 square | 2.0 × 0.6 × 0.8 / 0.9 × 0.9 × 0.8 | 350
- [ ] `Street_Bicycle` parked bicycle, V1 one, V2 a rack with four | 0.6 × 1.8 × 1.1 / 2.6 × 1.9 × 1.1 | 500 / 1,600
- [ ] `Street_Scooter` parked scooter, four colours | 0.7 × 1.8 × 1.1 | 900
- [ ] `Street_Boxes` crates and cardboard boxes for alleys, V1 to V3 | 1.5 × 1.0 × 1.2 | 150 each
- [ ] `Shin_Subway` metro entrance with stairs down, glass roof, lit sign | 3.6 × 7.0 × 3.6 | 1,500
- [ ] `Shin_Capsule` row of six capsule toy machines, lit | 1.8 × 0.6 × 1.6 | 600
- [ ] `Shin_Billboard` lit advertising board, V1 on a roof frame, V2 on a street post, picture is our own pattern | 9.0 × 1.5 × 6.0 / 2.0 × 0.4 × 3.5 | 700 / 200
- [x] `Shin_RoofSet` for flat roofs: V1 cooling units, V2 water tank, V3 antenna mast with red lamp | up to 4.0 × 4.0 × 6.0 | 400 each

## 3. Parked traffic (scenery, nobody drives or steals them; wheels do not turn)
- [x] `Traffic_KeiVan` small box van, four colours | 1.5 × 3.4 × 1.9 | 2,000
- [x] `Traffic_Taxi` old-style taxi with a lit roof sign, black, yellow, green | 1.7 × 4.6 × 1.6 | 2,500
- [ ] `Traffic_Truck` delivery truck with a blank box | 2.2 × 6.2 × 3.0 | 2,500
- [ ] `Traffic_Bus` city bus, lit windows | 2.5 × 10.5 × 3.0 | 3,000

## 4. Docks
- [ ] `Dock_Forklift` yellow | 1.2 × 3.4 × 2.2 | 1,500
- [ ] `Dock_Pallets` V1 empty pallets, V2 wrapped goods, V3 barrels on a pallet | 1.2 × 1.2 × 1.6 | 300 each
- [ ] `Dock_Bollard` mooring bollard, V2 with a rope | 0.7 × 0.7 × 0.8 | 150
- [ ] `Dock_Floodlight` tall mast with six lamps, warm | 2.4 × 1.0 × 16.0 | 700
- [ ] `Dock_Stacker` container stacker with a raised arm | 4.2 × 11.0 × 8.0 | 3,500

## 5. Countryside, forest, mountains
- [ ] `Farm_Barn` red-brown wooden barn, doors open, a car fits through | 10.0 × 14.0 × 7.5 | 2,500
- [ ] `Farm_Greenhouse` long greenhouse, clear | 6.0 × 18.0 × 3.2 | 700
- [ ] `Farm_Hay` V1 round bale, V2 stack of square bales | 1.5 × 1.2 × 1.5 / 3.0 × 2.0 × 1.8 | 150
- [ ] `Farm_Fence` wooden field fence, joins end to end, V2 gate | 3.0 × 0.2 × 1.2 | 120
- [ ] `Farm_Scarecrow` | 1.6 × 0.5 × 2.0 | 400
- [x] `Rock_Set` V1 to V4, boulders from 1 to 6 m, V5 long cliff piece | up to 9.0 × 5.0 × 6.0 | 200 to 700
- [ ] `Forest_Logs` stacked logs | 4.0 × 2.0 × 1.6 | 400
- [ ] `Forest_Cabin` small log cabin with a lit window | 7.0 × 8.0 × 5.5 | 2,000
- [ ] `Forest_Camp` tent, campfire (glowing), two chairs | 5.0 × 5.0 × 2.0 | 1,200
- [ ] `Mountain_Viewpoint` wooden deck with a railing, bench and coin telescope | 8.0 × 5.0 × 2.2 | 1,500

## 6. Beach and lake
- [ ] `Beach_SurfShack` wooden surf hut with boards and string lights | 5.0 × 4.0 × 3.5 | 2,500
- [ ] `Beach_Surfboards` rack with five boards | 2.5 × 0.8 × 2.2 | 500
- [ ] `Beach_Volleyball` net with two posts | 9.5 × 0.3 × 2.5 | 200
- [ ] `Lake_Pier` wooden jetty, joins end to end, V2 end piece with a lamp | 2.4 × 6.0 × 1.4 | 400
- [ ] `Lake_RowBoat` wooden rowing boat | 1.4 × 3.6 × 0.7 | 500

## 7. Tekko Yard (industrial district)
- [ ] `Tekko_Chimney` tall red and white chimney, two red lamps | 5.0 × 5.0 × 45.0 | 700
- [ ] `Tekko_Tank` round storage tank with stairs | 12.0 × 12.0 × 9.0 | 1,200
- [ ] `Tekko_PipeRack` pipes on a steel frame, joins end to end, free height 5.5 m for cars | 12.0 × 3.0 × 8.0 | 1,200
- [ ] `Tekko_ScrapPile` heap of scrap and old car bodies, V1, V2 | 7.0 × 6.0 × 3.5 | 1,500

**Not in this list, please leave out:** buildings for Ginmon, Midtown, Kita, Nishi and Tekko Yard (their plots need a layout from the map Claude first) and the colour shop (the design is still open).

## Prompt for the reference pictures
Replace the part in capitals with the text of the line:
> Model sheet for a 3D artist of one object: DESCRIPTION, SIZE. Show the same object identically in five views: large three-quarter front, straight front, side, back, top. White background, soft even light, no scene, no text, no logos, no real brands, no people. Simple clean shapes suitable for a low-poly game model. Modern Japanese setting, realistic colours, original design.
