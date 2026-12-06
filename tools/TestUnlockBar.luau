--!nocheck
-- Self-check for src/shared/UnlockBar.luau. Run in a playtest: require a clone of ServerStorage.Tools.TestUnlockBar.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UnlockBar = require(ReplicatedStorage.Shared.UnlockBar)

local S, W, N, GAP, MAX = 1.0, 0.1, 3, 0.25, 20

-- 1. Marker bounces: 0 -> 1 in 1 s, back to 0 at 2 s.
assert(UnlockBar.MarkerAt(0, S) == 0 and math.abs(UnlockBar.MarkerAt(0.5, S) - 0.5) < 1e-9)
assert(math.abs(UnlockBar.MarkerAt(1.25, S) - 0.75) < 1e-9 and math.abs(UnlockBar.MarkerAt(2, S)) < 1e-9)

-- 2. Zones stay inside the bar.
for _, c in UnlockBar.NewZones(200, 0.25, Random.new(1)) do
	assert(c >= 0.125 and c <= 0.875, "zone outside bar")
end

-- Press times when the marker is exactly at each zone centre (on its way up, one bounce cycle = 2 s apart).
local zones = { 0.3, 0.6, 0.9 }
local good = { 0.3, 2.6, 4.9 }

-- 3. Three hits in a row pass.
local ok, why = UnlockBar.Check(good, zones, W, S, N, GAP, MAX, 10)
assert(ok, why)

-- 4. A miss resets progress: miss, then three hits (zones restart at zones[1]) passes; hit, miss, hit, hit fails.
assert(UnlockBar.Check({ 0.1, 2.3, 4.6, 6.9 }, zones, W, S, N, GAP, MAX, 10))
assert(not UnlockBar.Check({ 0.3, 1.0, 2.6, 4.9 }, zones, W, S, N, GAP, MAX, 10), "miss did not reset")

-- 5. Timing checks: presses faster than MinPressGap, later than the server's elapsed time, too many, or none.
assert(not UnlockBar.Check({ 0.3, 0.4, 4.9 }, zones, W, S, N, GAP, MAX, 10), "too fast accepted")
assert(not UnlockBar.Check(good, zones, W, S, N, GAP, MAX, 4.0), "press after server time accepted")
local many = {}
for i = 1, 21 do many[i] = i * 0.3 end
assert(not UnlockBar.Check(many, zones, W, S, N, GAP, MAX, 100), "too many presses accepted")
assert(not UnlockBar.Check({}, zones, W, S, N, GAP, MAX, 10))
assert(not UnlockBar.Check({ 0.3, "x", 4.9 }, zones, W, S, N, GAP, MAX, 10), "non-number accepted")

-- 6. Zone edge: inside by a hair hits, outside by a hair misses.
assert(UnlockBar.IsHit(0.3 + W / 2 - 1e-6, S, 0.3, W) and not UnlockBar.IsHit(0.3 + W / 2 + 1e-3, S, 0.3, W))

return "UnlockBar: all checks passed"
