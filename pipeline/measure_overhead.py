#!/usr/bin/env python3
"""
Instrumentation overhead and warm-up effect (course step 6: "instrument and estimate overhead").

E1 timer floor      time an empty function with the same harness as every step (perf_counter +
                    process_time + Python call), 1000 repeats -> the smallest duration we can
                    resolve; any step close to it is not measurable with this harness.
E2 memory sampler   the PeakRSS background thread (2 ms polling) could slow the step it measures.
                    Same operation timed with and without it, interleaved A/B/A/B to cancel drift,
                    30 pairs per operation; difference of means with 95% CI and Welch t-test.
E3 warm-up          first call vs steady state (calls 2..31) in a FRESH process per trial (5
                    trials), to justify discarding warm-up runs.

Usage: python3 pipeline/measure_overhead.py [--pairs 30]
Output: outputs/pipeline/overhead.json, overhead_raw.csv
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from common.io import load_handover  # noqa: E402
from common.timing import PeakRSS, env_info, write_json  # noqa: E402

OUT = ROOT / "outputs" / "pipeline"


def once(fn, track):
    mem = PeakRSS() if track else None
    if mem:
        mem.__enter__()
    c0, t0 = time.process_time(), time.perf_counter()
    fn()
    t1 = time.perf_counter()
    time.process_time()
    if mem:
        mem.__exit__(None, None, None)
    return t1 - t0


def ci_diff(a, b):
    a, b = np.asarray(a), np.asarray(b)
    d = a.mean() - b.mean()
    se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    t = stats.ttest_ind(a, b, equal_var=False)
    return {"with_sampler_mean_s": float(a.mean()), "without_sampler_mean_s": float(b.mean()),
            "diff_s": float(d), "diff_ci95_s": [float(d - 1.96 * se), float(d + 1.96 * se)],
            "diff_pct": float(100 * d / b.mean()), "welch_p": float(t.pvalue)}


WARM_CHILD = r"""
import sys, time, json
sys.path.insert(0, sys.argv[1])
from common.io import load_handover
import shap
h = load_handover(); X = h["X_test"]; m = h["model"]; one = X.iloc[[0]]
ex = shap.TreeExplainer(m)
out = {}
for name, fn in (("predict_one", lambda: m.predict_proba(one)),
                 ("shap_one", lambda: ex.shap_values(one))):
    ts = []
    for _ in range(31):
        t0 = time.perf_counter(); fn(); ts.append(time.perf_counter() - t0)
    out[name] = ts
print(json.dumps(out))
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", type=int, default=30)
    ap.add_argument("--warm-trials", type=int, default=5)
    args = ap.parse_args()
    import shap
    h = load_handover()
    X, model = h["X_test"], h["model"]
    one = X.iloc[[0]]
    ex = shap.TreeExplainer(model)
    res, raw = {}, []

    # E1 timer floor
    floor = [once(lambda: None, False) for _ in range(1000)]
    res["E1_timer_floor"] = {"median_s": float(np.median(floor)), "p99_s": float(np.quantile(floor, 0.99)),
                             "perf_counter_resolution_s": time.get_clock_info("perf_counter").resolution}

    # E2 sampler overhead
    ops = {"xgb_predict_one": lambda: model.predict_proba(one),
           "shap_one": lambda: ex.shap_values(one),
           "xgb_predict_test_batch": lambda: model.predict_proba(X)}
    res["E2_memory_sampler"] = {}
    for name, fn in ops.items():
        fn()  # warm-up
        on, off = [], []
        for i in range(args.pairs):
            order = (True, False) if i % 2 == 0 else (False, True)
            for track in order:
                t = once(fn, track)
                (on if track else off).append(t)
                raw.append({"experiment": "E2", "op": name, "sampler": track, "wall_s": t})
        res["E2_memory_sampler"][name] = ci_diff(on, off)
        print(name, res["E2_memory_sampler"][name], flush=True)

    # E3 warm-up, fresh process per trial
    trials = []
    for k in range(args.warm_trials):
        r = subprocess.run([sys.executable, "-c", WARM_CHILD, str(ROOT)], capture_output=True,
                           text=True, check=True)
        trials.append(json.loads(r.stdout.strip().splitlines()[-1]))
    res["E3_warmup"] = {}
    for name in trials[0]:
        first = np.array([t[name][0] for t in trials])
        steady = np.array([np.mean(t[name][1:]) for t in trials])
        for k, t in enumerate(trials):
            for i, v in enumerate(t[name]):
                raw.append({"experiment": "E3", "op": name, "trial": k, "call": i + 1, "wall_s": v})
        res["E3_warmup"][name] = {"first_call_mean_s": float(first.mean()),
                                  "steady_state_mean_s": float(steady.mean()),
                                  "first_over_steady_ratio": float((first / steady).mean()),
                                  "trials": len(trials)}
    OUT.mkdir(parents=True, exist_ok=True)
    write_json(OUT / "overhead.json", {**res, "env": env_info(pairs=args.pairs)})
    pd.DataFrame(raw).to_csv(OUT / "overhead_raw.csv", index=False)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
