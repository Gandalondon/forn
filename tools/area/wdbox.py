import json,sys,urllib.request,urllib.parse
from shapely.geometry import shape, Point
name, s,w,n,e, out = sys.argv[1], *map(float,sys.argv[2:6]), sys.argv[6]
boro=[shape(f["geometry"]) for f in json.load(open("tools/candidates/london_boroughs.geojson"))["features"] if f["properties"]["name"]==name][0]
q=f"""SELECT ?item ?title ?c ?typeLabel WHERE {{
 SERVICE wikibase:box {{ ?item wdt:P625 ?c. bd:serviceParam wikibase:cornerSouthWest "Point({w} {s})"^^geo:wktLiteral. bd:serviceParam wikibase:cornerNorthEast "Point({e} {n})"^^geo:wktLiteral. }}
 ?a schema:about ?item; schema:isPartOf <https://en.wikipedia.org/>; schema:name ?title.
 OPTIONAL {{ ?item wdt:P31 ?type. ?type rdfs:label ?typeLabel. FILTER(lang(?typeLabel)='en') }}
}}"""
req=urllib.request.Request("https://query.wikidata.org/sparql?format=json&query="+urllib.parse.quote(q),headers={"User-Agent":"forn-area/1.0 (hello@getforn.app)"})
r=json.load(urllib.request.urlopen(req,timeout=120))["results"]["bindings"]
res={}
import re
for b in r:
    lng,lat=map(float,re.findall(r"-?\d+\.?\d*",b["c"]["value"])[:2])
    if not boro.contains(Point(lng,lat)): continue
    t=b["title"]["value"]; x=res.setdefault(t,{"title":t,"lat":lat,"lng":lng,"qid":b["item"]["value"].rsplit('/',1)[1],"types":set()})
    if "typeLabel" in b: x["types"].add(b["typeLabel"]["value"])
for x in res.values(): x["types"]=sorted(x["types"])
json.dump(sorted(res.values(),key=lambda x:x["title"]),open(out,"w"),indent=0)
print(name,len(res))
