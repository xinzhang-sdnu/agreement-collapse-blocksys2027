#!/usr/bin/env python3
"""SolidiFI 词法中性化：去注释 + 抹平类别自曝型变量名后缀。"""
import glob, os, re, shutil, csv

SRC = "data/main/solidifi"
DST = "data/main/solidifi_nl100"
K = 100
SUFFIX = re.compile(r"_(re_ent|tod|send|unhandled|underflow|overflow|origin|timestamp|dep|exception)\d*")

def strip_comments(src):
    src = re.sub(r"/\*.*?\*/", " ", src, flags=re.S)
    src = re.sub(r"//[^\n]*", " ", src)
    return src

files = sorted(glob.glob(f"{SRC}/*/*.sol"))
step = len(files) / K
sample = [files[int(i * step)] for i in range(K)]
os.makedirs(DST, exist_ok=True)
rows = []
for f in sample:
    cat = f.split("/")[-2]
    code = open(f, errors="replace").read()
    code = strip_comments(code)
    code = SUFFIX.sub("_x", code)
    dst = f"{DST}/{cat}__{os.path.basename(f)}"
    open(dst, "w").write(code)
    rows.append([dst, cat, 1])
with open(f"{DST}_manifest.csv", "w", newline="") as fp:
    w = csv.writer(fp); w.writerow(["file", "category", "label"]); w.writerows(rows)
print(f"中性化样本 {len(rows)} 份已生成；示例标识符检查:")
import random
s = open(rows[0][0]).read()
print("  残留自曝后缀:", len(re.findall(r"_(re_ent|tod|send|unhandled|underflow|overflow|origin)\d*", s)))
print("  中性化标识符示例:", re.findall(r"\b\w+_x\b", s)[:5])
