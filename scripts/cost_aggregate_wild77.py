import json, glob

truth = json.load(open("data/wild_truth_merged.json"))
compilable = set(truth["truth"].keys()) | {a for a, why in truth["excluded"].items() if "不可编译" not in why}
print(f"compilable basis n={len(compilable)}")

MODELS = {"deepseek-flash": "DeepSeek", "qwen3.8-flash": "Qwen", "kimi-k2.6": "Kimi",
          "ernie-5.5-flash-preview": "ERNIE", "doubao-seed-2-1-lite": "Doubao"}
PRICES = {"deepseek-flash": (1.0, 4.0), "qwen3.8-flash": (0.8, 2.7), "kimi-k2.6": (6.5, 27.0),
          "ernie-5.5-flash-preview": (2.0, 8.0), "doubao-seed-2-1-lite": (0.8, 2.7)}

rows = []
for model, name in MODELS.items():
    n = tin = tout = 0
    lat = []
    for f in sorted(glob.glob(f"results_main/{model}/wild/*.json")):
        try:
            r = json.load(open(f))
        except Exception:
            continue
        if r.get("state") != "ok":
            continue
        key = r.get("file", "")
        addr = [a for a in compilable if a in key]
        if not addr:
            continue
        n += 1
        u = r.get("usage", {})
        tin += u.get("in", 0)
        tout += u.get("out", 0)
        if r.get("latency_s") is not None:
            lat.append(r["latency_s"])
    pi, po = PRICES[model]
    cost = (tin / 1e6 * pi) + (tout / 1e6 * po)
    rows.append(f"{name}: n77ok={n} tok_in/c={tin/max(n,1):.0f} tok_out/c={tout/max(n,1):.0f} "
                f"lat={sum(lat)/max(len(lat),1):.1f}s cost77=¥{cost:.2f} cost/c=¥{cost/max(n,1):.4f}")

open("/tmp/cost77.txt", "w").write("\n".join(rows) + "\n")
