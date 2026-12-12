-- One menu at a time (PHASE8_PLAN.md §A): opening a menu closes the one already open. Garage, Contracts, the Buy
-- panel, the big map and SORA all register here; SpawnAlertController hides its banners while any is open.
local Menus = {}

local current: string? = nil
local closer: (() -> ())? = nil

-- closeFn closes the menu's UI (without calling Menus.Close itself is fine too).
function Menus.Open(name: string, closeFn: () -> ())
	if current ~= name and closer then
		local previous = closer
		current, closer = nil, nil
		previous()
	end
	current, closer = name, closeFn
end

function Menus.Close(name: string)
	if current == name then
		current, closer = nil, nil
	end
end

-- Closes the named menu if it's the open one (SORA when the bid panel pops up).
function Menus.Dismiss(name: string)
	if current == name and closer then
		local fn = closer
		current, closer = nil, nil
		fn()
	end
end

function Menus.Current(): string?
	return current
end

return Menus
