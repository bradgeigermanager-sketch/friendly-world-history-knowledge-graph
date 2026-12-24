import json, sys
from pathlib import Path
D=Path(__file__).resolve().parents[1]/"data"
def load(n):
    return json.loads((D/n).read_text(encoding="utf-8"))
nodes,edges,claims,sources=(load(n) for n in ("nodes.json","edges.json","claims.json","sources.json"))
errors=[]
def ids(items,label):
    values=[x.get("id") for x in items]
    if None in values or len(values)!=len(set(values)): errors.append(f"Missing or duplicate {label} IDs")
    return set(values)
ni,ei,ci,si=ids(nodes,"node"),ids(edges,"edge"),ids(claims,"claim"),ids(sources,"source")
for edge in edges:
    for endpoint in ("from","to"):
        if edge.get(endpoint) not in ni: errors.append(f"{edge.get('id')}: unresolved {endpoint}")
for label,items in (("node",nodes),("edge",edges),("claim",claims)):
    for item in items:
        for cid in item.get("claim_ids",[]):
            if cid not in ci: errors.append(f"{label} {item.get('id')}: unresolved claim {cid}")
        for sid in item.get("source_ids",[]):
            if sid not in si: errors.append(f"{label} {item.get('id')}: unresolved source {sid}")
for claim in claims:
    if claim.get("status")=="published" and not claim.get("source_ids"): errors.append(f"Published claim without source: {claim['id']}")
for source in sources:
    if not str(source.get("url","")).startswith("https://"): errors.append(f"Invalid source URL: {source.get('id')}")
if errors:
    print("\n".join("ERROR: "+e for e in errors)); sys.exit(1)
print(f"OK: {len(nodes)} nodes, {len(edges)} edges, {len(claims)} claims, {len(sources)} sources")
