"""Coverage map (30 Nov): where Forn's facts are, over Greater London, so the gaps show.
Usage (repo root): python3 -I tools/coverage/coverage.py
Writes notes/coverage.png (1km squares, shipped in off-black, waiting batches in grey) and notes/coverage.md
(facts per borough and per ring from Charing Cross, shipped and with waiting batches). Free, no network."""
import json, glob, math, collections
from shapely.geometry import shape, Point
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, GREY, LINE = "#1A1A1A", "#9A9A9A", "#D6D6D6"
CX = (51.5080, -0.1281)  # Charing Cross
def km(a, b): return math.hypot((a[0]-b[0])*111.32, (a[1]-b[1])*111.32*math.cos(math.radians(a[0])))

boros = [(f["properties"]["name"], shape(f["geometry"])) for f in json.load(open("tools/candidates/london_boroughs.geojson"))["features"]]
def borough(lat, lng):
    p = Point(lng, lat)
    for n, g in boros:
        if g.contains(p): return n
    return None

shipped = json.load(open("app/src/main/assets/spots.json"))
shipped_ids = {f["id"] for f in shipped}
waiting = []   # drafted area files not shipped yet
for p in sorted(glob.glob("content/facts/london-*area*.json")):
    waiting += [f for f in json.load(open(p)) if f["id"] not in shipped_ids]
def first(f): return f["points"][0][:2]

rows = collections.defaultdict(lambda: [0, 0])
for f in shipped: rows[borough(*first(f))][0] += 1
for f in waiting: rows[borough(*first(f))][1] += 1
area = {n: g.area * (111.32**2) * math.cos(math.radians(51.5)) for n, g in boros}

RINGS = [(0, 2), (2, 5), (5, 10), (10, 15), (15, 20), (20, 30)]
ring = collections.defaultdict(lambda: [0, 0])
for i, fs in enumerate((shipped, waiting)):
    for f in fs:
        if borough(*first(f)) is None and km(first(f), CX) > 30: continue
        d = km(first(f), CX)
        for a, b in RINGS:
            if a <= d < b: ring[(a, b)][i] += 1

out = ["# Coverage (built by tools/coverage/coverage.py)", "",
       f"{len(shipped)} shipped, {len(waiting)} drafted and not shipped. Map: notes/coverage.png (off-black = shipped, grey = waiting).", "",
       "## By borough (first point of each fact)", "", "| Borough | Shipped | With waiting | Per 10 km² with waiting |", "|---|---|---|---|"]
for n, _ in sorted(boros, key=lambda b: -(rows[b[0]][0] + rows[b[0]][1])):
    s, w = rows[n]
    out.append(f"| {n} | {s} | {s+w} | {10*(s+w)/area[n]:.1f} |")
out.append(f"| Outside Greater London | {rows[None][0]} | {sum(rows[None])} | |")
out += ["", "## By ring from Charing Cross", "", "| Ring | Shipped | With waiting | Per km² with waiting |", "|---|---|---|---|"]
for a, b in RINGS:
    s, w = ring[(a, b)]; ar = math.pi * (b*b - a*a)
    out.append(f"| {a} to {b}km | {s} | {s+w} | {(s+w)/ar:.2f} |")
empty = [n for n, _ in boros if sum(rows[n]) == 0]
out += ["", "Boroughs with nothing shipped or waiting: " + (", ".join(sorted(empty)) or "none") + "."]
open("notes/coverage.md", "w").write("\n".join(out) + "\n")

fig, ax = plt.subplots(figsize=(10, 8), dpi=160)
for n, g in boros:
    for poly in (g.geoms if g.geom_type == "MultiPolygon" else [g]):
        x, y = poly.exterior.xy
        ax.plot(x, y, color=LINE, lw=0.6)
def plot(fs, c, z):
    xs = [p[1] for f in fs for p in f["points"]]; ys = [p[0] for f in fs for p in f["points"]]
    ax.scatter(xs, ys, s=9, c=c, zorder=z, linewidths=0)
plot(waiting, GREY, 2); plot(shipped, INK, 3)
for a, b in RINGS[1:]:
    t = [i * math.pi / 90 for i in range(181)]
    ax.plot([CX[1] + b / (111.32 * math.cos(math.radians(CX[0]))) * math.cos(v) for v in t],
            [CX[0] + b / 111.32 * math.sin(v) for v in t], color=LINE, lw=0.5, ls=(0, (2, 3)))
ax.set_xlim(-0.53, 0.35); ax.set_ylim(51.28, 51.70); ax.set_aspect(1 / math.cos(math.radians(51.5)))
ax.axis("off")
ax.text(-0.52, 51.69, "Forn coverage", color=INK, fontsize=14, fontweight="semibold", va="top")
ax.text(-0.52, 51.672, f"{len(shipped)} shipped (off-black), {len(waiting)} waiting (grey); rings 5, 10, 15, 20, 30km from Charing Cross",
        color=INK, fontsize=8, va="top")
fig.patch.set_facecolor("white")
fig.savefig("notes/coverage.png", bbox_inches="tight", facecolor="white")
print("\n".join(out))
