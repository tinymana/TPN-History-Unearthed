"""Where the facts and the pictures come from. Nothing here needs a key.

    Wikipedia           the article, and what happened on this day. Used as the map to a story, never as the only witness
    the sources it cites  museums, archives, universities and public history bodies. A new story needs at least one of them to agree before it's written
    Cleveland Museum of Art, The Met    object records and pictures they've released to everybody (CC0)
    Wikimedia Commons   pictures, only when they're in the public domain or carry a licence that allows this, always with the credit"""
import hashlib, html, json, os, re, threading, time, urllib.error, urllib.parse, urllib.request
from . import settings
UA = "HistoryUnearthed/1.0 (The Puppet Network; https://github.com/tinymana/TPN-History-Unearthed) python-urllib"; PIC = os.path.join(settings.HOME, "pictures"); HERE = os.path.dirname(os.path.abspath(__file__)); LOCK = threading.Lock(); last = {}; FETCH = [None]          # FETCH: the tests put a stand-in for the internet here
# places whose word counts. Anything else an article cites is ignored
GOOD = re.compile(r"(?:^|\.)(?:britishmuseum\.org|metmuseum\.org|si\.edu|loc\.gov|archives\.gov|nationalarchives\.gov\.uk|bl\.uk|nps\.gov|nasa\.gov|whc\.unesco\.org|unesco\.org|penn\.museum|nhm\.ac\.uk|rmg\.co\.uk|iwm\.org\.uk|english-heritage\.org\.uk|historicengland\.org\.uk|nms\.ac\.uk|museumoflondon\.org\.uk|vam\.ac\.uk|louvre\.fr|getty\.edu|clevelandart\.org|artic\.edu|nga\.gov|naturalhistory\.si\.edu|worldhistory\.org|rijksmuseum\.nl|nationalgallery\.org\.uk|awm\.gov\.au|nma\.gov\.au|tepapa\.govt\.nz|nobelprize\.org|royalsociety\.org|noaa\.gov|usgs\.gov|nih\.gov|[\w-]+\.edu|[\w-]+\.ac\.uk|[\w-]+\.ac\.jp)$")
LICENCE = re.compile(r"^(?:public domain|pd\b.*|cc0.*|cc[ -]by(?:[ -]sa)?[ -]\d.*|no restrictions)$", re.I)


def read(*p):
    with open(os.path.join(HERE, *p), encoding="utf-8") as f: return f.read()


class Wait(Exception): """The site asked us to slow down."""


def get(url, kind="json", most=6_000_000, gap=1.0):
    """One polite request: named, spaced out, and never more than a few megabytes."""
    if FETCH[0]: return FETCH[0](url, kind)
    host = urllib.parse.urlsplit(url).hostname
    with LOCK: at = max(time.time(), last.get(host, 0) + gap); last[host] = at
    time.sleep(max(0, at - time.time()))
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA, "Accept": {"json": "application/json", "html": "text/html"}.get(kind, "*/*")}), timeout=25) as r: b = r.read(most + 1); ct = r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        if e.code in (429, 503): last[host] = time.time() + 120; raise Wait(f"{host} asked us to wait")
        raise
    if len(b) > most: raise ValueError("that page is too big")
    return json.loads(b) if kind == "json" else (b, ct) if kind == "raw" else b.decode("utf-8", "replace")


wiki = lambda host="en.wikipedia.org", **q: get(f"https://{host}/w/api.php?" + urllib.parse.urlencode({"format": "json", "formatversion": 2, "action": "query", "maxlag": 5, **q}))
def link(t): return "https://en.wikipedia.org/wiki/" + urllib.parse.quote(t.replace(" ", "_"))


def article(title):
    """The words of an article, what it cites, and where it is on the map."""
    P = wiki(prop="extracts|extlinks|coordinates|images|pageprops", titles=title, redirects=1, explaintext=1, exsectionformat="plain", ellimit=500, imlimit=60)["query"]["pages"][0]
    if P.get("missing") or "disambiguation" in (P.get("pageprops") or {}): raise ValueError(f"there's no single article called {title}")
    t = re.split(r"\n(?:See also|References|Notes|Further reading|External links|Bibliography|Citations)\n", P.get("extract", ""))[0]; t = re.sub(r"\n{2,}", "\n", t).strip()
    if len(t) < 1500: raise ValueError(f"the article on {title} is too thin to build on")
    co = (P.get("coordinates") or [None])[0]; return {"title": P["title"], "text": t, "url": link(P["title"]), "links": [x["url"] for x in P.get("extlinks", [])], "at": [co["lat"], co["lon"]] if co else None, "images": [i["title"] for i in P.get("images", []) if re.search(r"\.(?:jpe?g|png|tiff?)$", i["title"], re.I) and not re.search(r"icon|logo|flag|map of|locator|commons|symbol|wiki|stub|edit-|ambox|portal|audio|crystal|question", i["title"], re.I)]}


def plain(h):
    """The reading matter of a web page."""
    h = re.sub(r"(?is)<(script|style|nav|footer|header|aside|form|noscript|svg)\b.*?</\1>", " ", h); P = [html.unescape(re.sub(r"<[^>]+>", "", x)) for x in re.findall(r"(?is)<p\b[^>]*>(.*?)</p>", h)]; P = [re.sub(r"\s+", " ", x).strip() for x in P]; return "\n".join(x for x in P if len(x) > 80 and not re.search(r"cookie|subscribe|newsletter|javascript|all rights reserved", x, re.I))


def title_of(h): m = re.search(r"(?is)<title[^>]*>(.*?)</title>", h); return re.sub(r"\s+", " ", html.unescape(m[1])).strip()[:90] if m else ""


def witnesses(a, most=2):
    """Pages from museums, archives and universities that the article rests on, when they really are about the same thing."""
    out, seen = [], set(); key = {w.lower() for w in re.findall(r"[A-Z][\w'-]{3,}", a["title"])} or {a["title"].split()[0].lower()}
    for u in a["links"]:
        h = (urllib.parse.urlsplit(u).hostname or "").lower()
        if not GOOD.search(h) or h in seen or re.search(r"\.(?:pdf|jpe?g|png|zip|djvu)(?:$|\?)|/search|doi\.org", u, re.I): continue
        seen.add(h)
        try: p = get(u, "html", 1_500_000)
        except (OSError, ValueError, Wait): continue
        t = plain(p)
        if len(t) < 500 or not any(k in t.lower() for k in key): continue
        out.append({"title": title_of(p) or h, "host": h.replace("www.", ""), "url": u, "text": t[:5000]})
        if len(out) >= most or len(seen) > 9: break
    return out


def agree(a, W):
    """How many dates and figures the witnesses share with the article. A story nobody else tells the same way isn't used."""
    n = lambda t: set(re.findall(r"\b\d{3,4}\b", t)); A = n(a["text"]); return len(A & set().union(*[n(w["text"]) for w in W])) if W else 0


def gather(title, extra=()):
    """Everything a writer gets to know about one subject. Raises ValueError when there isn't enough to stand on."""
    a = article(title); W = witnesses(a); k = agree(a, W)
    if not W or k < 2: raise ValueError(f"{title}: no museum, archive or university page could be found that backs it up")
    text = a["text"][:11000]; L = [f"SOURCE 1. Wikipedia, {a['title']}:\n{text}"] + [f"SOURCE {i}. {w['title']} ({w['host']}):\n{w['text'][:4000]}" for i, w in enumerate(W, 2)]
    return {"title": a["title"], "facts": "\n\n".join(L), "at": a["at"], "images": a["images"], "agree": k, "sources": [{"name": f"Wikipedia: {a['title']}", "url": a["url"]}] + [{"name": f"{w['title']}", "url": w["url"]} for w in W]}


def today(now=None):
    """What Wikipedia's editors list for this date, with the articles behind each entry."""
    d = time.localtime(now or time.time()); J = get(f"https://api.wikimedia.org/feed/v1/wikipedia/en/onthisday/all/{d.tm_mon:02d}/{d.tm_mday:02d}"); out = []
    for k in ("selected", "events", "births", "deaths"):
        for e in J.get(k, []):
            P = [p for p in e.get("pages", []) if p.get("type") == "standard"]; y = e.get("year")
            if not P or not isinstance(y, int) or y > d.tm_year - 25: continue
            main = P[0] if k in ("births", "deaths") else max(P, key=lambda p: len(p.get("extract", "")) + (2000 if any(w.lower() in e["text"].lower() for w in p["titles"]["normalized"].split()[:2]) else 0)); out.append({"kind": k, "year": y, "text": re.sub(r"\s*\([^)]*pictured[^)]*\)", "", e["text"]).strip(), "page": main["titles"]["normalized"], "about": main.get("extract", ""), "desc": main.get("description", ""), "pic": "thumbnail" in main})
    return out


# ------------------------------------------------------------ pictures
def meta(files):
    """The licence and the credit of pictures on Commons."""
    out = {}
    for i in range(0, len(files), 20):
        for p in wiki("commons.wikimedia.org", prop="imageinfo", titles="|".join(files[i:i + 20]), iiprop="url|extmetadata|size|mime", iiurlwidth=1600)["query"].get("pages", []):
            if not p.get("imageinfo"): continue
            I = p["imageinfo"][0]; E = {k: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", str(v.get("value", ""))))).strip() for k, v in I.get("extmetadata", {}).items()}; lic = E.get("LicenseShortName", "")
            if not LICENCE.match(lic) or "thumburl" not in I or E.get("Restrictions") and "personality" in E["Restrictions"] or I["width"] < 500: continue
            who = re.sub(r"\s*\(.*?\)", "", E.get("Artist", "")); who = "" if re.search(r"unknown|see below|uploader", who, re.I) else who[:60]; out[p["title"]] = {"url": I["thumburl"], "page": I["descriptionurl"], "credit": "\n".join(x for x in (who, f"{lic}, via Wikimedia Commons") if x), "desc": E.get("ImageDescription", "")[:200], "w": I["width"], "h": I["height"], "lic": lic}
    return out


class Pictures:
    """Finds, checks and keeps the pictures. A picture is only ever shown with its credit, and a missing one is drawn as a plate from the archive instead."""
    def __init__(s): s.f = os.path.join(PIC, "index.json"); os.makedirs(PIC, exist_ok=True); s.lock = threading.Lock(); s.bad = {}; s.I = s.read(s.f)
    def read(s, f):
        try:
            with open(f, encoding="utf-8") as h: return json.load(h)
        except (OSError, ValueError): return {}
    def key(s, find): return hashlib.sha1(find.encode()).hexdigest()[:16]
    def have(s, find):
        r = s.I.get(s.key(find)); return r if r and os.path.exists(os.path.join(PIC, r["file"])) else None
    def source(s, find):
        """(address of the picture, credit, page)"""
        k, _, v = find.partition(":")
        if k == "cma":
            m = OBJ.get(v)
            if not m: raise ValueError("no such object")
            return m["u"], "The Cleveland Museum of Art, CC0", f"https://www.clevelandart.org/art/{v}"
        if k == "met":
            o = get(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{int(v)}")
            if not o.get("isPublicDomain") or not o.get("primaryImageSmall"): raise ValueError("The Met hasn't released that picture")
            return o["primaryImageSmall"], "The Metropolitan Museum of Art, CC0", o["objectURL"]
        if k == "wiki":
            P = wiki(prop="pageimages", titles=v, redirects=1, piprop="name", pilicense="free")["query"]["pages"][0]; v = P.get("pageimage"); k = "commons"
            if not v: raise ValueError("that article has no free picture")
        if k == "commons":
            m = meta(["File:" + v.removeprefix("File:").replace("_", " ")])
            if not m: raise ValueError("that picture isn't free to use")
            m = next(iter(m.values())); return m["url"], m["credit"], m["page"]
        raise ValueError(f"can't look in '{k}'")
    def fetch(s, find):
        if s.have(find) or time.time() < s.bad.get(find, 0): return s.have(find)
        if find.startswith("file:"): return None
        try:
            u, credit, page = s.source(find); b, ct = get(u, "raw", 12_000_000); ext = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}.get(ct.split(";")[0])
            if not ext or len(b) < 4000: raise ValueError("that isn't a picture")
            k = s.key(find); f = f"{k}.{ext}"
            with open(os.path.join(PIC, f), "wb") as h: h.write(b)
            with s.lock:
                s.I[k] = {"file": f, "credit": credit, "page": page, "at": time.time()}
                with open(s.f + ".tmp", "w", encoding="utf-8") as h: json.dump(s.I, h, ensure_ascii=False)
                os.replace(s.f + ".tmp", s.f)
            return s.I[k]
        except Wait: raise
        except (OSError, ValueError, KeyError, IndexError) as e: s.bad[find] = time.time() + (6 * 3600 if isinstance(e, (ValueError, KeyError)) else 600); return None
    def tidy(s, keep, days=30):
        with s.lock:
            for k, r in list(s.I.items()):
                if k not in keep and time.time() - r["at"] > days * 86400:
                    try: os.remove(os.path.join(PIC, r["file"]))
                    except OSError: pass
                    s.I.pop(k)


try:
    with open(os.path.join(HERE, "data", "museum.json"), encoding="utf-8") as f: OBJECTS = json.load(f)
except OSError: OBJECTS = []
OBJ = {o["a"]: o for o in OBJECTS}
