"""Shared timing utilities so every pipeline step is measured the same way.

timed(step, fn, repeats) runs fn once as warm-up, then `repeats` times, recording
wall time (perf_counter), process CPU time and peak RSS increase (background sampler,
so native allocations from XGBoost/SHAP are included). summarize() gives mean, SD and
a 95% t-interval per step.

Note for the paper: peak_rss_delta_mb is the extra memory *after* warm-up; memory
already reserved by the allocator in the warm-up run is not counted again.
"""
import json
import os
import platform
import sys
import threading
import time

import numpy as np
import pandas as pd
import psutil
from scipy import stats


class PeakRSS:
    def __init__(self, interval=0.002):
        self.proc, self.interval = psutil.Process(), interval

    def __enter__(self):
        self.base = self.peak = self.proc.memory_info().rss
        self._stop = threading.Event()
        self._t = threading.Thread(target=self._run, daemon=True)
        self._t.start()
        return self

    def _run(self):
        while not self._stop.is_set():
            self.peak = max(self.peak, self.proc.memory_info().rss)
            time.sleep(self.interval)

    def __exit__(self, *exc):
        self._stop.set()
        self._t.join()
        self.peak = max(self.peak, self.proc.memory_info().rss)

    @property
    def delta_mb(self):
        return (self.peak - self.base) / 2**20


def timed(step, fn, repeats, track_mem=True, warmup=1, member=""):
    """Run fn warmup+repeats times; return (rows, last_result)."""
    result = None
    for _ in range(warmup):
        result = fn()
    rows = []
    for r in range(repeats):
        mem = PeakRSS() if track_mem else None
        if mem:
            mem.__enter__()
        c0, t0 = time.process_time(), time.perf_counter()
        result = fn()
        t1, c1 = time.perf_counter(), time.process_time()
        if mem:
            mem.__exit__(None, None, None)
        rows.append({"member": member, "step": step, "repeat": r + 1, "wall_s": t1 - t0,
                     "cpu_s": c1 - c0, "peak_rss_delta_mb": mem.delta_mb if mem else np.nan})
    return rows, result


def summarize(timings: pd.DataFrame, cols=("wall_s", "cpu_s", "peak_rss_delta_mb")):
    out = []
    group_cols = [c for c in ["member", "step"] if c in timings.columns]
    for key, g in timings.groupby(group_cols, sort=False):
        key = key if isinstance(key, tuple) else (key,)
        row = dict(zip(group_cols, key), n=len(g))
        for col in cols:
            if col not in g:
                continue
            x = g[col].dropna().to_numpy(dtype=float)
            if len(x) == 0:
                continue
            m = x.mean()
            sd = x.std(ddof=1) if len(x) > 1 else np.nan
            h = stats.t.ppf(0.975, len(x) - 1) * sd / np.sqrt(len(x)) if len(x) > 1 else np.nan
            row.update({f"{col}_mean": m, f"{col}_sd": sd,
                        f"{col}_ci95_low": m - h, f"{col}_ci95_high": m + h})
        out.append(row)
    return pd.DataFrame(out)


def env_info(**extra):
    import importlib
    versions = {}
    for mod in ["numpy", "pandas", "sklearn", "xgboost", "shap", "networkx", "openai", "psutil"]:
        try:
            versions[mod] = importlib.import_module(mod).__version__
        except Exception:
            pass
    return {"python": sys.version.split()[0], "platform": platform.platform(),
            "processor": platform.processor() or platform.machine(),
            "cpu_count_logical": os.cpu_count(),
            "cpu_count_physical": psutil.cpu_count(logical=False),
            "ram_gb": round(psutil.virtual_memory().total / 2**30, 1), **versions,
            **system_state(), **extra}


def system_state():
    """Run context that can confound timings (course: control the system state, version
    everything): code commit, start time, background load, CPU clock, power source, thread
    settings. Every field is best effort: a missing value is recorded as None."""
    import subprocess
    from datetime import datetime

    def safe(f):
        try:
            return f()
        except Exception:
            return None
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    git = lambda *a: subprocess.run(["git", "-C", root, *a], capture_output=True, text=True,
                                    timeout=5).stdout.strip() or None
    battery = safe(psutil.sensors_battery)
    freq = safe(psutil.cpu_freq)
    return {
        "started_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "git_commit": safe(lambda: git("rev-parse", "--short", "HEAD")),
        "git_dirty": safe(lambda: bool(git("status", "--porcelain", "--untracked-files=no"))),
        "load_avg_1_5_15": safe(lambda: [round(x, 2) for x in os.getloadavg()]),
        "cpu_freq_mhz": round(freq.current) if freq else None,
        "on_mains_power": battery.power_plugged if battery else None,
        "OMP_NUM_THREADS": os.environ.get("OMP_NUM_THREADS"),
    }


def write_json(path, obj):
    with open(path, "w") as f:
        json.dump(obj, f, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o))
