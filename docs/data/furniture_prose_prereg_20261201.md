# Pre-registration — real text hidden as a "page number": a dictionary-word rule (2026-12-01)

Written before the rule is coded and before any graded run exists.

## The question

Stage 04 calls every box the detector puts in its catch-all "abandon" class a
page number when it sits in the bottom fifth of the page (`_map_abandon`), and
Stage 08 hides page numbers by default. Real text is lost this way: the coin
book's footnote on every 4 px bottom trim of `en_coins_01` (RESULTS 2026-11-12,
2026-12-01), and in the owner's documents the coin footnote (one footnote,
photographed 4 times) and the climbing guide's foreword sign-off (census
2026-12-01). Does one rule — **a "page number" block holding at least 2
dictionary words is retyped FOOTNOTE** — bring that text back without
printing page furniture?

## Scope: page numbers only. Headers are BLOCKED ON DATA

The 3 hidden route titles (header census 2026-12-01) are not addressed. The
only cue that separated them on the census — a real running header repeats on
other pages — was checked the same day and is void: the 4 coin "pages" in the
owner's two coin jobs are repeat photographs of one printed page (every one
carries Fig. 172, "156"/"157" and the same citation), so the repetition is the
photography, and every header positive is in one book and every negative in the
other. A header rule needs a second book's running headers on distinct pages.

## The rule (fixed now)

`pipeline/furniture_text.py`, a Stage 05 pass after the block-language label
and before the table grid. For each block typed `page_number`: tokens are the
block's word texts through `block_lang.vote_tokens(min_len=4)` (normalized, at
least 4 characters, at least one letter); a token counts if **any** loaded
target-language dictionary accepts it (`engines.easyocr.lexicon`: bul, deu,
eng, ita — the same map de-hyphenation and the language label read). **At least
2 counted tokens ⇒ type becomes `footnote`.** Nothing else changes: no word,
box or order. `header` blocks are never touched.

- Why FOOTNOTE: it prints (smaller); a wrong call costs a font size, never a
  sentence (the same argument as `rescued_type.py`).
- Why a dictionary count and not a word count: "pr ME wen. alpinverlag at" is
  already 5 tokens of noise.
- **Design set, now spent:** the 57 page-number blocks of the census
  (`pagenumber_census_20261201/`). On it the 5 real-text blocks count 2, 2, 2,
  2, 14 and the 52 furniture blocks count 0 or 1 (two at 1: "jinn", "erlag").
  The threshold 2 was read off this set; the margin is one word. These blocks
  do not grade the rule.
- **Fresh clone:** with no `models/lexicons/` no dictionary loads, the pass
  does nothing, and page numbers are hidden exactly as before. Stated in
  `meta.json` per page (`furniture_text.lexicons`).
- Config: `furniture_text: {enabled: true, min_words: 2, min_len: 4}`.

## Graded population (held out)

The framing floor's 75 runs (`framing_floor_20261021/run_all.sh`, all 8
block-GT rows, same trims, same probe), re-run on today's code with the pass
wired into `tools/layout_order_eval`'s Stage 05 replay after `block_reocr`,
exactly where it sits in production relative to the passes the eval replays.
Each run records every detected `page_number` and `header` block **before and
after** the pass, with its text and the GT block it matches (if any). The
before column is the control: the pass's only effect is the type field, so
the same run gives both arms.

A detected block "is real text" if it is matched to a GT `reading_order` block
(GT furniture lives in each subpage's `stripped` list and is never matched).

## Gates (all must pass to ship ON)

- **G0 control (gate must be failable):** before the pass, at least one run
  has real text typed `page_number` (expected: `en_coins_01` FN1 on its bottom
  trims). If zero, the population cannot test the rule; no verdict.
- **G1 zero real text hidden as a page number:** after the pass, matched
  real-text blocks typed `page_number` = **0** across all 75 runs.
- **G2 the footnote:** `en_coins_01` FN1 is not typed `page_number` on every
  run where it is matched.
- **G3 furniture stays hidden:** of the unmatched detected `page_number` blocks
  (furniture or junk), at most **10 %** across all runs are retyped, and each
  one retyped is listed with its text for a look.
- **G4 nothing else moves:** every other graded column of the eval (segmentation,
  type accuracy except the retyped blocks, tau, pairs, wrong pairs) is
  identical to the before-arm by construction; checked by diffing the stats
  with the pass's retypes excluded. A difference voids the run.

Reported, not gated: real text typed `header` before/after (expected unchanged —
the pass does not touch headers); what the rule does on the design set.

**If a gate fails** the pass ships OFF and the row says which gate and which
blocks; the threshold is not retuned on this population.
