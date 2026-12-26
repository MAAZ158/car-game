-- Roblox asset ids of the uploaded mesh cars (tools/CarSpecs.luau), written down here after each upload.
--   model = the FBX, uploaded as a Model
--   maps  = the image id of each paint map (upload the PNG as a Decal, then take its image/texture id):
--           Body_Overlay.png -> Body_Paint, Door_FL_Overlay.png -> Door_FL, Tailgate_Overlay.png -> Tailgate, ...
-- Example: Kurokami = { model = 123, maps = { Body_Paint = 456, Door_FL = 457, Door_FR = 458, Tailgate = 459 } },
return {
	KazeRS = { model = 104716460571977, maps = {
		Body_Paint = 105967459818393,
		Door_FL = 136647748764128,
		Door_FR = 74368890104806,
		Door_RL = 101607945403251,
		Door_RR = 93119398466002,
		Tailgate = 109157811552169,
	} },
	Shinobi = { model = 88292566801609, maps = {
		Body_Paint = 138991875653779,
		Door_FL = 74962941784552,
		Door_FR = 137335129393245,
		Tailgate = 132808920707455,
	} },
	Kuro = { model = 112994602118298, maps = {
		Body_Paint = 93786770217398,
		Door_FL = 121780700133263,
		Door_FR = 132853229953624,
		Tailgate = 106395671428221,
	} },
}
