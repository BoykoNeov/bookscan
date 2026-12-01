"""Run en_coins_01 through Stages 00-08 with an optional bottom trim injected at find_book.

usage: e2e.py <job_dir> <bottom_px>
"""
import sys
sys.path.insert(0, r"M:\claud_projects\bookscan")
from pathlib import Path
from pipeline import book_boundary as BB
from pipeline import run_all, stage07_assemble, stage08_render

job = Path(sys.argv[1])
b = int(sys.argv[2])
_orig = BB.find_book


def trimmed(img, p=None):
    h, w = img.shape[:2]
    print(f"e2e: find_book frame {w}x{h}", flush=True)
    if not b:
        return _orig(img, p)
    rect = (0, 0, w, h - b)
    print(f"e2e: rect {rect}", flush=True)
    return BB.BookBoundary(applied=True, reason=f"e2e {rect}", emit=rect, search=rect)


BB.find_book = trimmed
rc = run_all.main([str(job / "page_001"), "--input",
                   r"M:\claud_projects\bookscan\testset\en_coins_01.jpg", "--mode", "flag"])
if rc:
    raise SystemExit(rc)
rc = stage07_assemble.main([str(job)])
if rc:
    raise SystemExit(rc)
raise SystemExit(stage08_render.main([str(job)]))
