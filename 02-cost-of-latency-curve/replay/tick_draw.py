"""Tick model LC for the drawn symbols' build days, path and net slot models side by side, with the day's
own mid changes as the jump law. Reads results/build_inputs_v4, so no raw file is opened again.

    python tick_draw.py DAY --out results/tick_draw

Refuses to write into an output folder that already holds this day's files.
"""

import argparse
import hashlib
import json
import resource
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_inputs  # noqa: E402
import tick_inputs as ti  # noqa: E402

INPUTS = HERE.parent / "results" / "build_inputs_v4"


def one(v4, slots=("path", "net")):
    law = {k: c for k, c in v4["jump_law_half_ticks"]}
    readings = {"measured_jumps": (v4["tick"] / 2, law)}
    ksm = {int(d): {"mean": r["mid_changes"]["mean"], "flag_mean_below_1": r["ksm_flag"]}
           for d, r in v4["by_delay"].items()}
    args = (v4["sigma_per_sqrt_s"], v4["delta"], v4["mu_buy_per_s"], v4["lam_per_s"])
    return {"day": v4["day"], "symbol": v4["symbol"], "tick": v4["tick"], "T": ti.T,
            "sigma_per_sqrt_s": args[0], "delta": args[1], "mu_buy_per_s": args[2], "lam_per_s": args[3],
            "readings": ti.describe_readings(args[1], args[2], args[3], readings), "slots": list(slots),
            "by_delay": ti.by_delay(*args, readings, ksm, slots, log=False)}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("day", choices=build_inputs.BUILD_DAYS)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    out = Path(a.out)
    if out.exists() and any(out.glob(f"{a.day}_*.json")):
        sys.exit(f"{out} already has {a.day} files; not writing over them")
    top = HERE.parent.parent
    commit = ti.subprocess.run(["git", "-C", str(top), "rev-parse", "--short", "HEAD"], capture_output=True,
                               text=True).stdout.strip()
    dirty = ti.subprocess.run(["git", "-C", str(top), "status", "--porcelain", "--", str(HERE),
                               str(HERE.parent / "solver" / "msdp")], capture_output=True, text=True).stdout.strip()
    commit += "+changes" if dirty else ""
    out.mkdir(parents=True, exist_ok=True)
    c0, w0 = time.process_time(), time.time()
    n = 0
    for f in sorted(INPUTS.glob(f"{a.day}_*.json")):
        raw = f.read_bytes()
        v4 = json.loads(raw)
        if "error" in v4:
            continue
        t0 = time.process_time()
        res = one(v4)
        res["cpu_s"] = time.process_time() - t0
        res["provenance"] = {"code_commit": commit, "inputs": v4["provenance"]["inputs"],
                             "results_read": [{"file": f"results/build_inputs_v4/{f.name}",
                                               "sha256": hashlib.sha256(raw).hexdigest()}]}
        (out / f.name).write_text(json.dumps(res, indent=1))
        n += 1
        print(v4["symbol"], round(res["cpu_s"], 1), flush=True)
    run = {"day": a.day, "symbol_days": n, "cpu_s": time.process_time() - c0, "wall_s": time.time() - w0,
           "peak_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, "code_commit": commit}
    (out / f"run_{a.day}.json").write_text(json.dumps(run, indent=1))
    print(json.dumps(run))


if __name__ == "__main__":
    main()
