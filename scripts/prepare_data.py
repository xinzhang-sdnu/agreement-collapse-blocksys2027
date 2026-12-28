#!/usr/bin/env python3
"""主实验数据就位：curated 143 按类分桶 + SolidiFI 350 归一化复制。"""
import csv
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURATED = ROOT / "data/smartbugs-curated"
SOLIDIFI = ROOT / "data/solidifi-benchmark/buggy_contracts"
MAIN = ROOT / "data/main"

CAT_MAP = {
    "Re-entrancy": "reentrancy",
    "Timestamp-Dependency": "timestamp_dependency",
    "Unchecked-Send": "unchecked_send",
    "Unhandled-Exceptions": "unhandled_exceptions",
    "tx.origin": "tx_origin",
    "Overflow-Underflow": "overflow_underflow",
    "TOD": "tod",
}


def bucket_curated():
    out = MAIN / "curated"
    entries = json.loads((CURATED / "vulnerabilities.json").read_text())
    rows = []
    for e in entries:
        rel = Path(e["path"]).relative_to("dataset")
        cat = rel.parts[0]
        src = CURATED / e["path"]
        dst_dir = out / cat
        dst_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(src, dst_dir / src.name)
        cats = sorted({v["category"] for v in e["vulnerabilities"]})
        rows.append([str(dst_dir / src.name), cat, 1, "|".join(cats)])
    with open(MAIN / "curated_manifest.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["file", "category", "label", "all_categories"])
        w.writerows(rows)
    from collections import Counter

    print("[curated] 分桶完成:", dict(Counter(r[1] for r in rows)), "共", len(rows))


def bucket_solidifi():
    out = MAIN / "solidifi"
    rows = []
    for d in sorted(SOLIDIFI.iterdir()):
        if not d.is_dir():
            continue
        cat = CAT_MAP.get(d.name, d.name.lower().replace(" ", "_"))
        n = 0
        for p in sorted(d.glob("*.sol")):
            dst_dir = out / cat
            dst_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy(p, dst_dir / p.name)
            rows.append([str(dst_dir / p.name), cat, 1])
            n += 1
        print(f"  {d.name} -> {cat}: {n} 份")
    with open(MAIN / "solidifi_manifest.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["file", "category", "label"])
        w.writerows(rows)
    print("[solidifi] 共", len(rows), "份")


if __name__ == "__main__":
    MAIN.mkdir(parents=True, exist_ok=True)
    bucket_curated()
    bucket_solidifi()
