"""Score docs/data/furniture_prose_prereg_20261201.md over the floor runs.

usage: score.py <run_dir> <summary_json_out>
A furniture record is REAL TEXT iff its box equals a GT-matched block's box
(match_bbox); GT furniture lives in `stripped` and is never matched.
"""
import glob, json, os, sys

run_dir, out = sys.argv[1], sys.argv[2]
files = sorted(f for f in glob.glob(os.path.join(run_dir, "lo_*.json")))
real_before = []      # real text typed page_number before the pass (G0)
real_after = []       # ... after (G1)
real_header = []      # real text typed header (reported)
fn1 = []              # en_coins_01 FN1 per run (G2)
unmatched_pn = 0
unmatched_retyped = []  # G3
retyped_runs = set()
lex = set()
for f in files:
    run = os.path.basename(f)[3:-5]
    d = json.load(open(f, encoding="utf-8"))
    for s in d["subpages"]:
        det = s.get("stage05_detail") or {}
        lex.add(tuple(det.get("furniture_lexicons", [])))
        box2gt = {tuple(v): k for k, v in s["match_bbox"].items()}
        for r in det.get("furniture", []):
            gid = box2gt.get(tuple(r["bbox"]))
            rec = {"run": run, "sub": s["name"], "gt": gid, **r}
            if r["before"] != r["after"]:
                retyped_runs.add(run)
            if gid is not None:
                if r["before"] == "page_number":
                    real_before.append(rec)
                if r["after"] == "page_number":
                    real_after.append(rec)
                if r["before"] == "header":
                    real_header.append(rec)
            elif r["before"] == "page_number":
                unmatched_pn += 1
                if r["after"] != "page_number":
                    unmatched_retyped.append(rec)
        if d["image_id"] == "en_coins_01" and "FN1" in s["match_bbox"]:
            box = tuple(s["match_bbox"]["FN1"])
            t = next((r["after"] for r in det.get("furniture", [])
                      if tuple(r["bbox"]) == box), None)
            fn1.append({"run": run, "furniture_after": t,
                        "type_ok": s["type_ok"].get("FN1")})

frac = len(unmatched_retyped) / max(1, unmatched_pn)
summary = {
    "n_runs": len(files), "lexicons": sorted(lex),
    "G0_real_text_hidden_before": len(real_before),
    "G0_pass": len(real_before) > 0,
    "G1_real_text_hidden_after": len(real_after),
    "G1_pass": len(real_after) == 0,
    "G2_fn1_runs": len(fn1),
    "G2_fn1_still_page_number": sum(1 for x in fn1 if x["furniture_after"] == "page_number"),
    "G2_pass": all(x["furniture_after"] != "page_number" for x in fn1),
    "G3_unmatched_page_number": unmatched_pn,
    "G3_unmatched_retyped": len(unmatched_retyped),
    "G3_fraction": round(frac, 4),
    "G3_pass": frac <= 0.10,
    "runs_with_a_retype": sorted(retyped_runs),
    "real_before": real_before, "real_after": real_after,
    "real_header_reported": real_header,
    "unmatched_retyped": unmatched_retyped, "fn1": fn1,
}
json.dump(summary, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in summary.items():
    if not isinstance(v, list) or k in ("lexicons",):
        print(k, v)
print("runs_with_a_retype", len(retyped_runs))
for r in real_before:
    print("REAL-BEFORE", r["run"], r["sub"], r["gt"], r["after"], r["text"][:70])
for r in real_after:
    print("REAL-AFTER ", r["run"], r["sub"], r["gt"], r["text"][:70])
for r in unmatched_retyped:
    print("FURN-RETYPED", r["run"], r["sub"], r["text"][:70])
for r in real_header:
    print("REAL-HEADER", r["run"], r["sub"], r["gt"], r["text"][:70])
