import json, re

# B-zone contract numbers from the review sheet
sheet = open("notes/wild-review-sheet.md", encoding="utf-8", errors="ignore").read()
bz = re.findall(r"^## (\d+)\. (0x[0-9a-f]+)…?\s+\[B-有分歧\]", sheet, re.M)
print(f"B-zone entries: {len(bz)}")

truth = json.load(open("data/wild_truth_merged.json"))
tset = set(truth["truth"].keys())
excl = truth["excluded"]

def match(a):
    p = a.rstrip("…")
    hits = [t for t in (tset | set(excl.keys())) if t.startswith(p)]
    return hits[0] if len(hits) == 1 else None

survive = [match(a) for _, a in bz if match(a) in tset]
excluded_bz = [(match(a), excl[match(a)]) for _, a in bz if match(a) in excl]
print(f"B-zone surviving into truth(73): {len([s for s in survive if s])}")
print(f"B-zone excluded: {len(excluded_bz)} -> {[w for _, w in excluded_bz][:30]}")

az = re.findall(r"^## (\d+)\. (0x[0-9a-f]+)…?\s+\[([^\]]+)\]", sheet, re.M)
from collections import Counter
print(Counter(tag for _, _, tag in az))
