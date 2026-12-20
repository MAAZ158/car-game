"""One command per prop (README.md).  python process_prop.py intake <Prop> | build <Prop> [--draft] [--watch]
intake:  _Inbox/<Prop>/ -> <Prop>/References/ (images <= 1600 px) and brief.txt.
build:   <Prop>/build.py (once per variant) -> checks -> previews -> export. Export/ is replaced only when every check passes and prop.json
         has "approved": true; the previews then go to Assets/Previews/<date>_<prop>/.
--draft: checks and check sheet into Build/, no export.   --watch: a Blender window shows each step and stays open on the finished prop."""
import sys, os, glob, json, shutil, subprocess, time, datetime
PIPE = os.path.dirname(os.path.abspath(__file__)); PROPS = os.path.dirname(PIPE); ASSETS = os.path.dirname(PROPS)
sys.path.insert(0, os.path.join(ASSETS, "Cars", "_Pipeline"))
from process_car import BLENDER, WATCH, watch, tell                    # the car factory's Blender path and --watch window
from PIL import Image, ImageDraw
IMG = (".jpg", ".jpeg", ".png", ".webp")

def blender(prop, script, *args, file=None, extra=(), log=None, show=("BUILT", "EXPORTED", "CHECK", "STOP", "RESULT")):
    """runs a pipeline script in Blender (background), prints its summary lines, stops on failure; like process_car.blender"""
    t = time.time(); log = os.path.join(prop, "Blender", (log or script)+".log"); os.makedirs(os.path.dirname(log), exist_ok=True); tell("%s: %s is running" % (os.path.basename(prop), script), wait=False)
    with open(log, "w", encoding="utf8") as f:
        r = subprocess.run([BLENDER, "-b"]+([file] if file else ["--factory-startup"])+["--python-exit-code", "1"]+[a for s in extra for a in ("--python", s)]+["--python", os.path.join(PIPE, script+".py"), "--", prop]+list(args), stdout=f, stderr=subprocess.STDOUT)
    out = open(log, encoding="utf8", errors="replace").read(); print("\n".join(l for l in out.splitlines() if l.startswith(show))); print("-- %s: %.0f s" % (script, time.time()-t), flush=True)
    if r.returncode: tell("%s: %s STOPPED, see the terminal" % (os.path.basename(prop), script)); sys.exit("STOP in %s\n%s\n(full log: %s)" % (script, "" if "RESULT" in out else "\n".join(out.splitlines()[-12:]), log))

def intake(name, prop):
    box = os.path.join(PROPS, "_Inbox", name); ref = os.path.join(prop, "References"); have = [f for f in glob.glob(os.path.join(glob.escape(ref), "*")) if f.lower().endswith(IMG)]
    new = sorted(f for f in glob.glob(os.path.join(glob.escape(box), "*")) if f.lower().endswith(IMG))
    if not new and not have: sys.exit("STOP: put the images and brief.txt into Assets/Props/_Inbox/%s/" % name)
    if not new: print("No images in the inbox; %d already in References/, continuing" % len(have))
    os.makedirs(ref, exist_ok=True)
    for i, f in enumerate(new, len(have)+1):
        im = Image.open(f).convert("RGB"); im.thumbnail((1600, 1600)); out = os.path.join(ref, "ref_%d_%s.jpg" % (i, os.path.splitext(os.path.basename(f))[0].lower().replace(" ", "_")))
        im.save(out, quality=88); os.remove(f); print("reference", os.path.basename(out), "%dx%d" % im.size)
    if os.path.exists(os.path.join(box, "brief.txt")): shutil.move(os.path.join(box, "brief.txt"), os.path.join(prop, "brief.txt")); print("brief.txt copied")
    if not os.path.exists(os.path.join(prop, "brief.txt")): sys.exit("STOP: brief.txt is missing (copy _Inbox/_TEMPLATE_brief.txt into the inbox folder)")
    if os.path.isdir(box) and not os.listdir(box): os.rmdir(box)

def sheet(views, ref, out, title):
    """front, side, top, back and the first reference side by side, labelled; <= 1600 px wide, JPEG"""
    tiles = [Image.open(v).convert("RGB") for v in views]; w, h = tiles[0].size
    if ref: r = Image.open(ref).convert("RGB"); r.thumbnail((2*w, h)); tiles.append(r)
    im = Image.new("RGB", (sum(t.width for t in tiles)+10*(len(tiles)+1), h+50), (40, 42, 46)); d = ImageDraw.Draw(im); d.text((10, 8), title, fill=(230, 230, 230)); x = 10
    for t, label in zip(tiles, ["front", "side", "top", "back", "reference"]): im.paste(t, (x, 40)); d.text((x+4, 44), label, fill=(255, 255, 0)); x += t.width+10
    im.thumbnail((1600, 1600)); im.save(out, quality=85)

def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("intake", "build") or os.path.basename(sys.argv[2]) != sys.argv[2] or sys.argv[2].startswith(("_", ".")): sys.exit(__doc__)
    mode, name = sys.argv[1:3]; prop = os.path.join(PROPS, name); os.makedirs(prop, exist_ok=True)
    if mode == "intake": return intake(name, prop)
    if not os.path.exists(os.path.join(prop, "prop.json")) or not os.path.exists(os.path.join(prop, "build.py")): sys.exit("STOP: %s needs prop.json and build.py (run /prop plan first)" % name)
    P = json.load(open(os.path.join(prop, "prop.json"), encoding="utf8")); draft = "--draft" in sys.argv; n = P.get("variants", 1)
    if not draft and not P.get("approved"): sys.exit("STOP: prop.json is not approved; run with --draft, or /prop build to approve")
    build = os.path.join(prop, "Build"); shutil.rmtree(build, ignore_errors=True); os.makedirs(build); shots = os.path.join(build, "shots")
    "--watch" in sys.argv and watch(prop); low = name.lower(); refs = sorted(f for f in glob.glob(os.path.join(glob.escape(prop), "References", "*")) if f.lower().endswith(IMG))
    for v in range(1, n+1):
        sfx = "_V%d" % v if n > 1 else ""; blend = os.path.join(prop, "Blender", name+sfx+".blend")
        blender(prop, "lib", str(v), extra=[os.path.join(prop, "build.py")], log="build"+sfx); tell("%s%s built" % (name, sfx), blend)
        if not draft: blender(prop, "export", str(v), file=blend, log="export"+sfx)
        blender(prop, "checks", str(v), file=blend, log="checks"+sfx)
        blender(prop, "previews", shots, low+sfx.lower(), file=blend, log="previews"+sfx)
        if P.get("lod_triangles") and not draft:                       # build.py again with LOD = True: its own cheap version, checked against lod_triangles
            lod = blend.replace(".blend", "_LOD.blend"); blender(prop, "lib", str(v), "lod", extra=[os.path.join(prop, "build.py")], log="build_lod"+sfx)
            blender(prop, "export", str(v), "lod", file=lod, log="export_lod"+sfx); blender(prop, "checks", str(v), "lod", file=lod, log="checks_lod"+sfx)
    heroes = [os.path.join(shots, low+("_v%d" % v if n > 1 else "")+"_hero.jpg") for v in range(1, n+1)]; tag = low+("_v1" if n > 1 else "")
    sheet([os.path.join(shots, "%s_%s.png" % (tag, k)) for k in ("front", "side", "top", "back")], refs[0] if refs else None, os.path.join(build, low+"_sheet.jpg"), "%s  %s  %s" % (name, "draft" if draft else "build", datetime.date.today()))
    shutil.copy(heroes[0], os.path.join(build, low+"_hero.jpg"))
    if n > 1:
        h = [Image.open(f) for f in heroes]; im = Image.new("RGB", (sum(i.width for i in h), h[0].height))
        for i, x in enumerate(h): im.paste(x, (sum(y.width for y in h[:i]), 0))
        im.thumbnail((1600, 1600)); im.save(os.path.join(build, low+"_variants.jpg"), quality=85)
    previews = [os.path.join(build, low+s) for s in ("_hero.jpg", "_sheet.jpg")+(("_variants.jpg",) if n > 1 else ())]
    shutil.rmtree(shots)
    if draft: return print("Draft: check sheet", os.path.join(build, low+"_sheet.jpg"), "\nNothing exported.")
    ex = os.path.join(prop, "Export"); shutil.rmtree(ex, ignore_errors=True); os.makedirs(ex)
    for f in os.listdir(build):
        if f not in [os.path.basename(p) for p in previews]: shutil.copy(os.path.join(build, f), ex)
    out = os.path.join(ASSETS, "Previews", "%s_%s" % (datetime.date.today(), low.replace("_", "-"))); os.makedirs(out, exist_ok=True)
    for f in previews: shutil.copy(f, out)
    tell("%s finished" % name, os.path.join(prop, "Blender", name+("_V1" if n > 1 else "")+".blend")); print("Export:", ex, "\nPreviews:", out)

if __name__ == "__main__": main()
