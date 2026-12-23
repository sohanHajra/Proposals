"""Parameters. The exact dynamic program (10) and (11) and Corollary 1 now live in ../../solver/msdp/core.py."""

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "solver"))
from msdp.core import corollary1, dp  # noqa: E402,F401


def load_config(path=HERE / "config.json"):
    cfg = json.loads(Path(path).read_text())
    p = cfg["parameters"]
    p["mu"] = p["mu_per_minute"] / 60.0
    # the paper gives sigma per day; per second assumes a 6.5 hour session
    p["sigma"] = p["sigma_daily"] / math.sqrt(p["trading_day_seconds"])
    p["hbar"] = p["delta"] * (1.0 - math.exp(-p["mu"] * p["T"]))
    return cfg, p
