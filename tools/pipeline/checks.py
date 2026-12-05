"""Check-night script (30 Nov): runs over the set as it would be once every waiting batch ships.
Usage (repo root): python3 -I tools/pipeline/checks.py [--coords]
  --coords  also compare points with Wikidata's coordinates for the source article (needs query.wikidata.org)
Prints one section per check. Free apart from --coords. Never edits anything."""
import json, re, sys, math, glob, collections, urllib.request, urllib.parse
from shapely.geometry import shape, Point

SPOTS = "app/src/main/assets/spots.json"
REWRITES = sorted(glob.glob("content/facts/rewrites-short*.json"))
AREAS = ["content/facts/london-barnet-area52.json", "content/facts/london-waltham-forest-area50.json", "content/facts/london-sutton-area51.json", "content/facts/london-bromley-area16.json", "content/facts/london-lambeth-area17.json",
         "content/facts/london-city-area18.json", "content/facts/london-greenwich-area19.json",
         "content/facts/london-camden-area20.json", "content/facts/london-croydon-area21.json",
         "content/facts/london-haringey-area22.json", "content/facts/london-barking-havering-area23.json",
         "content/facts/london-hackney-area24.json", "content/facts/london-islington-area25.json",
         "content/facts/london-newham-area26.json", "content/facts/london-walthamforest-redbridge-area27.json",
         "content/facts/london-brent-harrow-area28.json", "content/facts/london-sutton-kingston-area29.json",
         "content/facts/london-southwark-area30.json", "content/facts/london-towerhamlets-area31.json",
         "content/facts/london-lewisham-bexley-area32.json", "content/facts/london-barnet-enfield-area33.json",
         "content/facts/london-westminster-area34.json", "content/facts/london-inner-west-area35.json",
         "content/facts/london-wandsworth-area36.json", "content/facts/london-richmond-area37.json",
         "content/facts/london-ealing-area38.json", "content/facts/london-hounslow-hillingdon-area39.json",
         "content/facts/london-merton-west-area40.json", "content/facts/london-merton-east-area41.json",
         "content/facts/london-bexley-area42.json", "content/facts/london-hf-area43.json",
         "content/facts/london-bromley-area44.json", "content/facts/london-ne-area45.json",
         "content/facts/london-harrow-area46.json", "content/facts/london-enfield-area47.json",
         "content/facts/london-hillingdon-area48.json", "content/facts/london-havering-area49.json"]

def dist(a, b):
    return math.hypot((a[0]-b[0])*111320, (a[1]-b[1])*111320*math.cos(math.radians(a[0])))

shipped = json.load(open(SPOTS))
by_id = {s["id"]: dict(s) for s in shipped}
rw = {}
for p in REWRITES:
    for r in json.load(open(p)): rw[r["id"]] = r
merged = {}
for i, s in by_id.items():
    m = dict(s)
    if i in rw: m["fact"], m["line"] = rw[i]["fact"], rw[i]["line"]
    m["_from"] = "shipped" + (" (rewrite)" if i in rw else "")
    merged[i] = m
dup_ids = []
for p in AREAS:
    for f in json.load(open(p)):
        if f["id"] in by_id: continue   # already shipped
        if f["id"] in merged: dup_ids.append((f["id"], p))
        m = dict(f); m["_from"] = p.split("/")[-1]; merged[f["id"]] = m
SRC = {}
for g in glob.glob("content/facts/sources-*.json"):
    d = json.load(open(g))
    if isinstance(d, dict):
        for k, v in d.items(): SRC[k] = " ".join(v) if isinstance(v, list) else str(v)

def head(t): print("\n== " + t)

head(f"Set with every drafted area added: {len(merged)} facts ({len(shipped)} shipped, {len(rw)} rewritten)")
print("duplicate ids:", dup_ids or "none")

head("Rewrites keep id, place, points, year, topic, score (step 2 rule)")
n = 0
for i, r in rw.items():
    s = by_id.get(i)
    if not s: print(f"  {i}: not in spots.json"); n += 1; continue
    if s["fact"] == r["fact"] and s["line"] == r["line"]: continue   # rewrite already shipped
    for k in ("place", "points", "year", "topic", "score"):
        if s.get(k) != r.get(k): print(f"  {i}: {k} changed {s.get(k)!r} -> {r.get(k)!r}"); n += 1
    if s["fact"] != r.get("old_fact") or s["line"] != r.get("old_line"): print(f"  {i}: old text doesn't match spots.json"); n += 1
print(f"  {n} problems")

head("Rule 11 over the whole set (card <= 150 chars and 35 words, line <= 20 words and 120 chars)")
over = [(i, len(m["fact"]), len(m["fact"].split()), len(m["line"]), len(m["line"].split())) for i, m in merged.items()
        if len(m["fact"]) > 150 or len(m["fact"].split()) > 35 or len(m["line"]) > 120 or len(m["line"].split()) > 20]
for o in over: print("  %s: card %d chars %d words, line %d chars %d words" % o)
print(f"  {len(over)} over")

head("Wording flags (rule 20 stale tense, 'here', '!', '?' in cards, odd punctuation, 'd)")
pats = {"stale?": r"\b(still|today|now|is now|currently|these days)\b", "here": r"\bhere\b",
        "!": r"!", "card ?": r"\?", "odd punct": r"[!?],|,,|\.\.|\s[,.]", "'d": r"\w'd\b", "em dash": "—"}
for i, m in merged.items():
    hits = [k for k, p in pats.items() if re.search(p, m["fact"], re.I)]
    if re.search(r"\byou(r)?\b", m["line"][14:], re.I): hits.append("line you")
    if hits: print(f"  {i} [{m['_from']}]: {', '.join(hits)}: {m['fact']}")

head("Numbers and names in card and line missing from the saved source text (check.py idea, by id)")
STOP = {"Did", "The", "A", "An", "It", "It's", "In", "For", "One", "When", "Its", "This", "Two", "Three", "After", "Before",
        "Until", "From", "On", "At", "By", "His", "Her", "Their", "They", "He", "She", "Most", "Some", "Only", "Every", "Each",
        "There", "That", "Then", "With", "Over", "Under", "Near", "London's", "Today", "During", "Both", "As", "Of"}
nosrc = []
for i, m in merged.items():
    if i not in rw and m["_from"].startswith("shipped"): continue   # untouched shipped cards were checked when they shipped
    src = SRC.get(i)
    if not src: nosrc.append(i); continue
    toks = re.findall(r"\b\d[\d,]*\b|\b[A-Z][a-zA-Z'’]+\b", m["fact"] + " " + m["line"][14:])
    flat = src.replace(",", "")
    miss = sorted({t for t in toks if t not in STOP and t.replace(",", "") not in flat
                   and t.rstrip("'s").replace("’s", "") not in src})
    if miss: print(f"  {i} [{m['_from']}]: {', '.join(miss)}")
print("  no source text by id:", ", ".join(nosrc) or "none")

head("Possible duplicate stories: any two facts within 150m, or sharing a rare name within 3km")
words = {i: set(re.findall(r"\b[A-Z][a-z]{3,}\b", m["fact"])) for i, m in merged.items()}
freq = collections.Counter(w for s in words.values() for w in s)
ids = list(merged)
for a in range(len(ids)):
    for b in range(a+1, len(ids)):
        x, y = merged[ids[a]], merged[ids[b]]
        d = min(dist(p, q) for p in x["points"] for q in y["points"])
        shared = {w for w in words[ids[a]] & words[ids[b]] if freq[w] <= 3}
        if d < 150 or (shared and d < 3000):
            print(f"  {ids[a]} / {ids[b]}: {d:.0f}m, {x['topic']}/{y['topic']}" + (f", share {', '.join(sorted(shared))}" if shared else ""))

head("Points: borough check (Greater London polygons), radius sanity")
boro = [(f["properties"]["name"], shape(f["geometry"])) for f in json.load(open("tools/candidates/london_boroughs.geojson"))["features"]]
def borough(p):
    pt = Point(p[1], p[0])
    for nm, g in boro:
        if g.contains(pt): return nm
    return None
EXPECT = {"london-barnet-area52.json": {"Barnet"}, "london-waltham-forest-area50.json": {"Waltham Forest"}, "london-sutton-area51.json": {"Sutton"}, "london-hillingdon-area48.json": {"Hillingdon"}, "london-havering-area49.json": {"Havering"},
          "london-bromley-area16.json": {"Bromley"}, "london-lambeth-area17.json": {"Lambeth", "Wandsworth"},
          "london-city-area18.json": {"City of London"}, "london-greenwich-area19.json": {"Greenwich"},
          "london-camden-area20.json": {"Camden"}, "london-croydon-area21.json": {"Croydon"},
          "london-haringey-area22.json": {"Haringey"}, "london-barking-havering-area23.json": {"Barking and Dagenham", "Havering"},
          "london-hackney-area24.json": {"Hackney"}, "london-islington-area25.json": {"Islington"},
          "london-newham-area26.json": {"Newham"}, "london-walthamforest-redbridge-area27.json": {"Waltham Forest", "Redbridge"},
          "london-brent-harrow-area28.json": {"Brent", "Harrow"}, "london-sutton-kingston-area29.json": {"Sutton", "Kingston upon Thames"},
          "london-southwark-area30.json": {"Southwark"}, "london-towerhamlets-area31.json": {"Tower Hamlets"},
          "london-lewisham-bexley-area32.json": {"Lewisham", "Bexley"}, "london-barnet-enfield-area33.json": {"Barnet", "Enfield"},
          "london-westminster-area34.json": {"Westminster"}, "london-inner-west-area35.json": {"Hammersmith and Fulham", "Kensington and Chelsea"},
          "london-wandsworth-area36.json": {"Wandsworth"}, "london-richmond-area37.json": {"Richmond upon Thames"},
          "london-ealing-area38.json": {"Ealing"}, "london-hounslow-hillingdon-area39.json": {"Hounslow", "Hillingdon"},
          "london-merton-west-area40.json": {"Merton", "Kingston upon Thames"}, "london-merton-east-area41.json": {"Merton", "Sutton", "Lambeth"},
          "london-bexley-area42.json": {"Bexley"}, "london-hf-area43.json": {"Hammersmith and Fulham"},
          "london-bromley-area44.json": {"Bromley"}, "london-ne-area45.json": {"Barking and Dagenham", "Redbridge"},
          "london-harrow-area46.json": {"Harrow"}, "london-enfield-area47.json": {"Enfield"}}
counts = collections.Counter()
for i, m in merged.items():
    for p in m["points"]:
        b = borough(p); counts[b] += 1
        exp = EXPECT.get(m["_from"])
        if exp and b not in exp: print(f"  {i}: point in {b or 'outside London'}, area run expected {'/'.join(sorted(exp))} ({m['place']})")
        if not (100 <= p[2] <= 3500): print(f"  {i}: radius {p[2]}m outside 100 to 3500")
print("  points by borough:", dict(counts.most_common()))

if "--coords" in sys.argv:
    head("Points against Wikidata's coordinate for the source article (flag when further than radius + 300m)")
    titles = {}
    for i, m in merged.items():
        if i in rw or not m["_from"].startswith("shipped") or True:
            src = re.sub(r"^Wikipedia:\s*", "", m.get("source", ""))
            if m.get("source", "").startswith("Wikipedia"): titles[i] = [t.strip() for t in src.split(";") if t.strip()]
    allt = sorted({t for v in titles.values() for t in v})
    coord = {}
    for k in range(0, len(allt), 80):
        vals = " ".join('"%s"@en' % t.replace('"', '\\"') for t in allt[k:k+80])
        q = f"""SELECT ?t ?c WHERE {{ VALUES ?t {{ {vals} }} ?a schema:name ?t; schema:isPartOf <https://en.wikipedia.org/>; schema:about ?i. ?i wdt:P625 ?c. }}"""
        url = "https://query.wikidata.org/sparql?format=json&query=" + urllib.parse.quote(q)
        req = urllib.request.Request(url, headers={"User-Agent": "forn-checks/1.0 (hello@getforn.app)"})
        for r in json.load(urllib.request.urlopen(req, timeout=60))["results"]["bindings"]:
            lng, lat = map(float, re.findall(r"-?\d+\.?\d*", r["c"]["value"])[:2])
            coord.setdefault(r["t"]["value"], []).append((lat, lng))
    far = 0
    for i, ts in titles.items():
        m = merged[i]; cs = [c for t in ts for c in coord.get(t, [])]
        if not cs: continue
        d = min(dist(p, c) for p in m["points"] for c in cs)
        r = max(p[2] for p in m["points"])
        if d > r + 300:
            far += 1
            print(f"  {i} [{m['_from']}{', rough' if m.get('rough') else ''}]: {d:.0f}m from {ts[0]}'s coordinate, radius {r} ({m['place']})")
    print(f"  {len(titles)} facts with a Wikipedia source, {sum(1 for t in titles.values() if any(x in coord for x in t))} with a coordinate, {far} far")
