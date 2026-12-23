"""One command per car (README.md).  python process_car.py propose <Car> [--doors 2] [--tail-colour brown-orange|smoked] [--glass-hatch] [--engine-cover] [--mirror-lines] | build <Car> [--check] [preview names]          both: [--watch]
propose: unzips the car from _Inbox, finds seams, badges and lamps, writes car.json ("approved": false) and the check sheet. Cuts nothing.
         --doors 2: one long door a side, its back edge may curve; --tail-colour: taillights that are not red; --glass-hatch: the rear window opens with the lid, whatever the lines behind it say; --engine-cover: only a black panel on the rear deck opens (mid-engine);
         --mirror-lines: the right side takes the window and door lines of the left side (its own are badly drawn).
build:   needs "approved": true. Cuts, reduces, bakes, exports, checks; Export/ and the previews only change when every check passes.
--check: builds and compares with the current Export/ instead of replacing it (only for a finished car that is itself rebuilt).
--watch: opens a Blender window that shows the car after every step and stays open at the end. The result is the same without it."""
import sys, os, glob, json, shutil, subprocess, time, zipfile, datetime, tempfile
PIPE = os.path.dirname(os.path.abspath(__file__)); CARS = os.path.dirname(PIPE); BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
WATCH = {}                                                             # --watch: the open window
def tell(text, blend=None, wait=True):
    """tells the window what to show and, with wait, gives the eye a second on it; a closed window is no problem"""
    if not WATCH or WATCH["window"].poll() is not None: return
    WATCH["n"] += 1; f = WATCH["file"]; json.dump({"n": WATCH["n"], "text": text, "blend": blend}, open(f, "w", encoding="utf8")); end = time.time()+60
    while wait and time.time() < end and WATCH["window"].poll() is None:
        if os.path.exists(f+".seen") and open(f+".seen").read() == str(WATCH["n"]): time.sleep(1); break
        time.sleep(.1)
def watch(car):
    f = os.path.join(tempfile.mkdtemp(prefix="car_watch_"), "status.json"); off = subprocess.DEVNULL
    WATCH.update(n=0, file=f, window=subprocess.Popen([BLENDER, "--factory-startup", "--python", os.path.join(PIPE, "watch.py"), "--", car, f], stdin=off, stdout=off, stderr=off, creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)))
def blender(script, car, *args, file=None, show=("RAW", "LP", "TOTAL", "EXPORTED", "CHECK", "RESULT", "LIBRARY", "SEAM", "STOP")):
    t = time.time(); log = os.path.join(car, "Blender", script+".log") if car else os.path.join(PIPE, script+".log"); name = os.path.basename(car or ""); tell("%s: %s is running" % (name, script), wait=False)
    with open(log, "w", encoding="utf8") as f:
        r = subprocess.run([BLENDER, "-b"]+([file] if file else ["--factory-startup"])+["--python-exit-code", "1", "--python", os.path.join(PIPE, script+".py"), "--", car or ""]+list(args), stdout=f, stderr=subprocess.STDOUT)
    out = open(log, encoding="utf8", errors="replace").read()
    if script not in ("split", "lowpoly"): print("\n".join(l for l in out.splitlines() if l.startswith(show)))
    print("-- %s: %.0f s" % (script, time.time()-t), flush=True)
    if car: tell("%s: %s %s" % (name, script, "STOPPED, see the terminal" if r.returncode else "done"), None if r.returncode else os.path.join(car, "Blender", "%s_%s.blend" % (name, {"raw": "raw", "propose": "raw", "split": "split"}.get(script, "export"))))
    if r.returncode: sys.exit("STOP in %s.py\n%s\n(full log: %s)" % (script, "" if "RESULT" in out else "\n".join(out.splitlines()[-12:]), log))
def unzip(name, car):
    src = os.path.join(car, "Source")
    if glob.glob(os.path.join(glob.escape(src), "**", "*_texture.fbx"), recursive=True): return print("Source/ is already there")
    zips = glob.glob(os.path.join(CARS, "_Inbox", "*.zip")); z = [f for f in zips if os.path.basename(f).lower() == name.lower()+".zip"] or zips
    if len(z) != 1: sys.exit("STOP: put one Meshy zip in Assets/Cars/_Inbox/ (or name it %s.zip); found %d" % (name, len(z)))
    os.makedirs(src, exist_ok=True); zipfile.ZipFile(z[0]).extractall(src); shutil.move(z[0], src); print("unzipped", os.path.basename(z[0]), "-> Source/")
def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("propose", "build") or os.path.basename(sys.argv[2]) != sys.argv[2] or sys.argv[2].startswith(("_", ".")): sys.exit(__doc__)
    mode, name = sys.argv[1:3]; car = os.path.join(CARS, name); cfg = os.path.join(car, "car.json"); B = lambda s: os.path.join(car, "Blender", name+"_"+s+".blend"); date = datetime.date.today().isoformat(); PREV = os.path.join(os.path.dirname(CARS), "Previews")
    if mode == "propose":
        if os.path.exists(cfg) and json.load(open(cfg, encoding="utf8")).get("approved") and "--again" not in sys.argv: sys.exit("STOP: %s is already approved; propose would replace its car.json (add --again to write car.proposed.json next to it)" % name)
        os.makedirs(os.path.join(car, "Blender"), exist_ok=True); unzip(name, car); "--watch" in sys.argv and watch(car); sheet = os.path.join(PREV, date+"_"+name.lower().replace("_", "-")+"-seams"); blender("raw", car); blender("propose", car, sheet, *[a for a in sys.argv[3:] if a not in ("--again", "--watch")], file=B("raw")); return print("Check sheet:", sheet, "\nNothing is cut yet. Correct car.json if needed, then set \"approved\": true and run build.")
    if not os.path.exists(cfg) or not json.load(open(cfg, encoding="utf8")).get("approved"): sys.exit("STOP: run propose first and approve its check sheet (\"approved\": true in car.json)")
    check = "--check" in sys.argv; os.makedirs(os.path.join(car, "Blender"), exist_ok=True); "--watch" in sys.argv and watch(car)
    lib = [os.path.join(PIPE, "library"+e) for e in (".blend", ".py")]
    if not os.path.exists(lib[0]) or os.path.getmtime(lib[0]) < os.path.getmtime(lib[1]): blender("library", None)      # missing, or older than its script (new rim styles)
    blender("raw", car); blender("split", car, file=B("raw")); blender("lowpoly", car, file=B("split"))
    tex = glob.glob(os.path.join(glob.escape(car), "Source", "**", "*_texture.png"), recursive=True)[0]; subprocess.run(["node", os.path.join(PIPE, "keep_xmp.js"), tex]+glob.glob(os.path.join(glob.escape(car), "Textures", "*.png")), check=True, stdout=subprocess.DEVNULL)
    blender("export", car, file=B("export")); blender("checks", car, *["compare"]*check, file=B("export"))
    if check: return print("Export/ left as it was")
    out = os.path.join(PREV, date+"_"+name.lower().replace("_", "-")); blender("previews", car, out, *[a for a in sys.argv[3:] if not a.startswith("--")], file=B("export"))
    ex = os.path.join(car, "Export"); os.makedirs(ex, exist_ok=True)
    for f in os.listdir(os.path.join(car, "Build")): shutil.copy(os.path.join(car, "Build", f), ex)
    blender("preview_file", car, B("preview"), file=B("export"))          # last: it cannot hold up the export
    print("Export:", ex, "\nPreviews:", out)
if __name__ == "__main__": main()
