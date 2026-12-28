#!/usr/bin/env python3
"""Mythril baseline on the 73-contract truth set.

Runs `myth analyze` with a local solc (py-solc-x folder), execution timeout 60s,
solver timeout 5s, and 4 parallel workers. Saves per-contract issue summaries to
results_main/mythril/<addr>.json and prints precision/recall/F1.
"""
import concurrent.futures
import glob
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
T = json.load(open(ROOT / "data/wild_truth_merged.json"))["truth"]
AVAIL = [(0, 4, 11), (0, 4, 13), (0, 4, 18), (0, 4, 23), (0, 4, 24),
         (0, 4, 25), (0, 4, 26), (0, 5, 0), (0, 5, 17), (0, 6, 12)]
OUT = ROOT / "results_main/mythril"
OUT.mkdir(parents=True, exist_ok=True)


def choose_solc(path):
    s = path.read_text(errors="replace")
    m = re.search(r"pragma\s+solidity\s+([^;]+);", s)
    if not m:
        return "0.4.23"
    expr = m.group(1).strip()
    vers = [tuple(map(int, x)) for x in re.findall(r"(\d+)\.(\d+)\.(\d+)", expr)]
    if not vers:
        return "0.4.23"
    lo = vers[0]
    hi = (lo[0], lo[1] + 1, 0) if "^" in expr else None
    if hi is None:
        # >=X.Y.Z <A.B.C or similar
        mm = re.search(r"<\s*(\d+)\.(\d+)\.(\d+)", expr)
        hi = tuple(map(int, mm.groups())) if mm else (99, 0, 0)
    cand = [v for v in AVAIL if v >= lo and v < hi]
    return ".".join(map(str, cand[-1] if cand else (0, 4, 26)))


def run_one(addr):
    src = ROOT / "data/wild_truth73" / f"{addr}.sol"
    dest = OUT / f"{addr}.json"
    if dest.exists():
        r = json.load(open(dest))
        if r.get("state") == "ok":
            return r
    solv = choose_solc(src)
    cmd = [str(ROOT / ".venv-myth/bin/myth"), "analyze", str(src),
           "--solv", solv, "-o", "json", "--execution-timeout", "90",
           "--solver-timeout", "5000"]
    rec = {"contract": addr, "solc": solv}
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=320)
        out = p.stdout.strip()
        try:
            j = json.loads(out)
        except Exception:
            rec.update(state="error", error=(p.stderr or out)[-500:])
            dest.write_text(json.dumps(rec, ensure_ascii=False, indent=1))
            return rec
        if not j.get("success"):
            rec.update(state="error", error=str(j.get("error"))[:500])
        else:
            issues = []
            for x in j.get("issues", []):
                issues.append({"severity": x.get("severity"),
                               "title": x.get("title"),
                               "swc-id": x.get("swc-id"),
                               "function": x.get("function"),
                               "lineno": x.get("lineno")})
            rec.update(state="ok", issues=issues)
    except subprocess.TimeoutExpired:
        rec.update(state="timeout")
    except Exception as e:
        rec.update(state="error", error=str(e)[:500])
    dest.write_text(json.dumps(rec, ensure_ascii=False, indent=1))
    return rec


addrs = sorted(T)
res = {}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
    futs = {ex.submit(run_one, a): a for a in addrs}
    for i, f in enumerate(concurrent.futures.as_completed(futs), 1):
        r = f.result()
        res[r["contract"]] = r
        if i % 5 == 0 or i == len(addrs):
            ok = sum(1 for x in res.values() if x.get("state") == "ok")
            print(f"progress {i}/{len(addrs)} ok={ok}", flush=True)

for th_name, sev in [("High", {"High"}), ("High+Medium", {"High", "Medium"}),
                     ("High+Medium+Low", {"High", "Medium", "Low"})]:
    ks = [a for a in addrs if res.get(a, {}).get("state") == "ok"]
    pred = {a: any(x["severity"] in sev for x in res[a].get("issues", [])) for a in ks}
    tp = sum(1 for a in ks if T[a] == "true" and pred[a])
    fn = sum(1 for a in ks if T[a] == "true" and not pred[a])
    fp = sum(1 for a in ks if T[a] == "false" and pred[a])
    tn = sum(1 for a in ks if T[a] == "false" and not pred[a])
    p = tp / (tp + fp) * 100 if tp + fp else 0
    r = tp / (tp + fn) * 100 if tp + fn else 0
    f1 = 2 * p * r / (p + r) if p + r else 0
    print(f"{th_name:<16} n={len(ks)} TP={tp} FP={fp} FN={fn} TN={tn} P={p:.1f} R={r:.1f} F1={f1:.1f}")

json.dump({k: {kk: vv for kk, vv in v.items() if kk != "issues"} |
           {"n_issues": len(v.get("issues", [])),
            "high_med": any(x["severity"] in ("High", "Medium") for x in v.get("issues", []))}
           for k, v in res.items()},
          open(ROOT / "results_main/mythril_summary.json", "w"), ensure_ascii=False, indent=1)
