"""Makes site/data.json: every episode with its words and sources, and a museum object for every day of the year.
   python tools/site.py"""
import glob, json, os, random, re, sys, tempfile
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, ROOT); os.environ.update(SHOW_SILENT="1", SHOW_HOME=tempfile.mkdtemp())
from show import script, program, research as R
# the year each story sits at, for the dig. Minus means BC
YEAR = {"artifact-antikythera": -100, "myth-flat-earth": 1250, "before-faraday": 1812, "butterfly-nutmeg": 1667, "butterfly-tambora": 1815, "deaths-aeschylus": -456, "deaths-tycho": 1601, "documentary-silk-roads": -130, "engineering-bridge": 1450, "engineering-pantheon": 126, "everyday-fork": 1004, "everyday-pencil": 1564, "feature-endurance": 1915, "feature-hatshepsut": -1470, "first-ea-nasir": -1750, "first-enheduanna": -2280, "heroes-anning": 1811, "heroes-semmelweis": 1847, "heroes-smalls": 1862, "lost-cahokia": 1100, "lost-indus": -2500, "meanwhile-1150": 1150, "mistakes-emu": 1932, "mistakes-vasa": 1628, "mystery-roanoke": 1590, "mystery-voynich": 1420, "myth-cake": 1789, "myth-napoleon": 1805, "myth-viking-helmets": 900, "next-titanic": 1912, "risefall-inca": 1500, "sixty-mansa-musa": 1324, "sixty-moon": 1969, "sixty-printing": 1450, "unsolved-alexander": -323, "unsolved-flannan": 1900}
E = []
for f in sorted(glob.glob(os.path.join(ROOT, "episodes", "shelf", "*.txt"))):
    k = os.path.basename(f)[:-4]; s = script.load(f)
    if s["kind"] == "opening": continue
    if k not in YEAR: print("No year for", k, "so it won't be in the dig")
    E.append({"id": k, "kind": s["kind"], "title": s["title"], "y": YEAR.get(k), "min": max(1, round(program.E.length(s) / 60)) if hasattr(program, "E") else max(1, round(sum(len(l.get("say", "")) for l in s["lines"]) / 14.6 / 60 + .3)), "text": [[l["text"], l.get("std", "")] for l in s["lines"] if l["who"] != "do"], "verdict": next((p["rows"] for p in s["panels"].values() if p["type"] == "verdict"), []), "sources": s["sources"]})
def year(d):
    d = d.replace("–", "-"); bc = re.search(r"B\.?C", d); m = re.search(r"(\d{1,4})", d.replace(",", ""))
    if not m: return None
    n = int(m[1]); n += 50 if re.search(r"\d00s", d) else 0; return -n if bc else n if n > 31 else None
random.seed(7); O = [(year(o["d"]), o) for o in R.OBJECTS if 50 < len(o["f"]) < 230 and len(o["t"]) < 70]; O = [(y, o) for y, o in O if y is not None and -6000 < y < 1990]; by = {}
for y, o in O: by.setdefault(max(-3000, y // 200 * 200), []).append((y, o))
pick = []; [random.shuffle(v) for v in by.values()]
while len(pick) < 366:
    for v in by.values():
        if v and len(pick) < 366: pick.append(v.pop())
random.shuffle(pick); D = [{"a": o["a"], "t": o["t"], "d": o["d"], "c": re.sub(r"\s*\([^)]*\)", "", o["c"])[:80], "f": o["f"], "u": o["u"], "y": y} for y, o in pick]
json.dump({"kinds": {k: v for k, v in script.KINDS.items() if any(e["kind"] == k for e in E)}, "episodes": E, "objects": D}, open(os.path.join(ROOT, "site", "data.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); print(len(E), "episodes,", len(D), "objects,", os.path.getsize(os.path.join(ROOT, "site", "data.json")) // 1024, "KB")
