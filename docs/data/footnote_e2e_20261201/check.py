"""Find the footnote block in each job and test whether its words reach the HTML."""
import json, re, sys, html
from pathlib import Path

ROOT = Path(r"W:\temp\claude\footnote_e2e_20261201")
WORDS = ["Spalding", "Eastern", "Exchange", "Finance"]
out = {}
for name in sys.argv[1:]:
    job = ROOT / name
    r = {}
    # Stage 04/05: the block on the left page containing the footnote words
    ocr = json.loads((job / "page_001" / "05_ocr" / "ocr.json").read_text(encoding="utf-8"))
    hits = []
    def walk(o, path=""):
        if isinstance(o, dict):
            ws = o.get("words")
            if isinstance(ws, list) and ws and isinstance(ws[0], dict) and "text" in ws[0]:
                txt = " ".join(w.get("text", "") for w in ws)
                if "Spalding" in txt or "Eastern Exchange" in txt:
                    hits.append({"path": path, "type": o.get("type") or o.get("btype"),
                                 "bbox": o.get("bbox"), "text": txt[:200]})
            for k, v in o.items():
                walk(v, f"{path}/{k}")
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, f"{path}[{i}]")
    walk(ocr)
    r["stage05_blocks"] = hits
    doc = json.loads((job / "document.json").read_text(encoding="utf-8"))
    r["strip_page_numbers"] = (doc.get("settings") or {}).get("strip_page_numbers")
    dhits = []
    for pg in doc.get("pages", []):
        for bl in pg.get("blocks", []):
            txt = " ".join(w.get("text", "") for w in bl.get("words", []))
            if "Spalding" in txt or "Eastern" in txt:
                dhits.append({"page": pg.get("page_id") or pg.get("id"), "type": bl.get("type"),
                              "deleted": bl.get("deleted"), "text": txt[:200]})
    r["document_blocks"] = dhits
    raw = (job / "render" / "page.html").read_text(encoding="utf-8")
    raw = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", raw)
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))
    r["html_words"] = {w: (w in text) for w in WORDS}
    i = text.find("Spalding")
    r["html_context"] = text[max(0, i - 80): i + 160] if i >= 0 else None
    pdf = job / "render" / "page.pdf"
    r["pdf_exists"] = pdf.exists()
    out[name] = r
print(json.dumps(out, indent=1, ensure_ascii=False))
