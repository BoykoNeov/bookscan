"""Diff pass-on vs pass-off runs, ignoring the furniture record and the retyped blocks' type cells.
usage: g4diff.py <on_dir> <off_dir>"""
import glob, json, os, sys
on_dir, off_dir = sys.argv[1:3]
bad = 0
for f in sorted(glob.glob(os.path.join(off_dir, "lo_*.json"))):
    a = json.load(open(os.path.join(on_dir, os.path.basename(f)), encoding="utf-8"))
    b = json.load(open(f, encoding="utf-8"))
    for sa, sb in zip(a["subpages"], b["subpages"]):
        box2gt = {tuple(v): k for k, v in sa["match_bbox"].items()}
        retyped = {box2gt.get(tuple(r["bbox"])) for r in sa["stage05_detail"]["furniture"]
                   if r["before"] != r["after"]}
        for k in sa:
            if k in ("stage05_detail",):
                continue
            va, vb = sa[k], sb.get(k)
            if k in ("type_ok", "type_ok_parser") and isinstance(va, dict):
                va = {g: v for g, v in va.items() if g not in retyped}
                vb = {g: v for g, v in vb.items() if g not in retyped}
            if k in ("type_acc",):
                continue  # derived from type_ok; checked through type_ok above
            if va != vb:
                bad += 1; print("DIFF", os.path.basename(f), sa["name"], k, str(va)[:80], "|", str(vb)[:80])
        da = {k: v for k, v in sa["stage05_detail"].items() if not k.startswith("furniture")}
        db = {k: v for k, v in sb["stage05_detail"].items() if not k.startswith("furniture")}
        if da != db:
            ks = [k for k in da if da[k] != db.get(k)]
            # real_blocks carries types: allow only the retyped boxes to differ
            if ks == ["real_blocks"]:
                ra = [x for x in da["real_blocks"]]; rb = [x for x in db["real_blocks"]]
                diffs = [(x, y) for x, y in zip(ra, rb) if x != y]
                if all(x["bbox"] == y["bbox"] and x["type"] == "footnote" and y["type"] == "page_number"
                       and {**x, "type": 0} == {**y, "type": 0} for x, y in diffs) and len(ra) == len(rb):
                    continue
            bad += 1; print("DIFF", os.path.basename(f), sa["name"], "stage05_detail", ks)
print("G4 differences:", bad)
