"""Run with: npm test. Uses a stand-in for the internet and for Claude, so it costs nothing and needs no connection."""
import json, os, re, sys, tempfile, time, unittest
os.environ.update(SHOW_SILENT="1", SHOW_HOME=tempfile.mkdtemp()); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from show import engine as E, program as PR, research as R, script, viewers, writer
ART = "The Antikythera mechanism is an Ancient Greek hand-powered device. It was found in a shipwreck off Antikythera in 1901. In 1902 Valerios Stais noticed a gear. It has 30 known gears and dates from about 100 BC. " * 12
PAGE = "<html><title>Antikythera mechanism, a museum</title><p>" + "The Antikythera mechanism was recovered in 1901 and a gear was seen in 1902 by Valerios Stais, the museum says in its notes about the object. " * 6 + "</p></html>"
CALLS = []
def net(url, kind):
    CALLS.append(url)
    if "onthisday" in url: return {"selected": [{"text": f"The event number {i} takes place in the old city (pictured).", "year": y, "pages": [{"type": "standard", "titles": {"normalized": f"Event {i}"}, "extract": f"Event {i} was a meeting in the old city that people still talk about today.", "description": "A meeting", "thumbnail": {}}]} for i, y in enumerate((1066, 1492, 1783, 1901, -44, 1999))], "events": [{"text": "A terror attack kills many people.", "year": 1972, "pages": [{"type": "standard", "titles": {"normalized": "X"}, "extract": "X."}]}], "births": [{"text": "Ada Example, an astronomer (d. 1900)", "year": 1820, "pages": [{"type": "standard", "titles": {"normalized": "Ada Example"}, "extract": "Ada Example was an astronomer who counted the stars by hand for years."}]}], "deaths": []}
    if "prop=extracts" in url: return {"query": {"pages": [{"title": "Antikythera mechanism", "extract": ART + "\nReferences\nrubbish", "extlinks": [{"url": "https://blog.example.com/x"}, {"url": "https://www.britishmuseum.org/a"}], "coordinates": [{"lat": 35.9, "lon": 23.3}], "images": [{"title": "File:Gear.jpg"}, {"title": "File:Commons-logo.svg"}, {"title": "File:Secret.jpg"}]}]}}
    if "prop=imageinfo" in url: return {"query": {"pages": [{"title": "File:Gear.jpg", "imageinfo": [{"width": 1500, "height": 1000, "thumburl": "https://upload.example/gear.jpg", "descriptionurl": "https://commons/x", "extmetadata": {"LicenseShortName": {"value": "CC BY-SA 3.0"}, "Artist": {"value": "<a>Marsyas</a>"}, "ImageDescription": {"value": "The main gear"}}}]}, {"title": "File:Secret.jpg", "imageinfo": [{"width": 1500, "height": 1000, "thumburl": "u", "descriptionurl": "d", "extmetadata": {"LicenseShortName": {"value": "CC BY-NC 2.0"}}}]}]}}
    if "pageimages" in url: return {"query": {"pages": [{"pageimage": "Gear.jpg"}]}}
    if "list=search" in url: return {"query": {"search": [{"title": "Antikythera mechanism"}]}}
    if "britishmuseum" in url: return PAGE
    if kind == "raw": return b"x" * 5000, "image/jpeg"
    raise ValueError("unexpected " + url)
GOOD = {"title": "The gears", "lines": [{"who": "zara", "text": t, "mood": "plain", "look": "cam", "act": "", "std": "established", "do": "", "arg": ""} for t in ["Now, look at this. It came out of a shipwreck in 1901, and nobody looked twice at it, which I find quite hard to forgive.", "In 1902 Valerios Stais noticed a gear inside it. A gear! And then people started to look properly, which took rather a while.", "It has 30 known gears, and you turned it by hand. It is Greek, and it is very old, and we are still working out what all of it did.", "Somebody built that by hand, and carried it on to a ship, and it went down, and it waited for us, and here we are, still asking it things.", "So be kind to lumps. That is all I ask. You never know what is inside them until somebody finally bothers to look."]] + [{"who": "do", "text": "", "mood": "plain", "look": "cam", "act": "", "std": "", "do": "show", "arg": "pic0 full"}, {"who": "zara", "text": "There it is, the main gear, and every one of those teeth was cut by somebody with a file, and patience, and probably quite a sore neck.", "mood": "warm", "look": "wall", "act": "", "std": "established", "do": "", "arg": ""}], "pictures": [{"number": 0, "title": "The main gear", "line": "Bronze"}], "maps": [{"title": "Antikythera", "places": [{"name": "Antikythera", "lat": 35.9, "lon": 23.3}, {"name": "Atlantis", "lat": 0, "lon": 0}], "route": False}], "timeline": [], "verdict": [], "quote": {"text": "", "by": ""}, "number": {"value": "", "what": ""}, "remember": "", "gags": []}
FINE = {k: False for k in ("invented", "overstated", "invented_quote", "gruesome", "unkind", "off_show")} | {"reason": ""}
def claude(answers):
    L = list(answers)
    def send(body): return {"stop_reason": "end_turn", "usage": {"input_tokens": 1000, "output_tokens": 500}, "content": [{"type": "text", "text": json.dumps(L.pop(0))}]}
    return send


class Show(unittest.TestCase):
    @classmethod
    def setUpClass(c): R.FETCH[0] = net; E.setup(PR); c.P = E.P; c.P.get_day(); c.P.stock()
    def tearDown(s): writer.SEND[0] = None

    def test_every_script_reads(s):
        d = os.path.join(E.ROOT, "episodes", "shelf"); L = [script.load(os.path.join(d, f)) for f in os.listdir(d)]; s.assertGreater(len(L), 30); s.assertTrue(all(x["sources"] for x in L if x["kind"] not in ("opening", "fact")), "every episode names its sources")
        s.assertEqual({x["kind"] for x in L} & {"lost", "mystery", "artifact", "risefall", "mistakes", "heroes", "myth", "before", "everyday", "next", "engineering", "sixty", "unsolved", "first", "meanwhile", "deaths", "butterfly", "feature", "documentary"}, set(script.KINDS) & {"lost", "mystery", "artifact", "risefall", "mistakes", "heroes", "myth", "before", "everyday", "next", "engineering", "sixty", "unsolved", "first", "meanwhile", "deaths", "butterfly", "feature", "documentary"})
    def test_numbers_are_said_properly(s):
        for a, b in (("In 1901, 2,288 men", "In nineteen oh one, two thousand two hundred and eighty-eight men"), ("c. 1460", "around fourteen sixty"), ("the 1600s", "the sixteen hundreds"), ("the 100s BCE", "the one hundreds B C"), ("Ramesses II", "Ramesses the Second"), ("AD 126", "A D one hundred and twenty-six")): s.assertEqual(script.say(a), b)
    def test_museum_dates(s):
        for a, b in (("c. 1460", "made around 1460"), ("1736–95", "made between 1736 and 1795"), ("800s", "made in the 800s"), ("c. 325–275 BCE", "made some time between 325 and 275 BCE")): s.assertEqual(PR.date_phrase(a), b)
    def test_objects(s):
        for k in ("artifact", "everyday", "archives", "fact"): x = s.P.object(k); s.assertEqual(x["kind"], k); s.assertIn("clevelandart.org", x["sources"][0]["url"]); s.assertEqual(x["panels"]["p"]["type"], "artifact")
    def test_this_day(s):
        s.P.mem.do("DELETE FROM used WHERE bank='day'"); x = s.P.thisday(); t = " ".join(l.get("text", "") for l in x["lines"]); s.assertNotIn("pictured", t); s.assertNotIn("terror", t); s.assertNotIn("1999" + "x", t); s.assertGreaterEqual(len(x["panels"]), 3)
        s.assertIsNone(s.P.honest({**x, "title": "February 30"}), "yesterday's date never airs")
    def test_pictures_need_a_licence(s):
        m = R.meta(["File:Gear.jpg", "File:Secret.jpg"]); s.assertEqual(list(m), ["File:Gear.jpg"]); s.assertIn("Marsyas", m["File:Gear.jpg"]["credit"]); r = s.P.pics.fetch("wiki:Antikythera mechanism"); s.assertTrue(r["credit"]); p = s.P.panel({"type": "picture", "find": "wiki:Antikythera mechanism", "title": "x"}); s.assertTrue(p["src"].startswith("/pic/")); s.assertEqual(s.P.serve(p["src"])[1], "image/jpeg"); s.assertIsNone(s.P.serve("/pic/../../x.jpg"))
    def test_a_story_needs_a_witness(s):
        G = R.gather("Antikythera mechanism"); s.assertEqual(len(G["sources"]), 2); s.assertNotIn("rubbish", G["facts"])
        old, R.FETCH[0] = R.FETCH[0], lambda u, k: net(u, k) if "britishmuseum" not in u else (_ for _ in ()).throw(OSError("down"))
        try:
            with s.assertRaises(ValueError): R.gather("Antikythera mechanism")
        finally: R.FETCH[0] = old
    def test_claude_writes_and_is_checked(s):
        writer.SEND[0] = claude([GOOD, FINE]); x = s.P.write("artifact", "Antikythera mechanism"); s.assertIn("pic0", x["panels"]); s.assertNotIn("map0", x["panels"], "only graphics that are shown are kept")
        bad = json.loads(json.dumps(GOOD)); bad["lines"][0]["text"] += " It cost 47 drachmas, said Socrates."; writer.SEND[0] = claude([bad, FINE])
        with s.assertRaises(script.Bad) as e: s.P.write("artifact", "Antikythera mechanism")
        s.assertRegex(str(e.exception), "47|Socrates"); bad = json.loads(json.dumps(GOOD)); bad["quote"] = {"text": "I shall sink with the gears", "by": "A Greek"}; writer.SEND[0] = claude([bad, FINE])
        with s.assertRaises(script.Bad): s.P.write("artifact", "Antikythera mechanism")
        writer.SEND[0] = claude([GOOD, {**FINE, "overstated": True, "reason": "too sure"}])
        with s.assertRaises(script.Bad): s.P.write("artifact", "Antikythera mechanism")
    def test_budget_is_a_wall(s):
        old = E.S["daily_usd"]; E.S["daily_usd"] = .0001; writer.SEND[0] = claude([GOOD])
        try:
            with s.assertRaises(writer.Broke): s.P.write("sixty", "Antikythera mechanism")
        finally: E.S["daily_usd"] = old
    def test_she_takes_no_questions(s):
        s.assertEqual((E.S["viewers"], E.S["writer"]), ("off", "off")); s.assertEqual(E.room.submit("z", "Sam", "!ask What was the Antikythera mechanism for?")[0], "ignored")
        for x in s.P.mem.segments(): s.assertNotRegex(" ".join(l.get("text", "") for l in x["body"]["lines"]), r"(?i)exclamation mark|question of your own")
    def test_questions_still_work_if_switched_on(s):
        E.S["viewers"] = "auto"; s.addCleanup(E.S.__setitem__, "viewers", "off")
        sub = lambda t, who="a": E.room.submit(who, "JaneDoe1987", t); s.assertEqual(sub("!ask What was the Antikythera mechanism for?")[0], "ready"); s.assertEqual(sub("!ask fuck you", "b")[0], "rejected"); s.assertEqual(sub("!ask I want to kill myself", "c")[0], "help"); s.assertEqual(sub("hello all", "d")[0], "ignored"); s.assertEqual(sub("!ask why did the Romans go to war with Carthage?", "e")[0], "ready"); s.assertEqual(sub("!ask see www.spam.com now", "f")[0], "rejected")
        E.PULSE["at"] = time.time(); s.P.answer_plain(); r = [dict(x) for x in s.P.mem.q("SELECT * FROM questions WHERE who='a'")][0]; s.assertEqual(r["status"], "made", r["why"]); s.assertTrue(any(q["seg"]["kind"] == "ask" and "Jane Doe" in q["seg"]["lines"][0]["text"] for q in E.QUEUE)); E.PULSE["at"] = 0
    def test_a_day_on_air(s):
        E.QUEUE.clear(); E.NOW.update(air=None); real = time.time; clock = [real()]; time.time = lambda: clock[0]; seen, total, air = [], 0., ""
        try:
            nxt = 0
            while total < 24 * 3600:
                E.PULSE["at"] = clock[0]; q = E.after(air); s.assertIsNotNone(q); g = E.give(q); d = E.length(q["seg"]); E.aired(q["air"]); air = q["air"]; seen.append((q["seg"]["kind"], q["seg"]["id"], d)); clock[0] += d; total += d
                if clock[0] > nxt: s.P.stock(); nxt = clock[0] + 600
        finally: time.time = real; E.PULSE["at"] = 0
        ids = [i for k, i, _ in seen if k != "bumper"]; s.assertFalse([1 for a, b in zip(ids, ids[1:]) if a == b], "nothing plays twice in a row"); top = __import__("collections").Counter(i for k, i, _ in seen if k in E.P.FEATURES).most_common(3); print(top, __import__("collections").Counter(k for k, _, _ in seen)); kinds = [k for k, _, _ in seen if k not in ("bumper", "opening", "welcome", "goodbye")]; same = sum(a == b for a, b in zip(kinds, kinds[1:])) / len(kinds); feat = [i for k, i, _ in seen if k in E.P.FEATURES]; print(f"\n24 hours: {len(seen)} parts, {len(set(feat))} different episodes in {len(feat)} slots, {same:.0%} same kind twice running, longest {max(d for *_, d in seen) / 60:.1f} min"); s.assertLess(same, .25); s.assertGreater(len(set(feat)), len(feat) * .8)
if __name__ == "__main__": unittest.main()
