#!/usr/bin/env python3
"""多模型结果对比：召回/类型命中/一致性/成本。用法: python scripts/compare_models.py [数据集目录名]"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = ["deepseek-flash", "qwen3.8-flash", "glm-5.3-flash", "ernie-5.5-flash-preview",
          "doubao-seed-2-1-lite", "kimi-k2.6"]
TYPE_ALIAS = {
    "access_control": {"access_control", "access control", "access-control", "authorization", "ownership", "constructor", "delegatecall", "selfdestruct", "unprotected", "suicide", "arbitrary_storage_write", "storage_write"},
    "arithmetic": {"arithmetic", "integer_overflow", "overflow", "underflow", "overflow_underflow", "arithmetic_overflow"},
    "bad_randomness": {"bad_randomness", "randomness", "random", "weak_prng", "prng"},
    "denial_of_service": {"denial_of_service", "dos", "denial", "liveness", "gas_griefing"},
    "front_running": {"front_running", "frontrunning", "front-running", "race", "race_condition", "mev"},
    "reentrancy": {"reentrancy", "reentrancy_eth", "reentrancy_no_eth", "recursive_call"},
    "short_addresses": {"short_addresses", "short_address", "short_address_attack"},
    "time_manipulation": {"time_manipulation", "timestamp", "time", "block_timestamp", "dependency"},
    "unchecked_low_level_calls": {"unchecked_low_level_calls", "unchecked_lowlevel", "unchecked_call", "low_level", "call", "unchecked_return", "send", "ether_transfer"},
    "other": set(),
    "tx_origin": {"tx_origin", "tx.origin", "origin", "tx_origin_usage"},
    "unchecked_send": {"unchecked_send", "send", "transfer", "unchecked", "call", "ether_transfer", "low_level"},
    "unhandled_exceptions": {"unhandled_exceptions", "exception", "unhandled", "try", "catch", "revert"},
    "tod": {"tod", "transaction_order", "order_dependence", "order", "race", "front"},
    "timestamp_dependency": {"timestamp_dependency", "timestamp", "time", "block_timestamp", "dependency"},
}
SOLIDIFI_CAT_MAP = {"Re-entrancy": "reentrancy", "Timestamp-Dependency": "timestamp_dependency",
                    "Unchecked-Send": "unchecked_send", "Unhandled-Exceptions": "unhandled_exceptions",
                    "tx.origin": "tx_origin", "Overflow-Underflow": "overflow_underflow", "TOD": "tod"}


def file_key(d, dataset):
    """唯一键: SolidiFI 用 (类别, 文件名) 防 50 名跨类重名; 其他用文件名."""
    parts = Path(d["file"]).parts
    if dataset == "solidifi" and len(parts) >= 2:
        cat = SOLIDIFI_CAT_MAP.get(parts[-2], parts[-2])
        return (cat, parts[-1])
    return parts[-1]


def norm_type(t, cat):
    if not t:
        return False
    t = t.lower().strip().replace(" ", "_").replace("-", "_")
    alias = TYPE_ALIAS.get(cat, set())
    if t in alias or t == cat:
        return True
    for a in alias:
        if a in t or t in a:
            return True
    return False


CATS = {"access_control", "arithmetic", "bad_randomness", "denial_of_service", "front_running",
        "other", "reentrancy", "short_addresses", "time_manipulation", "unchecked_low_level_calls"}


def main(dataset="curated"):
    cat_of = {}
    mf = ROOT / f"data/main/{dataset}_manifest.csv"
    if not mf.exists():
        sys.exit(f"无清单 {mf}")
    for r in csv.DictReader(open(mf)):
        key = (SOLIDIFI_CAT_MAP.get(r["category"], r["category"]), Path(r["file"]).name) if dataset == "solidifi" else Path(r["file"]).name
        cat_of[key] = r["category"]

    rows = []
    verdicts = {}
    total_n = len(cat_of)
    for m in MODELS:
        base = ROOT / f"results_main/{m}"
        if dataset == "curated":
            fs = [f for f in base.rglob("*.json") if f.parent.name in CATS and f.parent.parent == base]
        else:
            d_dir = base / dataset
            fs = list(d_dir.rglob("*.json")) if d_dir.exists() else []
        n = ok = hit = tok = 0
        cost = lat = 0.0
        states = {"ok": 0, "timeout": 0, "api_error": 0}
        per_file = {}
        for f in fs:
            d = json.loads(f.read_text())
            key = file_key(d, dataset)
            if key not in cat_of:
                continue
            per_file[key] = d
            n += 1
            states[d.get("state", "?")] = states.get(d.get("state", "?"), 0) + 1
            if d.get("state") != "ok":
                continue
            ok += 1
            v = d.get("verdict") or {}
            vul = bool(v.get("vulnerable"))
            hit += int(vul)
            tok += int(vul and norm_type(str(v.get("type")), cat_of.get(key, "")))
            cost += d.get("cost_cny") or 0.0
            lat += d.get("latency_s") or 0.0
        rows.append({
            "model": m, "n": n, "ok": ok, "recall": hit / ok if ok else 0,
            "type_hit": tok / ok if ok else 0,
            "cost": cost, "avg_lat": lat / ok if ok else 0,
            "timeout": states.get("timeout", 0), "api_err": states.get("api_err", 0),
            "done": n / total_n,
        })
        verdicts[m] = per_file

    print(f"{'模型':<28}{'进度':>8}{'ok':>6}{'召回':>8}{'类型对':>8}{'均延迟':>8}{'花费¥':>9}{'超时':>6}{'错':>4}")
    for r in rows:
        print(f"{r['model']:<28}{r['done']:>7.0%}{r['ok']:>6}{r['recall']:>8.0%}{r['type_hit']:>8.0%}{r['avg_lat']:>7.1f}s{r['cost']:>9.3f}{r['timeout']:>6}{r['api_err']:>4}")

    done_all = [m for m in MODELS if verdicts.get(m) and len(verdicts[m]) >= total_n * 0.99]
    if len(done_all) >= 2:
        print(f"\n两两判定一致率（仅双方都 ok 的合约）:")
        header = "  " + "".join(f"{m[:14]:>16}" for m in done_all)
        print(header)
        for a in done_all:
            line = f"{a[:14]:>16}"
            for b in done_all:
                if a == b:
                    line += f"{'—':>16}"
                    continue
                common = set(verdicts[a]) & set(verdicts[b])
                def vv(m2, k2):
                    return bool((verdicts[m2][k2].get("verdict") or {}).get("vulnerable"))
                agree = sum(1 for k in common if vv(a, k) == vv(b, k))
                line += f"{agree / len(common):>15.0%} " if common else f"{'n/a':>16}"
            print(line)
    out = ROOT / f"results_main/_compare_{dataset}.csv"
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"\n明细已存: {out}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "curated")
