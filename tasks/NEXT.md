Task: driving-4
Branch: driving (exists on origin)
Status: OWNER (the owner does this one on his own laptop; on any other PC there is no new task)

# Cars must stop "ragdolling", and slide less after a drift

The owner drove `driving-3`: the drift is "really better than before", he is "really happy", so keep it. Two things are left: after releasing Shift the car goes on in that direction for a bit, and "ragdolling is a huge problem" (the car tumbles, floats and rolls over). Fixes are on `origin/driving-stable` (made from `driving-drift`), compiled and simulated, never run in Studio. Top entry of `PROGRESS.md` says what changed.

## Steps
1. Commit and push what you have on `driving` (your LeaderboardService fix, the merge, anything tuned with the owner). Then merge `origin/driving-stable` into `driving`. Numbers he tuned himself win over mine, except the `Exit*` ones.
2. Same setup as last time: the local `.rbxl` copy, Rojo, never publish. Rejoin Play after the merge; cars get the new `CarBumper` part when they spawn.
3. Playtest, real keys, Kaze RS and Shiden:

| Test | Target |
|---|---|
| Release Shift at 100 and top speed, W held | Slip under 5 degrees within 0.45 s, no wobble, speed at least 90 % |
| Into a guard rail at 60, 100 and top speed, at 20, 45 and 90 degrees | Never over it, never on its roof; at 20 degrees it slides along |
| Same against a building wall | Same |
| Over a kerb at 30 and 80, onto a pavement and back | Not stopped by the kerb, all wheels down within 1 s |
| Off a drop of about 15 and 40 studs at 100 | Comes down without floating, lands on its wheels, no bounce higher than 3 |
| 13 % slope: up, down, along, drifting | Drives as before, the uprighting doesn't pull at the car |
| Drift and steering on level road | Same numbers as in `driving-3` |
| R on a car lying on its roof at a standstill | Still works |
| Through a dealership's garage and a tunnel | No sticking |

4. Two cars (Studio's local server, 2 players): head-on, T-bone and rear-end at 60 and top speed. Nobody ends on the roof, nobody rises more than 3. If the laptop can't run it, say so.
5. Missed: tune only `Config.Stability`, `BumperLift` (1.3 to 1.9), `ExitTurn`, `ExitForce`; at most 3 rounds. Fix plain bugs.
6. Then the owner drives and tunes with you. Afterwards the tests `driving-3` left open: drift at 100, slope and crest, handling without Shift, rams in a chase.

## Limits
No car stats, no map, no publishing. Before the owner drives, stop after 30 minutes with what you have.

## Report
The table with numbers, what you changed; log in `PROGRESS.md`, commit with `[task driving-4]`, push `driving`.
