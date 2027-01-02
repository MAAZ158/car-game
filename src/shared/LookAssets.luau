-- Uploaded pictures for the look of the cars (made from Assets/Look/*.png). Empty = that effect is off.
return {
	PaintRough = "rbxassetid://95065852687454", -- Paint_Rough.png: how smooth the paint is (dark = smooth)
	PaintFlake = "rbxassetid://105725696097055", -- Paint_Flake.png: normal map, tiny tilted metal flakes
	PaintMetal = "rbxassetid://91529788465824", -- Paint_Metal.png: how much metal is in the paint, one grey (empty = plain paint)
	CarShadow = "rbxassetid://87262582072445", -- Car_Shadow.png: soft dark shape under a car
	TyreSmoke = "rbxassetid://98413820224390", -- Tyre_Smoke.png: 4 x 4 pictures of one puff (empty = Roblox's own smoke)
	SkidMark = "rbxassetid://98131433493831", -- Skid_Mark.png: rubber on the road (empty = plain dark strip)
	RimBlur = "rbxassetid://99031692616581", -- Rim_Blur.png: a rim at speed, tinted in the rim's colour
	SpeedStreaks = "rbxassetid://133705017446645", -- Speed_Streaks.png: streaks at the screen edges
	Metal = "rbxassetid://120194797724362", -- Metal.png: plain white, "this surface is metal" (rims, chrome, brake discs; empty = a plain sky shine)
	LightShaft = "rbxassetid://127814880513654", -- Light_Shaft.png: soft edges for the headlight beams (empty = no beams)
	Glow = "rbxassetid://94880362443536", -- Glow.png: soft round light for lit headlamps and boost flames (empty = none)
	NightSkySide = "rbxassetid://136092403256819", -- Sky_Side.png, all four sides; Sky_Up.png; Sky_Down.png: the night sky that paint mirrors (empty = Roblox's)
	NightSkySide2 = "", -- midnight sky: left and right; NightSkySide is then front and back (empty = the same all round)
	NightSkyUp = "rbxassetid://114250366869552",
	NightSkyDown = "rbxassetid://96956736562682",
	DaySkySide = "", -- day sky, front and back; DaySkySide2 left and right (all four filled, or the place's own day sky stays)
	DaySkySide2 = "",
	DaySkyUp = "",
	DaySkyDown = "",
	Spark = "rbxassetid://92629946588996", -- Spark.png: one short bright streak (empty = the round glow)
	ImpactColor = "rbxassetid://84531342662016", -- Impact_Color / _Normal / _Rough.png: broken surface where a car hit a wall (empty = no mark)
	ImpactNormal = "rbxassetid://102945319601518",
	ImpactRough = "rbxassetid://73439291044804",
	-- Rain (WeatherController), all from Assets/Look/Rain. The wet road pictures are not here: they sit in the MaterialVariants (tools/MakeWetRoads.luau)
	RainDrop = "", -- Rain_Drop.png: one streak
	RainGroup = "", -- Rain_Group.png: a group of streaks, for further away (empty = no rain at all)
	RainSplash = "", -- Rain_Splash.png: 4 x 4 pictures of one splash
	RainRing = "", -- Rain_Ring.png: ripple
	RainShine = "", -- Rain_Shine.png: reflection of a lamp in the wet road (empty = LightShaft, soft but without ripples)
	RainSkySide = "", -- Rain_Sky_Side.png, all four sides; Rain_Sky_Up.png (empty = the sky stays clear)
	RainSkyUp = "",
	RainSound = "", -- a loop of steady rain (empty = silent)
	Petal = "", -- Petal.png: one cherry petal, for the few in the air everywhere (empty = none)
}
