"""Read the panelread blocks with Granite Docling V2 2B (pre-registration: ../docling_prereg_20261207.md).

Run with the isolated venv (transformers >= 5.23):
    W:\\temp\\claude\\docling\\venv\\Scripts\\python.exe -X utf8 docs/data/docling_20261207/read.py

Writes readings_docling.json next to this file: {stem: {arm: {raw, text, seconds}}}.
Resumable. Arms: full = "<doclang>", ocr = "<doclang> [<ocr>]", table = "<doclang> [<table>]" (tables only).
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

import torch
from PIL import Image
from transformers import AutoModelForImageTextToText, AutoProcessor

HERE = Path(__file__).parent
PANEL = HERE.parent / "panelread_20261021"
MODEL = "ibm-granite/granite-docling-v2-2b"
PROMPTS = {"full": "<doclang>", "ocr": "<doclang> [<ocr>]", "table": "<doclang> [<table>]"}


def extract(raw: str) -> str:
    """Mechanical text extraction fixed in the pre-registration: drop tags and location tokens,
    row/element ends become line breaks, nothing is corrected."""
    s = re.sub(r"<(nl|/[a-z_]+)\s*/?>", "\n", raw)
    s = re.sub(r"<[^>]*>", " ", s)
    s = re.sub(r"[ \t]+", " ", s)
    return "\n".join(l.strip() for l in s.splitlines() if l.strip())


def main() -> None:
    refs = json.loads((PANEL / "references.json").read_text(encoding="utf-8"))
    man = {e["stem"]: e for e in json.loads((PANEL / "crops_manifest.json").read_text(encoding="utf-8"))}
    out_path = HERE / "readings_docling.json"
    out = json.loads(out_path.read_text(encoding="utf-8")) if out_path.exists() else {}
    processor = AutoProcessor.from_pretrained(MODEL)
    model = AutoModelForImageTextToText.from_pretrained(MODEL, dtype=torch.bfloat16, device_map="cuda", use_kernels=False)
    for stem, ref in refs.items():
        if stem.startswith("_") or ref["stratum"] == "excluded":
            continue
        image = Image.open(PANEL / man[stem]["page_read"]).convert("RGB")
        for arm, prompt in PROMPTS.items():
            if arm == "table" and ref["stratum"] != "table":
                continue
            if arm in out.get(stem, {}):
                continue
            t = time.time()
            msgs = [{"role": "user", "content": [{"type": "image", "image": image},
                                                 {"type": "text", "text": prompt}]}]
            inputs = processor.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True,
                                                   return_dict=True, return_tensors="pt"
                                                   ).to(model.device, dtype=torch.bfloat16)
            gen = model.generate(**inputs, max_new_tokens=16384, do_sample=False)
            raw = processor.decode(gen[0, inputs["input_ids"].shape[1]:], skip_special_tokens=False)
            raw = raw.removesuffix(processor.tokenizer.eos_token)
            out.setdefault(stem, {})[arm] = {"raw": raw, "text": extract(raw),
                                             "seconds": round(time.time() - t, 1),
                                             "new_tokens": int(gen.shape[1] - inputs["input_ids"].shape[1])}
            out_path.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
            print(stem, arm, out[stem][arm]["seconds"], "s", repr(out[stem][arm]["text"][:70]), flush=True)


if __name__ == "__main__":
    main()
