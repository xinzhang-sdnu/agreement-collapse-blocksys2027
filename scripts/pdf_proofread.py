import re

txt = open("/tmp/pdftext.txt").read()
checks = {
    "stray-lbrace": r"\{(?=[a-z]+ [a-z])",
    "orphan-percent": r"[^\\]%",
    "Anonymous": r"Anonymous",
    "questionmark-refs": r"(Fig\.|Table|Section)\s*\?\?",
    "curly-in-text": r"\{code\}|\{\{",
    "double-hyphen-artifact": r"[a-z]-\s[a-z]",
    "yuan-symbol": r"¥",
    "usd-note": r"USD",
}
for name, pat in checks.items():
    ms = re.findall(pat, txt)
    print(f"{name}: {len(ms)}" + (f" -> {ms[:6]}" if ms else ""))

cjk = len(re.findall(r"[\u4e00-\u9fff]", txt))
print("cjk-chars:", cjk)

m = re.search(r"Abstract\.(.*?)\s*Keywords", txt, re.S)
if m:
    print("abstract-pdf-words:", len(m.group(1).split()))

# check the appendix prompt actually shows {code} braces as literals
i = txt.find("智能合约安全审计员")
print("prompt-found:", i >= 0)
if i >= 0:
    seg = txt[i:i + 260]
    print("prompt-segment:", seg.replace("\n", " | ")[:250])
