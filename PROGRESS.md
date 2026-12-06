# Progress Log

## 2026-12-06 — Phase 0 retest — PASSED

- Studio API access turned on. Log: `[ProfileStore]: Roblox API services available - data will be saved`.
- Start: Cash = 1000 → set to 1234 via `DataService.AddCash` → stopped playtest → started again → loaded Cash = 1234. No errors in logs.
- Test data reset back to 1000 afterwards.
- Project pushed to GitHub so a second developer can work on it.
- **Next step:** Phase 1 (city greybox + driving).

## 2026-12-06 — Phase 0 (Foundations) — FAILED (blocked: Studio API access off)

**Built**
- Rojo 7.7.1 pinned in `rokit.toml`; `default.project.json` maps `src/server` → ServerScriptService, `src/packages` → ServerScriptService.Packages, `src/shared` → ReplicatedStorage.Shared, `src/client` → StarterPlayerScripts (all with `$ignoreUnknownInstances`, so Rojo won't delete place content it doesn't manage).
- `src/shared/Config.luau` — design doc §15 values.
- `src/shared/CarCatalog.luau` — 6 fictional placeholder cars (3 beginner Stock: BoltMini, PacerHatch, RookWagon; VantaCoupe Street; KestrelGT Sport; NyxSpectre Super).
- `src/packages/ProfileStore.luau` — MadStudioRoblox/ProfileStore @ 45c9847.
- `src/server/Services/DataService.luau` — ProfileStore session per player (store `PlayerData_v1`, §16 schema template), kick on load failure, `GetData`, `AddCash`, Cash in leaderstats.
- `src/server/Main.server.luau` — service loader (Init all, then Start all).
- `.gitignore`, `git init`, design doc copied in.

**Studio changes**
- Deleted leftover `ReplicatedStorage.Shared` ModuleScript (source: `return {}`) — it shadowed the Shared folder and broke requires.
- Deleted leftover `ServerScriptService.Server` Script (source: `print("[car game] server synced via Rojo")`).

**Test results**
- `rojo build` — OK.
- Playtest: player starts with Cash = 1000 (leaderstats and profile data) — OK.
- Save/rejoin test — NOT RUN. Log: `StudioAccessToApisNotAllowed ... [ProfileStore]: Roblox API services unavailable - data will not be saved`. ProfileStore fell back to mock data.

**Bugs fixed**
- ProfileStore first download (PowerShell redirect) added a UTF-8 BOM → parse error U+FEFF. Re-downloaded via bash; all source files verified BOM-free.

**Known / open**
- Leftover `StarterPlayer.StarterPlayerScripts.Client` LocalScript (prints "[car game] client synced via Rojo") still in the place; not deleted (not approved yet).
- Repeated warning `rbxassetid://203785492 ... Asset type does not match` comes from something already in the place, not from our code.

**Next step**
- Turn on Game Settings → Security → Enable Studio Access to API Services (place must be published), then rerun: start → Cash 1000 → set 1234 → stop → start → Cash 1234. Then Phase 1.
