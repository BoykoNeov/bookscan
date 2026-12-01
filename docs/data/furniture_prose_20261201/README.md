# Real text hidden as a "page number" — graded run (2026-12-01)

Pre-registration: `../furniture_prose_prereg_20261201.md`. Row: RESULTS 2026-12-01.

- `runs/` — the 75 framing-floor runs (`../framing_floor_20261021/run_all.sh`)
  on code with `pipeline/furniture_text.py` wired into `tools/layout_order_eval`.
  Each subpage's `stage05_detail.furniture` lists every detected page_number /
  header block before and after the pass.
- `score.py runs summary.json` — gates G0–G3.
- `runs_pass_off/` — the 6 runs with a retype, re-run with the pass replaced
  by the identity (`probe_off.py`, `run_off.sh`): the G4 control.
- `g4diff.py runs runs_pass_off` → `g4diff_output.txt`. Its 6 lines are all
  `n_header_det` 2 vs 3: that column counts detected header + page_number
  blocks, so it drops by the one retyped block. The script excluded the other
  type-derived columns (`type_ok`, `type_acc`) but not this one; no other
  column differs.
