# Pre-registration — does IBM Granite Docling V2 2B read the owner's tables and panels better than the local models we have?

Written 2026-12-07, committed before Docling reads any block. The owner saw a post about
the model and said "test it".

## Why

The book loses text in its **tables** and **panels**. On 2026-10-21 `qwen3.6:27b` read
them about 10x better than Tesseract but misread printed numbers (¾ as ¼) and no second
opinion flagged those mistakes (OPEN_PROBLEMS P2a). Granite Docling V2 2B
(`ibm-granite/granite-docling-v2-2b`, Apache 2.0) is a purpose-built page reader that is
much smaller than qwen/gemma and claims 95.8 % content accuracy on 20,502 clean pages.
Two questions: (1) does it read these blocks as well as qwen does, and (2) because it is
a *different kind of model* (different training, not a general chat model), do its
mistakes differ from qwen's, so that disagreement with qwen could be a mistake flag.

What the model card says, so it is on record (README read 2026-12-07): languages listed
are en zh ja ko ar de es fr it nl pl pt — **Bulgarian is not listed**. It accepts only the
prompt `<doclang>` or task prompts like `<doclang> [<ocr>]`; it "does not follow free-form
instructions", so the "do not correct, do not translate, say NO TEXT" instructions our
prompt gives qwen cannot be given. An empty page returns `<doclang></doclang>`.

## Population and references (fixed, reused unchanged)

The 28 blocks of `docs/data/panelread_20261021/` (references in `references.json`,
excluded rows stay excluded, same strata: 6 table, 14 panel, 2 map, 4 notext, 2
excluded). Inputs: `crops/<stem>__pagepad.jpg` (the shipped flattened page, block box +
4 % per side), **unmodified** (not downscaled to 1600 px as for the Ollama models: the
model's own preprocessor decides the size). Close-up crops are NOT used in this test.
The scorer `score.py` is reused; only the extraction step below is new.

## Reader arms (fixed)

Run in a separate virtualenv under `W:\temp\claude\docling\venv` (the model needs
`transformers>=5.23`; the project has 5.12.1 and is not touched). bfloat16, CUDA, greedy
(`do_sample=False`), `max_new_tokens=16384`, decode with `skip_special_tokens=False`.

- **D-full**: prompt `<doclang>`. The model's headline setting. **Primary arm.** All 26 scored blocks.
- **D-ocr**: prompt `<doclang> [<ocr>]` (text only, no layout). All 26.
- **D-table**: prompt `<doclang> [<table>]`. The 6 table blocks only.

Extraction of text from the DocLang output (fixed now, mechanical, no model, no
dictionary): drop every `<...>` tag and location token; `<nl/>` and the end of an element
become a line break; keep the text between tags in document order; nothing is corrected.
The raw output is stored beside the extracted text. If a block's output cannot be
extracted (no text at all) it counts as empty, like "NO TEXT".

Arms already scored and re-used as is from `scores.json`: **T** (Tesseract), **Q-page**
(qwen3.6:27b), **G-page** (gemma4:31b). Nothing about them is re-run.

## Scoring (fixed)

Exactly as `panelread_prereg_20261021.md`: word error rate and character error rate,
pooled per stratum; number recall and **wrong numbers**; map bag-of-tokens; invented
tokens on the notext blocks. Added, reported by hand with the text shown: every wrong
number D-full makes on the tables and panels, and whether it is the ¾→¼ kind.

## Decisions (chosen now; the owner may move them, I may not)

On the 20 blocks of strata table + panel, pooled, arm D-full (a better arm of D among the
three may be reported but the verdict is on D-full unless stated here):

1. **Competitive with qwen**: WER(D) ≤ 1.25 × WER(Q-page) **and** wrong numbers (D) ≤
   wrong numbers (Q-page) + 2. **Better than qwen**: WER(D) ≤ 0.75 × WER(Q-page) and
   wrong numbers (D) ≤ wrong numbers (Q-page).
   Otherwise: **worse than qwen** — then it is not a reader for this book.
2. **No invented text**: on the 4 notext blocks D produces 0 tokens. Any token is
   reported as a failure (qwen produced none).
3. **Mistake flag**: the same bar as 2026-10-21 (catch ≥ 0.90, every wrong number
   caught, false alarm ≤ 0.25), computed on the table and panel strata for
   **Q-page flagged against D-full** and **D-full flagged against Q-page**, both
   directions, pooled over table + panel and per stratum. Count only if rule 1 says D is
   at least competitive. If the two readers share the ¾→¼ misreading, the flag fails on
   numbers and that is the result.
4. **Language**: report WER per block with the block's language (the per-block language label in the job's `document.json`; the references file does not carry one) so
   a German/Italian/English split is visible. Bulgarian blocks, if any, are reported
   separately and are expected to be poor; that is not a failure of this test.

## What this does NOT test (stated so nobody reads more into a pass)

- **Layout and reading order** (the model's other claim). Not run here; if reading
  passes, a separate pre-registration grades its block boxes and order against the
  `it_geo_04` ground truth with `tools/layout_order_eval`.
- Whole spreads. Only block crops of already-flattened pages, so the model never has to
  find the block. Its 95.8 % was measured on whole clean pages.
- Speed beyond a wall-clock number per block on this GPU (reported, no bar).
- That it is safe to ship. Model text still reaches no PDF until P2a is met.
- Any change to the pipeline. This test writes only under `docs/data/docling_20261207/`.
