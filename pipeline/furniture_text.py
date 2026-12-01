"""Real text the layout stage called a "page number" — retype it so it prints.

WHY. Stage 04 maps the detector's catch-all "abandon" class by position alone
(``stage04_layout._map_abandon``): bottom fifth of the page -> PAGE_NUMBER, and
Stage 08 hides page numbers by default. So a footnote or a closing paragraph
that the detector boxes as "abandon" is deleted from the PDF. Measured: the
coin book's footnote on every 4 px bottom trim of ``en_coins_01`` (RESULTS
2026-12-01), and in the owner's documents the coin footnote and the climbing
guide's foreword sign-off (census 2026-12-01).

THE RULE. A PAGE_NUMBER block holding at least ``min_words`` tokens (each at
least ``min_len`` characters, at least one letter, normalized as the language
label normalizes them) that ANY loaded target-language dictionary accepts is
retyped FOOTNOTE. Nothing else changes — no word, box or order.

- FOOTNOTE, not PARAGRAPH: it prints, only smaller. A wrong call costs a font
  size and never a sentence (same argument as ``rescued_type.py``).
- A dictionary count, not a word count: OCR noise in a footer is already five
  tokens ("pr ME wen. alpinverlag at") and a worse photo makes six.
- HEADER is never touched. The one cue that separated route-page titles from
  running headers (repetition across pages) came from repeat photographs of
  one page; it is blocked on data (prereg 2026-12-01).
- No dictionary loaded (a fresh clone has no ``models/lexicons/``) => the pass
  does nothing and page numbers are hidden exactly as before.

Pre-registration: ``docs/data/furniture_prose_prereg_20261201.md``. The
threshold was read off the census (design set, margin one word); it is graded
on the framing floor's held-out runs.
"""
from __future__ import annotations

from dataclasses import dataclass

from pipeline import block_lang as BL
from pipeline.page_model import Block, BlockType

DEFAULTS = {"enabled": True, "min_words": 2, "min_len": 4}


@dataclass
class FurnitureNote:
    block_id: int
    n_words: int
    dict_words: list[str]
    retyped: bool


def resolve_params(cfg: dict) -> dict:
    p = dict(DEFAULTS)
    for k, v in ((cfg.get("furniture_text", {}) or {}).items()):
        if k in p:
            p[k] = bool(v) if k == "enabled" else type(DEFAULTS[k])(v)
    return p


def dictionary_words(texts: list[str], lexicons: dict[str, object],
                     min_len: int) -> list[str]:
    """The block's tokens that some target-language dictionary accepts."""
    return [t for t in BL.vote_tokens(texts, min_len)
            if any(t in lex for lex in lexicons.values())]


def retype_prose_page_numbers(blocks: list[Block], lexicons: dict[str, object],
                              p: dict | None = None
                              ) -> tuple[list[Block], list[FurnitureNote]]:
    """Retype PAGE_NUMBER blocks that read as prose to FOOTNOTE, in place.

    Returns the same list and one note per PAGE_NUMBER block examined (retyped
    or not), so a run records what the rule saw. Inert without dictionaries.
    """
    p = {**DEFAULTS, **(p or {})}
    notes: list[FurnitureNote] = []
    if not p["enabled"] or not lexicons:
        return blocks, notes
    for blk in blocks:
        if blk.type != BlockType.PAGE_NUMBER:
            continue
        hits = dictionary_words([w.text for w in blk.words], lexicons,
                                int(p["min_len"]))
        retype = len(hits) >= int(p["min_words"])
        if retype:
            blk.type = BlockType.FOOTNOTE
        notes.append(FurnitureNote(block_id=blk.id, n_words=len(blk.words),
                                   dict_words=hits, retyped=retype))
    return blocks, notes
