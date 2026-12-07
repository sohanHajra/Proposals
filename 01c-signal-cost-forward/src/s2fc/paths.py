"""Where 01.c keeps things. The 01 code is imported from ../01-signal-to-fill/src and is never edited.

The build day 2026-09-01 is read from 01.b's converted files (S2FC_DATA points there for that day
only, see the Makefile). Forward days are read only from this folder's own data/.
"""
from pathlib import Path
import os
import sys

ROOT = Path(__file__).resolve().parents[2]
# In the repo this folder sits next to 01-signal-to-fill. Before it goes in, it is drafted in a
# separate folder and the repo is found next to that folder instead.
REPO = ROOT.parent if (ROOT.parent / "01-signal-to-fill").exists() else ROOT.parents[1] / "Proposals"
S2F_SRC = REPO / "01-signal-to-fill" / "src"
if str(S2F_SRC) not in sys.path:
    sys.path.insert(0, str(S2F_SRC))

DATA = Path(os.environ.get("S2FC_DATA", ROOT / "data"))
RAW = DATA / "raw"
DERIVED = DATA / "derived"
RESULTS = Path(os.environ.get("S2FC_RESULTS", ROOT / "results"))
B01_DATA = REPO / "01b-signal-cost-confirm" / "data"

BUILD_DAY = "2026-09-01"
S2F_TAG = "v0.1-signal-to-fill"
S2FB_TAG = "v0.1-signal-cost-confirm"
