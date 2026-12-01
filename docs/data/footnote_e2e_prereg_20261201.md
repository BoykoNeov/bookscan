# Pre-registration — does the footnote reach the rendered page on a trimmed frame? (2026-12-01)

Follows RESULTS 2026-11-12 (re-read row + correction clause): on all 6
model-free trims of `en_coins_01` the left page's footnote line (GT `FN1`,
"Spalding … Eastern Exchange Currency and Finance") is boxed by the detector as
`page_number`; by the code, Stage 08 leaves page numbers out by default. That
was read from code and the eval, which stops before Stage 08. This run checks
it end to end. Written before any run.

**Population.** One photograph, `testset/en_coins_01.jpg`. Two runs:
- **uncut (control):** `find_book` as shipped (it abstains: whole frame).
- **B4:** 4 px off the bottom of the upright frame, injected exactly as
  `framing_floor_20261021/floor_probe.py` (hand-built rectangle, applied,
  no model, no pad). The frame size the pipeline's Stage 02 sees is logged and
  must be 4000 × 3000 like the eval's upright frame, otherwise the run is void
  (a different frame is a different trim).

Each run: `pipeline.run_all` (Stages 00–06, `--mode flag`), then Stage 07
assemble and Stage 08 render, all on today's `config.yaml`, in scratch jobs
outside the repo.

**Reproduction precondition (checked first, both must hold, else report the
mismatch and stop):** the block holding the footnote words on the left page is
typed `footnote` uncut and `page_number` on B4.

**Test.** Search words `Spalding`, `Eastern`, `Exchange`, `Finance`, after
removing HTML tags and collapsing whitespace, in `render/page.html` (and the
PDF text if a PDF is produced). Also look up the block in `document.json`.
- **Confirmed** if the words are in `document.json` in both runs, found in the
  uncut HTML, and absent from the B4 HTML.
- **Not confirmed** otherwise, stated as which part failed.

**Cause check.** In the B4 scratch job only, set the document's
`strip_page_numbers` to false and re-run Stage 08 alone. If the words then
appear, the stripping is the cause.

No fix is built in this session.
