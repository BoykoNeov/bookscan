"""floor_probe.py with the page-number prose pass switched off (G4 control).
usage: probe_off.py <same args as floor_probe.py>"""
import runpy, sys
sys.path.insert(0, r"M:\claud_projects\bookscan")
from pipeline import furniture_text as FX
FX.retype_prose_page_numbers = lambda blocks, lex, p=None: (blocks, [])
sys.argv = [r"M:\claud_projects\bookscan\docs\data\framing_floor_20261021\floor_probe.py"] + sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
