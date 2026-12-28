#!/usr/bin/env python3
"""野外集分层采样: 从 smartbugs-wild 元数据抽样 130 份候选 → 下载后按大小过滤.
用法: python scripts/sample_wild.py [候选数,默认130]
"""
import csv
import random
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT / "data/_wild_repo"
N_CAND = int(sys.argv[1]) if len(sys.argv) > 1 else 130


def main():
    # 仓库里实际存在的 .sol 文件
    r = subprocess.run(["git", "ls-tree", "-r", "--name-only", "HEAD"],
                       cwd=REPO, capture_output=True, text=True, check=True)
    avail = {Path(p).stem: p for p in r.stdout.split() if p.endswith(".sol")}
    print(f"仓库合约文件: {len(avail)}")

    rows = []
    with open(REPO / "contracts.csv") as f:
        for row in csv.DictReader(f):
            addr = row["address"].strip().lower()
            if addr in avail:
                rows.append(row)
    print(f"与 CSV 匹配: {len(rows)}")

    # 分层: 创建年份 (2016-2019) x 编译器主版本 (0.4.x, 0.5.x, 0.6+)
    def bucket(row):
        year = row["creation_date"][:4]
        cv = row["compiler_version"].lstrip("v")
        ver = "0.4.x" if cv.startswith("0.4.") else ("0.5.x" if cv.startswith("0.5.") else "0.6+")
        return f"{year}|{ver}"

    by_bucket = {}
    for row in rows:
        by_bucket.setdefault(bucket(row), []).append(row)
    print("分层分布:", dict(sorted(Counter({k: len(v) for k, v in by_bucket.items()}).items())))

    rng = random.Random(2027)
    per_bucket = max(1, N_CAND // max(len(by_bucket), 1))
    picked = []
    for k in sorted(by_bucket):
        cand = by_bucket[k]
        rng.shuffle(cand)
        picked += cand[:per_bucket]
    rng.shuffle(picked)
    picked = picked[:N_CAND]
    print(f"候选: {len(picked)} (每层 ≤{per_bucket})")

    # 稀疏拉取这些文件
    paths = [avail[row["address"].strip().lower()] for row in picked]
    subprocess.run(["git", "sparse-checkout", "set", "--no-cone", *paths],
                   cwd=REPO, check=True)
    got = [REPO / p for p in paths if (REPO / p).exists()]
    sizes = [(p.stat().st_size, p) for p in got]
    small = [s for s in sizes if s[0] < 1024]
    big = [s for s in sizes if s[0] > 51200]
    print(f"已下载: {len(got)} | 过小(<1KB): {len(small)} | 过大(>50KB): {len(big)}")

    out = ROOT / "data/wild_raw"
    out.mkdir(exist_ok=True)
    manifest = []
    for size, p in sorted(sizes, reverse=True):
        if size < 1024 or size > 51200:
            continue
        dst = out / p.name
        dst.write_bytes(p.read_bytes())
        row = next(r for r in picked if avail[r["address"].strip().lower()] == str(p.relative_to(REPO)))
        manifest.append({"file": str(dst), "address": row["address"], "name": row["name"],
                         "compiler": row["compiler_version"], "created": row["creation_date"][:10],
                         "tx": row["nb_transaction"], "size": size})
    import json
    (ROOT / "data/wild_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1))
    print(f"野外集候选: {len(manifest)} 份 → data/wild_raw/ (清单 data/wild_manifest.json)")
    print("大小分布: min=%d 中位=%d max=%d" % (
        min(m["size"] for m in manifest),
        sorted(m["size"] for m in manifest)[len(manifest)//2],
        max(m["size"] for m in manifest)))


if __name__ == "__main__":
    main()
