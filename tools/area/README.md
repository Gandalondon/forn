# Area run kit (2 Dec 2026, nightly run 6)

How Camden and Croydon were written; reuse for the next areas. Work in a scratch folder (S below), not the repo.

1. Articles: `python3 -I tools/area/wdbox.py "<Borough>" S W N E S/<b>-wd.json` (repo root) lists every Wikidata item with an English Wikipedia article and a point inside the borough polygon. Wikipedia's API (gather.py) answered 429 all night on 2 Dec; this route doesn't use it.
2. Filter to S/<b>-keep.json (drop schools, wards, constituencies, tram stops, organisations, titles already used as a shipped source), split titles into S/raw-<b>-0..3/titles.txt and run `python3 -I tools/area/raw2.py` in each folder (raw.py plus a retry on redirects, which crashed on 429).
3. Copy art.py and BRIEF.md into S, set the patch latitude cuts in art.py's inpatch(), fill BRIEF.md's PATCH, TARGET, PREFIX, AREA, SHIPPED and SCRATCH per patch, one writer agent per patch. Writers run `art.py <patch> list|show|check`. Give each writer its own working folder (two shared a temp file on 2 Dec).
4. Merge to content/facts/london-<b>-areaN.json and sources-london-<b>-areaN.json, add both to AREAS and EXPECT in tools/pipeline/checks.py, then the gate (lint, checks --coords, blind read without the line).
