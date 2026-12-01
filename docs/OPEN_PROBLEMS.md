# Open problems — the register

What is still unsolved, ranked by what it costs the deliverable (a re-typeset
PDF of the owner's book that reads correctly), with the **next experiment** for
each and the **precondition** that gates it. This is the file to read before
choosing what to work on. `STATUS.md` has the story behind each entry;
`RESULTS.md` has the numbers; `plans/README.md` says which plan is live.

Conventions used below:

- **REFUSED** — measured and found not to work; do not re-attempt without new
  data or a different mechanism, and read the pointer first.
- **POSTPONED** — an owner decision, stated as a question, with the options.
- **BLOCKED ON DATA** — the idea is fine and the corpus cannot tell; the fixture
  needed is named.
- **n =** counts *scenes* (books × surfaces × lighting), not frames. Thirty-one
  photographs of one sofa are n = 1.

**Owner direction, 2026-10-21 (reorders what "costs the most" means):** the aim
is the best possible *source material* — picture quality first, text quality
second, so text processing gets easier. A language model **may now write the
text** (condition: no model text in a PDF until its mistakes get flagged — it
misreads fluently and carries no confidence). The owner's preferred route is
combining several photographs (P4). First step built the same day: the phone
no longer shrinks close-ups (P5).

---

## P1. The book crop on a pale or cluttered surface (Stage 02) — costs the most

**Symptom.** The owner's book was photographed on a pale sofa; ten of the
fifteen defects they listed in the rendered PDF trace to the first four spreads
having the wrong crop: the dewarp ran on a frame containing fabric, so the text
*on the paper* (the route tables, the most valuable data in the book) came out
as junk. Not a text-filter problem (measured: 0 of 150 text blocks sit outside
the paper band), not a dictionary problem (the zero-dictionary-word blocks are
the route tables). It is the crop.

**Three distinct failure modes, and they need different fixes:**

| mode | what the detector does | example | status |
|---|---|---|---|
| (a) abstains | the paper mask merges book and background, area gate refuses | `paleset_01/02`, owner's spreads 1 and 3 | `vlm_box` aims the spine search (shipped, 21/21 with `--vlm`), nothing is cut |
| (b) unstable | GrabCut's random init decides between abstain and a 12 % clip | raw `de_02` (RESULTS 2026-09-02); the real anchor confirmed 2026-09-24, draws disagree by 12.9 % | **caught 2026-09-02**: seeded draws must agree within the emit pad, else abstain |
| (c) confidently wrong, stable (also on a dark chair: spread 21, two edges) | every draw agrees on a wrong box | raw `de_02`'s top edge (header band, 4.6 %, clips content); owner's spreads 2 and 4: identical box on 8 of 8 seeds (RESULTS 2026-09-24), starting at the frame's left edge at full height, so sofa is kept on **three** sides; the right edge sits in open sofa 150–350 px past the book, set by something not yet established. The detector's own paper mask runs to the left, top and bottom frame edges — it reads the sofa as paper there — and GrabCut, seeded from it, agrees. Spread 3 has the same GrabCut box and escaped only because its search box is the whole frame, so the area gate fired | **open** — confirmed 2026-09-24 that seeding does not reach it; no cue found; see below |

**What is REFUSED (do not re-attempt):**
- Retuning the HSV paper thresholds (plan §5; the pale surface *is* paper-coloured).
- Six cheap "was a book found?" statistics at the area gate (module docstring
  table): each puts a pale capture inside the range of a legitimately tight scan.
- A10 background-first (RESULTS 2026-08-28): fixes `paleset_02`, wrecks
  `paleset_01` (clips 20.85 %) because that book runs off the frame edge.
- Eight cue families for "is there a background at all" — structural failure:
  on a tight scan the printed area is also large, rectangular, compact and
  darker-bordered.
- Retuning `search_pad` (n = 1, recorded dead zone: covers −3.6 %, not −8.4 %).

**ANSWERED (owner, 2026-10-21): a model's box may cut.** The clipping bar is
unchanged (`worst_clip == 0.0`). Built behind a second question about the crop
(`vlm_box.cut`, `vlm_box.check_cut`), measured, and **shipped OFF** (RESULTS
2026-10-21): the registered gates pass (21/21, 0.0 %, `bg_01` text much better,
both pale rows cut), but it changes nothing on the owner's book (spreads 1 and
3 refused — the check answers "cut off on all four sides" where nothing is) and
an unregistered layout check found 2 of 2 graded block-GT pages worse after
trimming only strips of sofa (`it_geo_06` pairs 5/6 → 3/6, `it_geo_07`
segmentation 30/30 → 28/30). The reframing control has since run (RESULTS
2026-10-21, second row): trimming the same pages by equal strips of sofa with
**no model** often does the same kind of damage, and 4 px is enough on
`it_geo_07`, so most of the regression is the downstream stages' framing
sensitivity. Not all of it: no control reproduced `it_geo_07`'s lost D1, which
only the model's own rectangle lost. Turning it on needs a new
pre-registration with `layout_order_eval` as a gate **measured against a
spread of model-free reframings** (a single uncut run cannot tell a bad crop
from ordinary framing noise; most such trims pass, several do not), and that
harness routed through Stage 02's model path.

**BLOCKED ON DATA:** every automatic route for (a) and (c) needs a precondition
calibrated against *negatives* — tightly framed handheld spreads on which the
rule must NOT fire — and the corpus has two pale scenes and no such negatives.
`plans/pale-background-fixture-shoot.md` is the shot list (16–24 spreads).

**Next experiments, cheapest first:**
1. **DONE 2026-09-24** (RESULTS 2026-09-24): `split_eval` 19/21, 0.0 %; the
   real `de_02` anchor is unstable (12.9 %) and abstains; sofa spreads 2 and 4
   do **not** jitter (0.0 over 8 seeds). Mode (c) is real. **The fix available
   today for those two spreads is a hand-drawn box** (`tools/book_box_editor`).
   **Since 2026-11-12 that fix no longer costs the rest of the document:**
   after the page is re-run, "Update this spread in the document" (console) or
   `stage07_assemble --spread page_NNN` rebuilds that spread only and keeps
   every other page's hand edits. Before, it took a forced full re-assemble.
   The spread's OWN edits are kept too wherever the re-run left the word or
   block exactly where it was (`--carry-edits`, Stage 07 v0.3.0, same day);
   after a re-crop almost every box moves, so expect them listed as lost —
   **draw the box and re-run a bad-crop spread before correcting its text.**
2. **DONE 2026-09-24**, with no new file: the committed `de_01.jpg`/`de_02.jpg`
   are pixel-identical to those anchors, so both rows now name them. Verified
   from a clean worktree with no `jobs/`: 21 of 21 rows graded, 19/21, 0.0 %.
3. **REFUSED 2026-09-24 as written** (RESULTS 2026-09-24, offline,
   pre-registered): "model box ∪ paper mask" is ≥ 83 % of the frame or the same
   three-sided sofa crop on every target frame (both pale rows, sofa spreads
   1–4), because the mask is what merged with the surface; and it leaves
   `de_02`'s 1.89 % clip exactly where it was. No code. Do not replace it on
   these frames with a per-edge surface test (dead cue family) or a wider
   cutting pad (a pad retune by another name). A model box that cuts now waits
   on the postponed decision above and on the fixture shoot. For the record, the
   model's box on spread 4 (asked 2026-09-24 for the first time) is right and
   tight.
4. **DONE 2026-09-24 — the "three frame edges" cue** (RESULTS 2026-09-24,
   pre-registered). Passes all gates, fires on spreads 2 and 4 only, 0 false
   fires; shipped as `book_crop.three_edge_abstain`, **off**. Why off: every
   frame that could false-fire (a book really filling three sides) abstains at
   the area gate first, so the cue has never met one; the positives are one
   scene. It is not a fix either — it turns a wrong crop into no crop. With
   experiment 3 refused there is nothing yet for the abstain to hand the frame
   to except the model's search window and a hand-drawn box; turning it on waits
   for a model box that may cut (the owner's decision) and for tight frames from
   the fixture shoot that reach it. **New, found on the way:** spread 21 (dark chair) is a wrong
   crop touching **two** edges (a cushion kept on the left) — mode (c) is not
   only a pale-surface failure, and this cue cannot see it. No content lost.
5. Shoot the fixtures. Nothing above replaces this. The shot list should now
   include tight frames where the book fills three sides (the cue's missing
   negatives).
6. **DONE 2026-10-21 — the model box cuts, behind a second question** (RESULTS
   2026-10-21). Built, ships off (see ANSWERED above). On the owner's book,
   turning on *both* `vlm_box.cut` and `three_edge_abstain` fixes spread 2
   (a full-frame flattened page instead of a tilted page in sofa) and makes
   spread 4 worse (the check refuses its cut, so the crop is dropped
   altogether). The owner's call; a hand-drawn box still fixes either spread.
   **Found on the way:** the reading-order harness never runs Stage 02's model
   path, and the downstream stages are framing-sensitive — a 41 px strip of
   sofa trimmed off `it_geo_06` loses two caption pairs.
7. **DONE 2026-10-21 — the reframing control** (RESULTS 2026-10-21, second row,
   pre-registered). Equal sofa-only trims with no model: `it_geo_06` loses a
   pair on 2 of 3 (verdict: the framing itself); `it_geo_07` loses a block to
   a 4 px trim (knife edge) and 1 of 5 controls repeats the order drop. Two
   model-free trims of `it_geo_07` also make the grouping pass pair caption
   C31 to a **wrong** figure by geometry where the uncut page abstains — a
   zero-wrong breach from background pixels alone. **The wrong pair is fixed
   (2026-10-21, RESULTS same day):** the trim makes Stage 04 emit the map's
   scale bars as 12–18 px figure slivers and the geometric arm paired C31 to
   one; the thinness floor now applies to that arm (`geom_min_fig_frac` 0.04),
   0 wrong over 20 graded runs, nothing else changed, owner's book identical.
   **Why a trim makes the scale bars a figure — diagnosed 2026-10-21**
   (RESULTS same day, n = 1 page): the detector scores the box over both bars
   0.230 uncut and 0.285–0.287 trimmed, across the 0.25 floor, so the main
   pass admits it without the rescue's text gate; `fig_split` then cuts it to
   two 12–18 px bars. No fix built; the unsplit box (0.042) is barely above
   the thinness floor, so turning the split off is not one.
8. **DONE 2026-10-21 — the noise floor** (RESULTS same day, pre-registered,
   75 runs, all controls pass). On all 8 block-GT rows, 34 of 58 model-free
   reframings (4–41 px of background) move at least one graded number; 7 of 8
   rows move; 4 px is enough on 6. The Italian sofa pages move most (pairs
   2 → 0–2 on `it_geo_05`, 5 → 3–5 on `it_geo_06`). The per-row ranges are
   the floor any crop gate must clear (`framing_floor_20261021/summary.json`).
   **New zero-wrong breach found:** a 4 px bottom trim of `it_geo_06` stops the
   plate reader finding F29's printed number, the subpage looks unnumbered and
   the geometric arm pairs C29 ("Sopra", *above*) to the picture below. Not
   the sliver mechanism; the editor marks such a pair "check". **Next:** a
   crop gate for `vlm_box.cut` can now be pre-registered against these ranges;
   separately, the plate-reader drop and the near-floor detector score are
   both fragilities a fix would be graded against this floor.

---

## P2. Text panels that render as photographs — 14 blocks, 12 % of the words by count

**What it is.** The English/Italian translation panels and hut-information
boxes. Stage 05 reads them as noise (median confidence 19 against a floor of
70), `unreadable_panel` correctly turns them into pictures. Only 4 of the
original 18 were a typing error (fixed by `text_panel`, then turned OFF because
the render was worse than the photograph — multi-column tables collapsed to one
paragraph; `table_grid` now fixes the rows).

**REFUSED:** re-reading them with the other language's OCR (2026-08-31) —
different garbage, not better. The panels are unreadable because of the
**pixels**, and on the owner's book the pixels are bad because of **P1**.

**Measured 2026-10-21 (RESULTS, pre-registered): the pixels were never the
whole problem — the reader was.** The local model (qwen3.6:27b) reads the 14
panels at 5.2 % word error from the shipped page crops, Tesseract at 79 %. On
the 11 panels that have a (shrunk) close-up: 0.8 % from the close-up against
5.7 % from the page crop of the same 11. It invents nothing on
sofa or photographs. **It cannot ship yet:** it reads a printed ¾ as ¼ (even on
a crisp close-up), and no second opinion tested flags that — Tesseract flags
78 % of the correct words, a second model or a second photo shares the error.
See "Model text: the mistake flag" below.

**Next experiment:** the flag, not the reading (below). The P1 re-run is no
longer the gate for these blocks.

---

## P2a. Model text: the mistake flag — the owner's condition, unmet

**Why it matters.** The model reads the blocks the book loses (P2, P6) an order
of magnitude better than Tesseract, but model text may reach a PDF only once
something flags its mistakes (owner, 2026-10-21). Its worst mistake is fluent
and numeric: a printed **¾ read as ¼** (8 of 10 in the tables; also on a crisp
close-up), the kind of error a reader of a route table cannot see.

**Measured 2026-10-21 (RESULTS, pre-registered bar: catch ≥ 0.90, every wrong
number caught, false alarm ≤ 0.25) — no second opinion passes:**
- **Tesseract disagreement** (the first candidate): catches everything and
  marks 71–78 % of the *correct* words. On these blocks it is noise.
- **A second model on the same pixels** (gemma4:31b): false alarm 2–3 %, but
  catches 3 of 8 wrong table numbers — it makes the same ¾→¼ misreading.
- **The same model on a second photograph** (close-up vs page): false alarm
  1 %, catch 95 % of wrong words, but 1 of 2 wrong numbers — the glyph bias
  survives a sharper photo.

**Not yet tested (each needs a new pre-registration, on blocks this test did
not read, because the ¾ pattern was seen here):** a number-specific check —
re-asking the model about each fraction or number token on a tight crop; a
rule that every fraction is flagged (cheap, would catch all 9 seen, cost
unknown); Tesseract's own per-digit confidence on number tokens only, where it
may still be informative. The first two need the second book or a fresh set of
tables from the owner's book; this test's 28 blocks are now spent for choosing
a flag.

---

## P3. Pictures split in two — 21 stacked splits found; the operator can now rejoin them, no automatic merge survives

**Size, re-counted 2026-09-24** (RESULTS 2026-09-24, census). The earlier "45
pairs" had no committed method and does not reproduce. The pre-registered rule
— *vertical* stacks only, gap ≤ 5 % of page height — finds 52 pairs; by eye
**21 are one picture cut in two**, which are **13 distinct pictures** (7 of the
pairs are fragments of one map); 18 are two separate pictures, 10 are a picture
touching a text panel (hut-information boxes, icon sidebars, English-version
panels), 3 are sofa. None of the 21 has a higher-resolution figure asset, so a
merge loses no upgrade. The adjudicated set and the picture grouping are
committed (`data/figure_continuity_labels_20260924.json`,
`data/figure_split_vlm_groups_20260924.json`) and are reusable as a test bed —
but **both methods below have now been read against it**, so it can no longer
license a combination of them.

**REFUSED:**
- a whiteness-of-the-gap rule — glues text sidebars onto photographs;
- the **continuity statistic** (worst seam row, fraction of columns stepping
  past the pair's own 95th percentile) — catches 18 of 20 but wrongly merges 4
  separate pairs; loose detector boxes put the real boundary 6–9 px outside the
  band. **No threshold rescues it** (RESULTS 2026-09-24).
- the **local model asked twice** ("one picture or two?" on the crop, "does the
  picture continue across the arrowed line?" on a wider window; all four
  answers must agree) — restores 10 of 13 pictures and every control, but
  wrongly merges **10 of 34** separate pairs, **4 of them off the sofa**
  (RESULTS 2026-09-24). Two mechanisms:
  - it reads a hut photo plus its orange information panel as one captioned
    picture;
  - on a pair with a 21–24 px sliver, "ONE" describes the big block.

  The seam question barely discriminates (17 of 34 wrong alone). **Do not
  re-tune these prompts on these pairs.**

**Hypothesis, not a result:** the pixel rule's 4 wrong merges and the model's 4
are **disjoint**. Requiring both gives 16/21 pairs, 9/13 pictures and 0 of the
23 gated separate pairs on these labels, plus 2 on sofa pairs, which excluding
`is_surface` blocks would remove. The combination was chosen *after* seeing
the errors, so it needs pairs neither method was read off.

**SHIPPED 2026-09-24 — the operator's lever.** The editor has "Merge with the
picture below" (plus a picker for any picture on the page). The selected piece
keeps its id and takes the joined box, captions follow, nothing else is
renumbered, and the joined box is drawn before the click. A picture the joined
box overlaps is taken in by the same click and named on the button — the map's
big detector box lies across all its strips, so refusing would deadlock. Driven
through the real page over a copy of the owner's job
(`tools/figure_merge_check.py`, RESULTS 2026-09-24): **13 of 13 pictures
rejoined exactly in 15 clicks, 0 pieces taken in by mistake**, 143 → 123
rendered pictures. Known wart, now fixed by hand: on `page_023__right` a junk OCR block (#15)
ends up inside the map, gets painted out as a pale patch and still prints; the
button warns, and **Delete block** (below) removes it.

**Next experiment, ranked:**
1. **Suggest merges** as markers the operator accepts or dismisses, from the
   pixel ∧ model agreement. A flag is not a merge, so a wrong suggestion costs
   a click, not a picture. Worth building only if the owner finds 15 clicks
   per book too many — their call, not a measurement.

**Gap found while building the merge — CLOSED 2026-09-24:** the block inspector
now has a "not part of the book — do not print" checkbox on every picture and
every surface-flagged block. Unticking restores the block (and makes it
mergeable); ticking hides a picture the model missed. It is a hand edit
(`structure_edited`), so a re-assemble will not silently undo it.

**Junk-block wart — CLOSED 2026-09-24:** the editor has **Delete block**, a
reversible hide (`Block.deleted`; Restore puts it back). Stage 08 drops a deleted
block before pairing and masking, so on a copy of the owner's job deleting
`page_023__right` #15 removes its text and gives the merged map its own pixels
back (the patch had hidden "15A"; RESULTS 2026-09-24). Other map-lettering
blocks are the operator's to delete, one click each.
2. **The automatic merge**, only after 1: pre-register pixel ∧ model (and
   `is_surface` excluded) on a new population. That needs a second book with
   stacked figures, adjudicated by eye before either method runs. **Blocked on
   data.** The testset's other books hold about 17 stacked pairs over 7
   spreads (counted 2026-09-24, unlabelled). Of those, `it_geo_06`'s 3 are
   already this test's negative control, and `it_geo_07`'s 7 were used to
   develop the prompts; the four seen are separate diagrams. `tablegrid_e2e`
   *is* the owner's book. So the testset has too few real splits to grade
   recall, and some of its pairs are already contaminated.

**Precondition:** none for 1. For 2, a second scanned book.

---

## P4. Panorama: painting close-ups onto the page — PARKED, not refused

**Where it stands.** Phase 0 (placement): flattening the close-up too is REFUSED;
raw close-up onto the dewarped page then `mesh_align` over its footprint passes
at 1.39 px median — but 42 % of placed close-ups have a worst-twentieth of 30 px
or more, a word width. Phase 2 (does it read better): **no verdict** — 5 of 40
sources clear the 10 px bar and 4 of those land on one map. The one text subpage
that did paint tied on confident words and won on the text diff (two hyphenated
words rejoined).

**What Phase 1 must be, if built:** per-**region** admission (the blocker is
the tail *inside* a source, not which sources), word-aligned seams, admission
by the worst of three seeded RANSAC draws. Not "paint every registered source".

**What the 2026-10-21 decision changes here (an idea, untested):** if a model
may write the text, the *text* half need not paste pixels at all — each sharp
close-up can be read on its own and the readings ordered and de-duplicated by
the placement Phase 0 already has (within about a word). Pixel-exact stitching
is then needed only for pictures larger than one close-up. Test on the sweep
below, against the single-photo read, with a text diff.
**Tested 2026-10-21 (owner approved the plan; RESULTS same day): REFUSED as
built.** On pp. 156–157, every one of 17 full-size close-ups (19 close-up × page
pairings) read its text
worse than the flattened whole-spread photo (anchor 2.5–3 % CER, close-ups
~45–50 % on the same part-lines). The reader is the reason, not the pixels:
Tesseract finds no text at all on a crisp, unflattened close-up crop with its
layout mode. Also found: at today's distance a close-up holds only half to
nine-tenths of one printed line, so any merge pieces lines together.
**Next, if pursued:** flatten each close-up before reading it, or let a local
model read it (owner allowed, flag condition). Either is a new
pre-registration; the plain-body-text headroom is small (≈ 3 % CER).
**The model-reader half is answered for panels (2026-10-21, RESULTS):** the
local model reads a close-up of a panel at 0.8 % word error vs 5.7 % from the
page crop of the same 11 panels (shrunk close-ups, cut to the block). Where the text is
lost, a close-up aimed at the block plus a model reader is the lever; blocked
on the flag (P2a), not on reading.
**Also open — placing the reading on its block.** That 0.8 % was measured on
cuts that hold exactly the block, and 8 of the 11 panel cuts were drawn by hand
because automatic cutting failed its likeness check (panels at the page edge,
plain orange backgrounds; SIFT finds too little there, and the flattened page
bends away from the raw photo near the edges). What works automatically is
coarse: whole close-up against whole page found the right close-up for 28/28
blocks. What fails is the tight cut, and an uncut close-up carries neighbours'
text (the first uncut try on page_017 took in the next panel). Any pipeline use
needs either a cut that passes its check, or the model's reading trimmed to the
block's text by alignment with the page-crop reading — untested, and itself a
place where text could be lost or doubled.

**BLOCKED ON DATA:** a data famine, not a refusal. The sweep capture mode on
the phone (M7, 2026-08-31, unverified on a device) exists to feed it. **Next
experiment:** one spread of dense text, swept at 2–3×, through Phase 2 —
before any Phase 1 code. Confident-word count AND a text diff, never the count
alone (four times now a confidence number rose while the text got worse).
The step-by-step session (install, shoot, sweep log, pre-registration, what
each outcome licenses) is `plans/sweep-to-panorama-handoff.md`, written
2026-09-24; it needs the owner with the phone.

**REFUSED on the way (do not re-attempt):** lowering Stage 01's `min_inliers`
below 8; reading each close-up separately and merging words (a wash at 1.3×
page framing); enlarging the anchor so close-ups land at their own size (the
text doubles — a homography cannot express a cylinder); the per-block
alternative (a paragraph is not locally unique, it matches the wrong paragraph).

---

## P5. Capture is the cheapest lever, and it is unmeasured on a phone

Three independent measurements ended at "the photograph was framed wrong": the
close-ups that carry no extra resolution (median 1.30× on the page, not on the
block), the 103 figures with no candidate source, and the book on the sofa.

**Open:** auto-capture measured at four stills per hover delivered one on a real
spread (demoted to opt-in); the sweep gate is fitted to a hold and a re-frame,
never to a sweep; the motion signal is a rate control, not an overlap guarantee.
**Next experiment:** record one real sweep log off `SweepScreen` (it writes the
CSV) and replay it through `tools/calibrate_sweep`. Until then no threshold in
`SweepGate` is a measurement.

**Pixels thrown away on the phone — CLOSED 2026-10-21 (STATUS 2026-10-21).**
Every close-up and sweep frame used to be shrunk to half its area and
re-encoded before upload, only so Stage 01 could tell it from an anchor by
size. Now it uploads as the camera wrote it, named `_closeup`/`_sweep`, and
Stage 01 (v0.3.0) reads the name. **Unmeasured:** how much real detail that
keeps — the median 1.30× above was measured on shrunk frames, and if the zoom
is digital the shrink discarded mostly interpolated pixels. Read lens and zoom
off the phone at the next shoot (the sweep session in P4). Upload size per
spread rises roughly 3–5×, not yet exercised on a phone.
**Side effect found and fixed the same day:** full-size close-ups passed
Stage 01's sharpness gate and were pasted into 4 pages, which then printed text
twice. Stage 01 no longer blends close-ups at all (v0.4.0, RESULTS 2026-10-21).

---

## P6. Tables — the grid is right, the cells are not

`table_grid` grids 4 of 7 TABLE blocks (rows from a `psm 6` re-read as an oracle,
text from the page pass). **Honest limit, pre-registered:** `2,2 → 22`,
`4½ → 4Y`, `170 → I70` survive a perfect grid, so whether the two route tables
beat their photographs is still the owner's call by eye.

**A model reads the owner's tables (2026-10-21, RESULTS):** qwen3.6:27b on the
shipped page crops, one row per line: 1.6 % word error on 6 tables (1071 words)
against Tesseract's 71.5 %, all rows in the right order. All 8 of its wrong
numbers are a printed ¾ read as ¼. None of the 6 tables has a close-up, so
"aim a close-up at the table" is untested — it needs a shoot
(`plans/closeup-shotlist-tables-panels.md`). Same flag blocker as P2.

**Known miss:** `it_geo_07` #5, a real 3-column chart read well, refused because
the page pass splits a word across the printed rule. Two column fixes swept
and both change nothing. **Columns from the oracle read: REFUSED 2026-09-24**
(pre-registered): the re-read bridges the same gutter (still 1 column), and it
invents a 2 × 6 grid on `page_003__right` #23, which must abstain. No next build
is known that reaches this block. **REFUSED:** working out rows from
geometry (the stagger aliases — the wrong answer fits better; deskewing does not
help); `deu` for the numeric cells.

---

## P7. Figure upgrades — the 24-vs-25 gap is explained; the upgrades themselves are in question

**Explained 2026-09-24:** the missing 25th (`page_022__left` #5) is an icon
panel that `unreadable_panel` turns into a picture after the hires pass ran —
not a decode failure, not the RANSAC draw (both runs identical to 2026-08-29).
A fix that searched converted panels was built and **reverted the same day**:
the only upgrade it added is softer than the page crop (RESULTS 2026-09-24).

**Open, and more important:** "higher resolution" is not "sharper". Of the 24
shipped upgrades, 6 measure softer than the page crop on two focus statistics,
and by eye the page crop shows more detail in **at least 4**; 2 are ambiguous
(crisper crop with sharpening halos). The gates measure scale, coverage,
inliers and NCC — nothing measures focus. The 18 others are not adjudicated.
**Next experiment:** pre-register a focus criterion (e.g. asset-at-crop-size
gradient ratio) on a population that was not read here — another book, or the
owner's own by-eye verdicts collected before any number — then decide whether
the upgrade must beat the crop to ship. Until then an upgrade can be a
downgrade, and the owner is the check.
**Pre-registered 2026-11-12, waiting on the owner** (`data/figure_focus_prereg_20261112.md`):
the owner judges the sweep job's 11 upgrades blind on a local page
(`python -m tools.figure_focus_labels jobs/20261021-104424-6d43b587/`, about
five minutes); only then is the gradient ratio computed and graded against
those answers (≥ 90 % agreement and never ships one the owner called worse).
The instrument's control passed on the owner's book.
**Sharp close-ups refused by the likeness check — not moiré (2026-10-21).**
Smoothing the close-up before the per-source check (σ from theory) gains at
most +0.05 NCC, changes 0 of 178 pictures, and lets more deliberately shifted
copies through (216 → 222): REFUSED. The remaining suspect, untested, is the
flattened-crop vs raw-photo bend at full resolution. Also seen: 146 of 924
copies shifted by 5 % still pass `min_ncc`, so the per-source gate alone does
not stop a displaced source; `min_result_ncc` and greedy selection do.
**REFUSED (unchanged):** lowering `min_coverage` below 0.90; `min_ncc` below
0.60; smoothing before the per-source check (RESULTS 2026-10-21). Checkerboards check alignment only — they do not say which side is
sharper (misread once, 2026-09-24).

---

## P8. Multilingual pages — a label ships, everything else is unmeasured

`Block.language` (Hunspell vote) has exactly one consumer, Stage 08's
de-hyphenation, graded on the render (38 broken words → 26, 0 newly broken).
**Deliberately not wired:** the EasyOCR disagreement gate and Stage 06's
threshold also key on a lexicon. **REFUSED:** a page-level `deu+ita` string
(loses umlauts while raising confidence — confident-word counts are not
comparable across language sets). **Wiring the EasyOCR gate to the block label is BLOCKED ON DATA** (counted
2026-09-24): on the Bulgarian fixtures, the only ones where that gate runs, 0 of
33 blocks get a label other than the page's, so the change could alter nothing.
It needs a Bulgarian page carrying an English/other-language block.

---

## P9. Reproducibility debts (cheap, and each one has bitten)

- **RNG.** `cv::theRNG()` is now seeded before GrabCut (multi-draw) and before
  the two `findHomography` calls; the *gates* on those homographies are still
  single-draw. Any new call into OpenCV's RANSAC, k-means, or GrabCut must seed
  or draw several times. Never threshold one draw.
- **Anchors outside the repo — CLOSED 2026-09-24.** Every `split_eval` row now
  grades from `testset/`. Pixel identity rests on this machine's JPEG decoder
  (OpenCV 5.0.0), as the zoomset and paleset rows already did.
- **Cross-arm comparisons.** `layout_order_eval` with and without `--no-stage05`
  are different quantities; the tau column especially. Never compare across.
- **The clipping metric divides by the label area**, so a 20 px label error
  reads as 3 % on the paleset rows. Any clip under ~2 % in an edge band is
  adjudicated by looking at the band, and the adjudication is written down.
- **Leftover stages after a failed re-run (found 2026-11-12).** `run_all`
  stops at the first failing stage, so a re-run that fails at Stage 03 leaves
  the previous run's 04–06 in place, and they look current. Stage 07 now names
  such a page and warns when the page image and the word boxes differ in size.
  **Since 2026-11-12 the console marks them** (hollow stage marks, one line
  above the page view's tabs), and also the case the handoff missed: a stage
  re-run alone (the book-box editor's re-split) leaves the later stages older
  than it, marked the same way. Still not marked: the page's "done" label,
  which follows the worker.
- **Framing is a draw too (found 2026-10-21).** Every `layout_order_eval` row
  grades one framing of each photograph, and a sofa-only trim of 4–41 px moves
  caption typing, segmentation, order and even makes a wrong pair (RESULTS
  2026-10-21, reframing control). So past single-framing changes of one block,
  one pair or a tau step on these pages may be framing noise. **Measured on
  all 8 rows 2026-10-21** (RESULTS, framing floor): per-row ranges are in
  `data/framing_floor_20261021/summary.json`. Read them per row and per
  statistic: e.g. on `it_geo_06` pairs and tau+figures move but segmentation
  and text tau never do, so a lost block there is outside the floor.
  **Earlier rows re-read 2026-11-12** (RESULTS same day, pre-registered): only
  1 of 19 past cells can be judged (the rest were graded on the Stage-04-only
  arm), and it is inside — the footnote rung. Read off the floor's own trimmed
  runs, five past fixes do not hold on part of the framings: the footnote typing
  (0 of 6 trims — the detector then boxes the line as a *page number*, and by
  the code Stage 08 leaves page numbers out by default, so the footnote text
  would vanish from the PDF; not run end to end), `it_geo_05` C2's pair (3/10;
  the sole-figure route fails, ejection still finds C2 on 8), the column-major
  order on `it_geo_06`-left (6/10, the old defect comes back exactly), the
  C28 → F28 pair (6/10; the plate reader still reads its numbers, so not the
  reader) and the T5right re-read (7/10). Only the footnote's cause is traced.
  The figure rescues, the German order fix and the coin-book pairs hold on every
  trim — but `it_geo_04` (B6L) and `en_coins_03` had only 3 bottom trims, so
  "holds" there is weak evidence until those pages get more trims. **Footnote loss CONFIRMED end to end 2026-12-01** (RESULTS same day): with
  4 px off the bottom the footnote is typed a page number, stays in
  `document.json`, and is missing from the HTML and the PDF; turning
  `strip_page_numbers` off brings it back, so the stripping is the cause. No fix
  built; workaround is retyping the block in the editor. A fix (footnote vs page
  number) needs its own pre-registration graded on the framing floor.
  **Not only a trim effect (census 2026-12-01, RESULTS same day):** in the
  owner's real-capture documents 5 of 57 page-number blocks are real text, all
  hidden — the climbing guide's foreword sign-off with the authors' names, and
  the coin book's footnote on 4 of 4 captures. The owner's documents were not
  changed. **The same holds for running headers** (census 2026-12-01): 3 of
  8 header blocks are route-page title banners in the climbing guide, hidden.
  **Page-number half FIXED 2026-12-01** (RESULTS same day, pre-registered):
  Stage 05 retypes a "page number" holding ≥ 2 dictionary words to footnote
  (`pipeline/furniture_text.py`); on the floor it prints the coin footnote on
  all 6 trims that hid it and retypes 0 of 48 real page numbers/footers. Thin:
  one real positive scene; inert without `models/lexicons/`. **Header half
  BLOCKED ON DATA:** the repetition cue is void here (the coin "pages" are
  repeat photos of one page); needs a second book's running headers on
  distinct pages. Workaround: retype in the editor (done for the 3 route
  titles 2026-12-01).
  **Owed check on the page-number fix (owner agreed 2026-12-01):** its only
  real positive is ONE footnote (the coin book's, seen on 6 trims = n = 1
  scene), and on the owner's real photo it fired on exactly 2 dictionary words,
  the minimum. On the **next new book** processed, look at the foot of its
  pages in the PDF: (a) a page number or publisher footer printing as a small
  footnote = the rule fired wrongly; (b) a real footnote missing = it failed to
  fire. Either case is the second example the rule needs — record it, and only
  then reconsider `furniture_text.min_words` (never retune on the framing
  floor, which graded it). Also check that machine has `models/lexicons/`:
  without them the rule is silently off (Stage 05 `meta.json`,
  `furniture_text.lexicons` empty).
  **Next:** per fragile mechanism, a
  pre-registered on/off run over the same trims (~1 h each) — owner's call.

---

## P10. Planned, not started

- **PDF import** (`plans/pdf-import.md`): **Slices 1 and 2 built 2026-09-24** —
  the console's **Import PDF** button (or `python -m pipeline.pdf_import`) makes a
  job (one page folder per PDF page, all or nothing, pages made by software
  refused unless ticked), shows each page's spread/single guess with a per-page
  toggle first, and — from the console — queues every page at once with no
  restart. A CLI import made while the console is open still waits for its next
  start. A two-page cut of a real ABBYY scan ran through the console to the end
  of Stage 06; no whole real book has been imported yet.
  **Slice 3 built, then switched OFF the same day** (RESULTS 2026-09-24): the
  "hidden text disagrees" marker (`Word.layer_disagree`) passed its gate on
  flattened pages (48 catches / 16 false alarms), but once imported pages stopped
  being flattened it re-scored 35 / 23 with only 3 of 4 required documents at
  ≥ 0.50 — Tesseract now reads several of its old catches itself. Off in
  config.yaml by the pre-registered rule; the importer still saves the layer, so
  turning it on needs no re-import. Owner's call. Agreement never clears a flag.
  **Imported pages are no longer flattened** (Stage 03 v0.3.0, shipped): UVDoc
  enlarged already-flat scans and cut line starts off thin margins; skipping it
  restored every cut word and read the other test pages 0.7 % better. A white
  border before UVDoc was REFUSED (it bends flat pages). **Unmeasured cost:** a
  crooked or curved page inside a PDF (a photographed book bound into a file) is
  no longer straightened — the next thing to check when such a PDF turns up.
  Imports made before 2026-09-24 have no `origin` and are still flattened.
  Stage 00 no longer warns "result is PORTRAIT" on a page declared single
  (v0.2.0, 2026-11-12); its 90° turns were measured on imported pages and kept
  (0 of 79 upright pages turned, one sideways table turned correctly).
- **Six hand-off items from the 2026-11-12 review**
  (`plans/handoff-2026-11-12.md`). **Done:** keeping a spread's hand edits
  across a refresh; marking leftover stages in the console; pairing a caption
  with a picture on the facing page (by hand only); Stage 00 on imported
  single pages (measured: no wrong turn; warning fixed). **Waiting on the owner:** a focus check for
  picture upgrades (P7); the fraction flag for model-read tables (P2a).
- **Multi-view curvature** (`plans/multiview-curvature.md`): Phase 0 passed at
  N = 3, Phase 1 pre-registered, nothing in the pipeline reads it.
- ~~Caption↔figure grouping review in the editor~~ — **BUILT** (stale line
  corrected 2026-09-24). Pairing, re-pairing and unpairing a caption, and a
  marker on every caption that will print alone, shipped earlier; 2026-09-24
  added a "check this pair" marker on pairs guessed from position (`geometry`,
  `sole_figure`) with a one-click Confirm — 8 on the owner's book, besides its
  12 unpaired captions. Number-keyed pairs are not marked. Since 2026-11-12 a
  caption can also be paired BY HAND to a picture on the facing page, and the
  PDF prints it there. Not built, on purpose: pairing across the gutter
  automatically (nothing has measured a cross-page rule; the bar is zero wrong
  pairs). Whether any of the owner's 12 belong to a facing picture is unlooked.

---

## How to add to this file

An entry has: the symptom in the deliverable, the modes if there are several,
what is REFUSED with the RESULTS pointer, what is POSTPONED and on whom, what is
BLOCKED ON DATA and which fixture, and the next experiment with its cost. When
an experiment runs, the entry is edited and a RESULTS row is appended — the
register is the one document here that is *rewritten* rather than appended.
