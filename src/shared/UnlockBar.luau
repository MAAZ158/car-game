-- Unlock bar minigame maths (design doc section 6), shared so the client draws exactly what the server checks.
-- The marker starts at 0 and bounces across the bar (0..1) at `speed` bar widths per second. The server picks one
-- target zone centre per hit (zones[1..hitsNeeded]); a press at time t (seconds since the bar started) is a hit when
-- the marker is inside the zone for the current progress. A miss resets progress to 0 (back to zones[1]).
local UnlockBar = {}

function UnlockBar.MarkerAt(t: number, speed: number): number
	local x = (t * speed) % 2
	return if x > 1 then 2 - x else x
end

function UnlockBar.IsHit(t: number, speed: number, centre: number, width: number): boolean
	return math.abs(UnlockBar.MarkerAt(t, speed) - centre) <= width / 2
end

-- Random zone centres, each fully inside the bar.
function UnlockBar.NewZones(count: number, width: number, rng: Random?): { number }
	rng = rng or Random.new()
	local zones = {}
	for i = 1, count do
		zones[i] = (rng :: Random):NextNumber(width / 2, 1 - width / 2)
	end
	return zones
end

-- Replays presses (times in seconds since start). Returns ok, reason.
-- ok only if: times rise by at least minGap, the count is within maxPresses, the last press is no later than
-- `elapsed` (the server's own time since start, plus allowance), and the replay ends with hitsNeeded hits in a row.
function UnlockBar.Check(presses: { number }, zones: { number }, width: number, speed: number, hitsNeeded: number,
	minGap: number, maxPresses: number, elapsed: number): (boolean, string)
	if #presses == 0 or #presses > maxPresses then
		return false, "press count"
	end
	local progress, last = 0, -math.huge
	for _, t in presses do
		if typeof(t) ~= "number" or t ~= t or t < 0 or t - last < minGap or t > elapsed then
			return false, "timing"
		end
		last = t
		if UnlockBar.IsHit(t, speed, zones[progress + 1], width) then
			progress += 1
			if progress >= hitsNeeded then
				return true, "ok"
			end
		else
			progress = 0
		end
	end
	return false, "not enough hits"
end

return UnlockBar
