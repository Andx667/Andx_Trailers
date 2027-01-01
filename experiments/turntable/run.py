"""Workbench with the test addon. Same commands as tools/workbench.py: start, validate, import, reload, log, tool, core.

Close the Workbench of Andx Trailers first: both answer on port 5798. Folders that are somewhere else: ANDX_KAT1, ANDX_LKW, ANDX_CORE."""
import os, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; REPO = HERE.parent.parent; PROFILE = Path.home() / "Documents" / "My Games" / "ArmaReforgerWorkbench_TurntableTest"
TRUCKS = [Path(os.environ.get(k, REPO.parent / n)) for k, n in (("ANDX_KAT1", "Andx_KAT1"), ("ANDX_LKW", "Andx_LKW_2t_mil"))]
file = REPO / "tools" / "workbench.py"; code = file.read_text(encoding="utf-8")
for old, new in (('ROOT = REPO / "addon"', f"ROOT = Path({str(HERE / 'addon')!r})"), ("{CORE},{REPO}\"", "{CORE},{REPO}," + ",".join(p.as_posix() for p in [*TRUCKS, HERE]) + '"')):
    if code.count(old) != 1: sys.exit(f"tools/workbench.py has changed, not found: {old}")
    code = code.replace(old, new)
if sys.argv[1:2] == ["start"]:
    missing = [str(p) for p in TRUCKS if not p.is_dir()]
    if missing: sys.exit("not found: " + ", ".join(missing))
os.environ.setdefault("REFORGER_PROFILE", str(PROFILE))
exec(compile(code, str(file), "exec"), {"__name__": "__main__", "__file__": str(file)})
