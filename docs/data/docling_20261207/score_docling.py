"""Score the Docling readings with the panelread scorer (pre-registration: ../docling_prereg_20261207.md).

    python -X utf8 docs/data/docling_20261207/score_docling.py
"""
from __future__ import annotations

import importlib.util
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
PANEL = HERE.parent / "panelread_20261021"
spec = importlib.util.spec_from_file_location("panel_score", PANEL / "score.py")
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)


def load(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def main() -> None:
    refs = {k: v for k, v in load(PANEL / "references.json").items() if not k.startswith("_")}
    q, g, d = (load(PANEL / "readings_qwen3.6_27b.json"), load(PANEL / "readings_gemma4_31b.json"),
               load(HERE / "readings_docling.json"))
    tess = S.tesseract_text()

    def text(src, stem, arm):
        return (src.get(stem, {}).get(arm) or {}).get("text")

    arms = {"T": lambda s: tess.get(s), "Q-page": lambda s: text(q, s, "page"),
            "G-page": lambda s: text(g, s, "page"), "D-full": lambda s: text(d, s, "full"),
            "D-ocr": lambda s: text(d, s, "ocr"), "D-table": lambda s: text(d, s, "table")}
    res = {"blocks": {}, "pooled": {}, "notext": {}, "map": {}, "flags": {}}
    pooled: dict = {}
    keys = ("n_ref", "n_ref_num", "right", "wrong", "deleted", "errors", "num_matched",
            "wrong_nums", "cer_num", "cer_den")
    for stem, ref in refs.items():
        st = ref["stratum"]
        if st == "excluded":
            continue
        for arm, get in arms.items():
            t = get(stem)
            if t is None:
                continue
            if st == "notext":
                res["notext"].setdefault(arm, {})[stem] = len(S.model_tokens(t))
            elif st == "map":
                res["map"].setdefault(arm, {})[stem] = S.bag(t, ref["text"])
            else:
                s = S.block_score(t, ref["text"])
                res["blocks"].setdefault(stem, {})[arm] = {k: v for k, v in s.items() if k not in ("tokens", "labels")}
                for key in (st, "table+panel"):
                    P = pooled.setdefault((key, arm), Counter())
                    for k in keys:
                        P[k] += s[k]
                    P["blocks"] += 1
    for (st, arm), P in sorted(pooled.items()):
        res["pooled"][f"{st}/{arm}"] = dict(P, wer=round(P["errors"] / max(1, P["n_ref"]), 4),
                                            cer=round(P["cer_num"] / max(1, P["cer_den"]), 4),
                                            num_recall=round(P["num_matched"] / max(1, P["n_ref_num"]), 4))
    # flags, both directions, pooled and per stratum
    for marm, sarm in (("Q-page", "D-full"), ("D-full", "Q-page")):
        F: dict = {}
        for stem, ref in refs.items():
            st = ref["stratum"]
            if st not in ("table", "panel"):
                continue
            mt, stt = arms[marm](stem), arms[sarm](stem)
            if mt is None or stt is None:
                continue
            s = S.block_score(mt, ref["text"])
            f = S.flags(s["tokens"], stt)
            for key in (st, "table+panel"):
                C = F.setdefault(key, Counter())
                C["blocks"] += 1
                for tok, lab, fl in zip(s["tokens"], s["labels"], f):
                    if lab == "wrong":
                        C["wrong"] += 1; C["wrong_flagged"] += fl
                        if S.is_num(tok):
                            C["wrong_num"] += 1; C["wrong_num_flagged"] += fl
                    elif lab == "right":
                        C["right"] += 1; C["right_flagged"] += fl
        for key, C in F.items():
            catch = C["wrong_flagged"] / C["wrong"] if C["wrong"] else None
            nc = C["wrong_num_flagged"] / C["wrong_num"] if C["wrong_num"] else None
            fa = C["right_flagged"] / C["right"] if C["right"] else None
            ok = bool(catch is not None and catch >= 0.90 and (nc is None or nc == 1.0)
                      and fa is not None and fa <= 0.25)
            res["flags"][f"{marm} vs {sarm} / {key}"] = dict(
                C, catch=catch and round(catch, 3), num_catch=nc and round(nc, 3),
                false_alarm=fa and round(fa, 3), meets_bar=ok)
    (HERE / "scores_docling.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print("POOLED stratum/arm: blocks WER CER num_recall wrong_nums")
    for k, v in res["pooled"].items():
        print(f"  {k:22s} {v['blocks']:3d} {v['wer']:.3f} {v['cer']:.3f} {v['num_recall']:.3f} {v['wrong_nums']}")
    print("NOTEXT tokens:", res["notext"])
    print("MAP hits:", {a: {s: (b['hit'], b['n_model'], b['n_ref']) for s, b in m.items()} for a, m in res["map"].items()})
    for k, v in res["flags"].items():
        print(f"  {k:38s} catch {v['catch']} num {v['num_catch']} fa {v['false_alarm']} bar {v['meets_bar']}"
              f" (wrong {v['wrong']}, nums {v.get('wrong_num', 0)}, right {v['right']})")
    print("PER BLOCK WER (errors/n_ref): T Q G D-full D-ocr D-table")
    for stem, a in res["blocks"].items():
        print(f"  {stem:26s} " + "  ".join(
            f"{x}:{a[x]['errors']}/{a[x]['n_ref']}" if x in a else f"{x}:-" for x in arms))


if __name__ == "__main__":
    main()
