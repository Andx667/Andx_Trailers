"""Take the pictures of the running game for the Game Master, the Workbench launcher, the guide and the Workshop page.
Before: a Workbench with this addon and a mod that brings the truck (an empty addon of your own that depends on both, its profile in REFORGER_PROFILE), no other Workbench, a World Editor window as wide as possible, at least 1400 pixels. Then: tool open worlds/GameMaster/GM_Arland.ent, tool play.
Run: python model/game_pictures.py [previews] [thumbnail] [behind] [details] [canvas] [pump] [generator] [water] [kitchen]      without names: all.
After previews: tools/build_addon.py and import .edds. In every picture with a truck the trailer stands straight behind it"""
import math
import re
import sys
import time
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import workbench as wb

FOLDER = "Prefabs/Vehicles/Wheeled/Trailers/"
TRAILERS = ["Trailer_1_5t_Flatbed", "Trailer_1_5t_FuelPump", "Trailer_1_5t_Generator", "Trailer_1_5t_Water", "Trailer_FieldKitchen"]
TRUCK, PIN = "Prefabs/Vehicles/Wheeled/Unimog/Unimog_Flatbed_Troops.et", 6.015      # LKW 2t mil, distance of the two origins when coupled
X, Z, YAW = 2960, 1640, 200
DOCS, SHOP = wb.ROOT.parent / "docs/images", wb.ROOT.parent / "workshop"


def t(cmd, arg="", wait=0.0):
    r = wb.tool(cmd, arg, 60)
    time.sleep(wait)
    return r


def spawn(prefab, x, z):
    for _ in range(30):      # right after "tool play" the world is still loading
        r = t("spawn", f"{prefab} {x:.3f} {z:.3f} {YAW} keep", 0.5)
        if "spawned" in r:
            return
        time.sleep(1)
    sys.exit(f"{prefab}: {r}")


def trailer(name, supplies=0):
    t("clear", "", 0.5); spawn(f"{FOLDER}{name}.et", X, Z)
    t("time", "14"); t("weather", "Clear"); t("gm", "Trailer", 6)
    if supplies:
        t("supplies", "on", 1); t("supplies", str(supplies), 1)
    t("rest", "park", 2)


def act(name):
    line = next(x for x in t("actions").splitlines() if f"'{name}" in x and "allowed true" in x)
    t("act", line.split()[0], 3)


def train(name, supplies=0):
    """Truck and trailer coupled, in one line"""
    trailer(name, supplies)
    a = math.radians(YAW); far = PIN + 0.25
    spawn(TRUCK, X + math.sin(a) * far, Z + math.cos(a) * far); time.sleep(3)
    t("pick", f"{X} {Z}"); t("user", "-1.4 0 2.6", 1); act("Couple trailer"); t("user", "-14 0 -25", 4)


def grab(name):
    file = wb.PROFILE / "profile" / f"tr_{name}.png"
    file.unlink(missing_ok=True)
    t("shot", file.stem)
    size, end = -1, time.time() + 30
    while time.time() < end:
        time.sleep(0.5)
        now = file.stat().st_size if file.exists() else -1
        if now > 0 and now == size:
            break
        size = now
    return Image.open(file).convert("RGB")


def cut(a, w, h):
    k = min(a.width / w, a.height / h)
    x, y = int((a.width - w * k) / 2), int((a.height - h * k) / 2)
    return a.crop((x, y, x + int(w * k), y + int(h * k))).resize((w, h), Image.LANCZOS)


def shot(name, cam, w, h):
    """cam: x y z  tx ty tz  height of the picture in degrees; cut to w x h from the middle, the same in a window of any shape"""
    *place, angle = cam.split()
    a = grab(name)
    part = min(1, a.width * h / (w * a.height))
    angle = math.degrees(2 * math.atan(math.tan(math.radians(float(angle) / 2)) / part))
    for wait in (3, 0.3):      # the first picture still shows coarse models
        t("cam", " ".join(place) + f" {angle:.2f}", wait); a = grab(name)
    return cut(a, w, h)


def save(a, path, w, h):
    path.parent.mkdir(parents=True, exist_ok=True)
    cut(a, w, h).save(path, quality=88, optimize=True, progressive=True)


def guide(name, cam, number=None):
    """Guide 1400 x 875; with a number also for the Workshop page"""
    save(shot(name, cam, 1400, 875), DOCS / f"{name}.jpg", 1400, 875)
    if number:
        save(shot(name, cam, 1920, 1080), SHOP / f"{number}_{name.replace('-', '_')}.jpg", 1920, 1080)


LOOK = "4.6 2.2 5.6 0 .95 .5 32"


def previews():
    folder = wb.ROOT / "UI/Textures/EditorPreviews/Trailers"; folder.mkdir(parents=True, exist_ok=True)
    for name in TRAILERS:
        trailer(name, 400 if "Flatbed" in name else 0)
        shot(name, LOOK, 800, 600).save(folder / f"{name}.tif", compression="tiff_lzw")


SIDE = "9.2 3.3 9.6 0 1.1 3.5 41.4"


def thumbnail():
    trailer(TRAILERS[0], 400)
    shot("thumbnail", "4.6 2.2 5.6 0 .95 .9 44", 512, 512).save(wb.ROOT / "thumbnail.png", optimize=True)


def behind():
    train(TRAILERS[0], 400)
    guide("flatbed", SIDE, "01")
    a = shot("hero", SIDE, 1920, 1080); save(a, SHOP / "preview.jpg", 1920, 1080); save(a, DOCS / "hero.jpg", 1800, 1012)
    guide("supplies", "4.2 2.9 -4.6 0 1.4 0 36", "02")


def details():
    trailer(TRAILERS[0]); guide("drawbar", "-2.7 1.6 3.9 0 .75 1.6 36")
    t("user", "0 0 -3.5", 1); act("Open tailgate")
    for x in (-3, 3):
        t("user", f"{x} 0 0", 1); act("Open side board")
    t("user", "-14 0 -25", 1); guide("boards", "4.2 2.9 -4.6 0 1 0 36", "03")


def canvas():
    train(TRAILERS[0]); t("gm", "Trailer", 3); t("canvas", "2", 1); guide("canvas", SIDE, "04")
    trailer(TRAILERS[0], 200); t("canvas", "2", 1); t("user", "0 0 -3.5", 1); act("Roll up canvas flap"); act("Open tailgate")
    t("user", "-14 0 -25", 1); guide("canvas-rear", "3.6 2.3 -5.4 0 1.5 0 34", "05")


def pump():
    train(TRAILERS[1]); guide("pump", SIDE, "06")
    trailer(TRAILERS[1])
    for flap, place in (("left", "-2 0 0"), ("right", "2 0 0"), ("front", "0.9 0 1.9"), ("rear", "0 0 -2.4")):
        t("user", place, 1); act(f"Open {flap} flap")
    t("user", "-14 0 -25", 1); guide("pump-open", "-4.0 2.1 3.4 0 1.7 0 42", "07"); guide("pump-engine", "2.9 2.2 -3.4 0 1.75 -.3 42")


def generator():
    train(TRAILERS[2]); guide("generator", SIDE, "08")
    trailer(TRAILERS[2])
    for leaf, place in (("left flap", "-1.9 0 0"), ("right flap", "1.9 0 0"), ("left door", "-0.6 0 -2.6"), ("right door", "0.6 0 -2.6")):
        t("user", place, 1); act(f"Open {leaf}")
    t("user", "-14 0 -25", 1); guide("generator-engine", "3.4 2.3 1.6 0 1.75 -.2 42", "09"); guide("generator-panel", "1.0 2.1 -4.4 0 1.65 -.8 40")


def water():
    train(TRAILERS[3]); guide("water", SIDE, "10")
    trailer(TRAILERS[3])
    for leaf, place in (("left door", "-0.6 0 -2.6"), ("right door", "0.6 0 -2.6"), ("dome lid", "-1.7 0 0")):
        t("user", place, 1); act(f"Open {leaf}")
    t("user", "-14 0 -25", 1); guide("water-open", "-1.02 2.0 -4.3 .15 1.55 0 44", "11"); guide("water-lid", "-3.2 2.9 2.7 0 1.75 0 40")


def kitchen():
    train(TRAILERS[4]); guide("kitchen", SIDE, "12")
    trailer(TRAILERS[4])
    t("user", "1.7 0 0", 1); act("Open right side"); t("user", "-14 0 -25", 4); guide("kitchen-one-side", "4.4 1.9 -5.2 0 1.4 0 44", "14")
    t("user", "0 0 -1.8", 1); act("Open both sides"); t("user", "-14 0 -25", 4); guide("kitchen-open", "-5.2 1.9 4.9 0 1.4 0 44", "13")
    for leaf, place in (("rear left lid", "-0.5 0 -1.7"), ("rear right lid", "0.5 0 -1.7"), ("left oven", "-0.5 0 -1.8"), ("right oven", "0.5 0 -1.8")):
        t("user", place, 1); act(f"Open {leaf}")
    t("user", "-14 0 -25", 2); guide("kitchen-lids", "1.3 1.95 -3.1 0 1.05 0 50")


ALL = (previews, thumbnail, behind, details, canvas, pump, generator, water, kitchen)
if __name__ == "__main__":
    for f in ALL:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            f()
