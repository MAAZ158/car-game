# Car Game (Roblox)

Code lives in `src/` and syncs into Roblox Studio with [Rojo](https://rojo.space). Read `Car_Game_Design_Doc.md` (rules), `Car_Game_Phase_Plan.md` (build order) and `PROGRESS.md` (what's done) first.

## Setup
1. Install [Rokit](https://github.com/rojo-rbx/rokit), then in this folder run `rokit install` (installs the pinned Rojo).
2. `rojo plugin install`, then open the place in Studio (you need edit access to the Roblox experience).
3. `rojo serve`, then in Studio: Plugins → Rojo → Connect.
4. For saving to work in playtests: Game Settings → Security → Enable Studio Access to API Services.

## Layout
- `src/server` → ServerScriptService (`Main.server.luau`, `Services/`)
- `src/packages` → ServerScriptService.Packages (ProfileStore)
- `src/shared` → ReplicatedStorage.Shared (`Config`, `CarCatalog`)
- `src/client` → StarterPlayer.StarterPlayerScripts

All tunable numbers go in `src/shared/Config.luau`. Server decides money, ownership and timers. Add a `PROGRESS.md` entry after each session.
