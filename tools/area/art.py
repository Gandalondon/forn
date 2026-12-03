import json, sys, glob, os, re
S = os.path.dirname(os.path.abspath(__file__))
PATCH, cmd = sys.argv[1], sys.argv[2]
boro = {"bx":"bexley"}.get(PATCH.split("-")[0], PATCH.split("-")[0])
meta = {x["title"]: x for x in json.load(open(f"{S}/{boro}-keep.json"))}
raw = {}
for f in glob.glob(f"{S}/raw-{boro}-*/raw.json"):
    raw.update(json.load(open(f)))
def inpatch(x):
    la = x["lat"]
    if x.get("patch"): return x["patch"] == PATCH
    if PATCH == "bx-n": return x.get("boro") == "bexley" and la >= 51.462
    if PATCH == "bx-s": return x.get("boro") == "bexley" and la < 51.462
    if PATCH == "hf-bush": return x.get("boro") == "hf" and la >= 51.502
    if PATCH == "hf-hw": return x.get("boro") == "hf" and 51.488 <= la < 51.502 and x["lng"] < -0.225
    if PATCH == "hf-he": return x.get("boro") == "hf" and 51.488 <= la < 51.502 and x["lng"] >= -0.225
    if PATCH == "hf-ful": return x.get("boro") == "hf" and la < 51.488
    if PATCH == "camden-s": return la < 51.530
    if PATCH == "camden-m": return 51.530 <= la < 51.552
    if PATCH == "camden-n": return la >= 51.552
    if PATCH == "croydon-n": return la >= 51.368
    if PATCH == "croydon-s": return la < 51.368
    ln = x["lng"]
    if PATCH == "newham-s": return la < 51.515
    if PATCH == "newham-m": return 51.515 <= la < 51.538
    if PATCH == "newham-n": return la >= 51.538
    if PATCH == "nelon-wfs": return x.get("wf") and la < 51.585
    if PATCH == "nelon-wfn": return x.get("wf") and la >= 51.585
    if PATCH == "nelon-rb": return not x.get("wf")
    if PATCH == "haringey-w": return ln < -0.12
    if PATCH == "haringey-m": return -0.12 <= ln < -0.09
    if PATCH == "haringey-e": return ln >= -0.09
    if PATCH == "eastlon-bd": return x.get("bd")  # keep file merges two boroughs; bd marks Barking and Dagenham
    if PATCH == "eastlon-hn": return not x.get("bd") and la >= 51.56
    if PATCH == "eastlon-hs": return not x.get("bd") and la < 51.56
    if PATCH == "nwlon-bs": return x.get("boro") == "brent" and la < 51.550
    if PATCH == "nwlon-bn": return x.get("boro") == "brent" and la >= 51.550
    if PATCH == "nwlon-hw": return x.get("boro") == "harrow"
    if PATCH == "swlon-su": return x.get("boro") == "sutton"
    if PATCH == "swlon-kn": return x.get("boro") == "kingston" and la >= 51.395
    if PATCH == "swlon-ks": return x.get("boro") == "kingston" and la < 51.395
    if PATCH == "sl-swa": return x.get("boro") == "southwark" and la >= 51.485 and ln < -0.09
    if PATCH == "sl-swb": return x.get("boro") == "southwark" and la >= 51.485 and ln >= -0.09
    if PATCH == "sl-swc": return x.get("boro") == "southwark" and la < 51.485
    if PATCH == "sl-thw": return x.get("boro") == "towerhamlets" and ln < -0.055
    if PATCH == "sl-thn": return x.get("boro") == "towerhamlets" and ln >= -0.055 and la >= 51.515
    if PATCH == "sl-ths": return x.get("boro") == "towerhamlets" and ln >= -0.055 and la < 51.515
    if PATCH == "selon-ln": return x.get("boro") == "lewisham" and la >= 51.455
    if PATCH == "selon-ls": return x.get("boro") == "lewisham" and la < 51.455
    if PATCH == "selon-bx": return x.get("boro") == "bexley"
    if PATCH == "nlon-bs": return x.get("boro") == "barnet" and la < 51.605
    if PATCH == "nlon-bn": return x.get("boro") == "barnet" and la >= 51.605
    if PATCH == "nlon-en": return x.get("boro") == "enfield"
    if PATCH == "wm-e": return x.get("boro") == "westminster" and ln >= -0.140 and la >= 51.505
    if PATCH == "wm-s": return x.get("boro") == "westminster" and la < 51.515 and not (ln >= -0.140 and la >= 51.505)
    if PATCH == "wm-n": return x.get("boro") == "westminster" and la >= 51.515 and ln < -0.140
    if PATCH == "inw-hf": return x.get("boro") == "hf"
    if PATCH == "inw-kn": return x.get("boro") == "kc" and la >= 51.497
    if PATCH == "inw-ks": return x.get("boro") == "kc" and la < 51.497
    if PATCH == "swl-ww": return x.get("boro") == "wandsworth" and ln < -0.20
    if PATCH == "swl-wm": return x.get("boro") == "wandsworth" and -0.20 <= ln < -0.165
    if PATCH == "swl-we": return x.get("boro") == "wandsworth" and ln >= -0.165
    if PATCH == "swl-re": return x.get("boro") == "richmond" and ln > -0.30 and la >= 51.44
    if PATCH == "swl-rm": return x.get("boro") == "richmond" and not (ln > -0.30 and la >= 51.44) and la >= 51.445
    if PATCH == "swl-rs": return x.get("boro") == "richmond" and not (ln > -0.30 and la >= 51.44) and la < 51.445
    if PATCH == "wl-ee": return x.get("boro") == "ealing" and ln >= -0.295
    if PATCH == "wl-em": return x.get("boro") == "ealing" and -0.332 <= ln < -0.295
    if PATCH == "wl-ew": return x.get("boro") == "ealing" and ln < -0.332
    if PATCH == "wl-he": return x.get("boro") == "hounslow" and ln >= -0.3136
    if PATCH == "wl-hw": return x.get("boro") == "hounslow" and ln < -0.3136
    if PATCH == "wl-hi": return x.get("boro") == "hillingdon"
    if PATCH.startswith(("mw-", "me-")):
        if ln >= -0.172: q = "me-mitcham"
        elif ln >= -0.193 and la >= 51.403: q = "me-wandle"
        elif la < 51.395 or (ln >= -0.198 and la < 51.413): q = "me-morden"
        elif la < 51.415: q = "mw-south"
        elif ln < -0.2155: q = "mw-common"
        else: q = "mw-town"
        return q == PATCH
arts = {t: m for t, m in meta.items() if t in raw and inpatch(m)}
def clean(t):
    t = re.sub(r"\[\[Category:[^\]]*\]\]", "", t)
    t = re.sub(r"\{\|.*?\|\}", "", t, flags=re.S)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()
if cmd == "list":
    for t, m in sorted(arts.items()):
        print(f"{t} | {len(raw[t])} chars | {m['lat']:.5f}, {m['lng']:.5f} | {', '.join(m['types'][:3])}")
    print(len(arts), "articles")
elif cmd == "show":
    t = sys.argv[3]
    if t not in raw: print("not found; titles are case-sensitive, use list"); sys.exit(1)
    m = meta.get(t, {})
    print(f"== {t} ({m.get('lat')}, {m.get('lng')})\n"); print(clean(raw[t]))
elif cmd == "check":
    facts = json.load(open(f"{S}/out-{PATCH}-facts.json")); src = json.load(open(f"{S}/out-{PATCH}-sources.json"))
    def toks(t): return re.findall(r"[a-z0-9']+", t.lower())
    def copied(ours, s):
        a = toks(re.sub(r'["“][^"”]*["”]', " ", ours)); b = " " + " ".join(toks(s)) + " "; best = 0
        for i in range(len(a)):
            for j in range(i + best + 1, len(a) + 1):
                if " " + " ".join(a[i:j]) + " " in b: best = j - i
                else: break
        return best
    STOP = {"Did", "The", "A", "An", "It", "It's", "In", "For", "One", "When", "Its", "This", "Two", "Three", "After", "Before",
            "Until", "From", "On", "At", "By", "His", "Her", "Their", "They", "He", "She", "Most", "Some", "Only", "Every", "Each",
            "There", "That", "Then", "With", "Over", "Under", "Near", "London's", "Today", "During", "Both", "As", "Of"}
    ids = set(); n9 = 0
    for f in facts:
        p = []
        if f["id"] in ids: p.append("duplicate id")
        ids.add(f["id"])
        w = len(f["fact"].split())
        if w > 35 or len(f["fact"]) > 150: p.append(f"card {w} words {len(f['fact'])} chars (max 35/150)")
        if len(f["line"].split()) > 20 or len(f["line"]) > 120: p.append(f"line {len(f['line'].split())} words {len(f['line'])} chars (max 20/120)")
        if not f["line"].startswith("Did you know, ") or not f["line"].endswith("?"): p.append("line form")
        both = f["fact"] + " " + f["line"][14:]
        for pat in [r"\b(you|your|described as|allegedly|reportedly|famously|iconic|legendary)\b", r"\w'd\b", "—", "!", r"\bhere\b"]:
            if re.search(pat, both, re.I): p.append("banned: " + pat)
        if "?" in f["fact"]: p.append("? in card")
        if re.search(r"\b(may have|might have|possibly|probably|said to|reputedly)\b", both, re.I): p.append("hedge: check the source hedges too")
        if re.search(r"\b(still|today|now|currently)\b", f["fact"], re.I): p.append("stale word? (rule 20)")
        s = src.get(f["id"])
        if not s: p.append("no source sentences")
        else:
            st = " ".join(s)
            a = f["source"].replace("Wikipedia: ", "")
            if a in raw:
                body = re.sub(r"\s+", " ", raw[a])
                for x in s:
                    if re.sub(r"\s+", " ", x).strip() not in body: p.append("sentence not verbatim in article: " + x[:60])
            else: p.append("source title not an article in the set: " + a)
            c = copied(f["fact"], st)
            if c > 9: p.append(f"copies {c} words in a row (max 9)")
            tk = re.findall(r"\b\d[\d,]*\b|\b[A-Z][a-zA-Z'’]+\b", both)
            flat = st.replace(",", "")
            miss = sorted({t for t in tk if t not in STOP and t.replace(",", "") not in flat and t.rstrip("'s").replace("’s", "") not in st})
            if miss: p.append("not in saved source: " + ", ".join(miss))
        if f.get("score", 0) >= 9: n9 += 1
        for k in ("id", "kind", "score", "place", "points", "line", "fact", "source", "year", "topic", "area"):
            if k not in f: p.append("missing key " + k)
        if p: print(f["id"], "::", "; ".join(p))
    print(f"{len(facts)} cards, {n9} scored 9+ (max {len(facts)//5})")
