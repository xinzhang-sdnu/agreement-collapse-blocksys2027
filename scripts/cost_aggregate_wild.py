import json, glob, os

MODELS = {"deepseek-flash": "DeepSeek", "qwen3.8-flash": "Qwen", "kimi-k2.6": "Kimi",
          "ernie-5.5-flash-preview": "ERNIE", "doubao-seed-2-1-lite": "Doubao"}

out_lines = []
for model, name in MODELS.items():
    files = sorted(glob.glob(f"results_main/{model}/wild/*.json"))
    n_ok = n_err = 0
    tin = tout = 0.0
    lat = []
    cost = 0.0
    for f in files:
        try:
            r = json.load(open(f))
        except Exception:
            continue
        if r.get("state") == "ok":
            n_ok += 1
            u = r.get("usage", {})
            tin += u.get("in", 0)
            tout += u.get("out", 0)
            cost += r.get("cost_cny") or 0.0
            if r.get("latency_s") is not None:
                lat.append(r["latency_s"])
        else:
            n_err += 1
    if n_ok:
        out_lines.append(
            f"{name}: ok={n_ok} err={n_err} tok_in/c={tin/n_ok:.0f} tok_out/c={tout/n_ok:.0f} "
            f"lat_mean={sum(lat)/len(lat):.1f}s cost_sum=¥{cost:.2f} cost/c=¥{cost/n_ok:.4f}")
    else:
        out_lines.append(f"{name}: NO OK RECORDS ({len(files)} files)")

open("/tmp/cost_agg2.txt", "w").write("\n".join(out_lines) + "\n")
