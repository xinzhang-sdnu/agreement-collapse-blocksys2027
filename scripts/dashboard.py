#!/usr/bin/env python3
"""实时进度看板: python scripts/dashboard.py [port]  →  http://localhost:8765"""
import glob
import json
import subprocess
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = ["deepseek-flash", "qwen3.8-flash", "glm-5.3-flash", "glm-5.4", "ernie-5.5-flash-preview",
          "doubao-seed-2-1-lite", "kimi-k2.6", "kimi-k2.6-thinking"]
LABELS = {"deepseek-flash": "DeepSeek V4.1-Flash", "qwen3.8-flash": "Qwen3.8-Flash",
          "glm-5.3-flash": "GLM-5.3-Flash", "glm-5.4": "GLM-5.4", "ernie-5.5-flash-preview": "ERNIE-5.5-Flash",
          "doubao-seed-2-1-lite": "Doubao-Seed-2.1-Lite", "kimi-k2.6": "Kimi K2.6",
          "kimi-k2.6-thinking": "Kimi K2.6 思考档"}
DATASETS = [("curated", "curated 背题基线", 143), ("solidifi", "SolidiFI 全量", 350),
            ("solidifi100", "SolidiFI 抽样", 100), ("solidifi_small", "小合约子集", 64),
            ("solidifi_nl100", "词法中性对照", 100), ("clean", "净例 v2", 15), ("clean_v3", "净例 v4.1", 2)]
CATS = {"access_control", "arithmetic", "bad_randomness", "denial_of_service", "front_running",
        "other", "reentrancy", "short_addresses", "time_manipulation", "unchecked_low_level_calls"}


def bucket(rel_parts):
    first = rel_parts[0] if rel_parts else ""
    if first in CATS:
        return "curated"
    for key, _, _ in DATASETS:
        if first == key:
            return key
    return None


def collect():
    data = {"ts": time.strftime("%H:%M:%S"), "models": {}, "procs": 0, "total_cost": 0.0}
    try:
        data["procs"] = len([p for p in subprocess.run(["pgrep", "-f", "eval_client"],
                                                       capture_output=True, text=True).stdout.split() if p])
    except Exception:
        data["procs"] = -1
    for m in MODELS:
        base = ROOT / f"results_main/{m}"
        buckets = {k: {"ok": 0, "timeout": 0, "error": 0, "files": 0, "cost": 0.0, "lat": 0.0} for k, _, _ in DATASETS}
        for f in glob.glob(str(base / "**" / "*.json"), recursive=True):
            try:
                d = json.load(open(f))
            except Exception:
                continue
            rel = Path(f).relative_to(base).parts
            k = bucket(rel[:-1])
            if k is None:
                continue
            b = buckets[k]
            b["files"] += 1
            b["cost"] += d.get("cost_cny") or 0.0
            s = d.get("state")
            if s == "ok":
                b["ok"] += 1
                b["lat"] += d.get("latency_s") or 0.0
            elif s == "timeout":
                b["timeout"] += 1
            else:
                b["error"] += 1
        for k, _, _ in DATASETS:
            b = buckets[k]
            b["avg_lat"] = round(b["lat"] / b["ok"], 1) if b["ok"] else 0
            b["cost"] = round(b["cost"], 3)
        mc = round(sum(b["cost"] for b in buckets.values()), 2)
        data["total_cost"] = round(data["total_cost"] + mc, 2)
        data["models"][m] = {"label": LABELS.get(m, m), "buckets": buckets, "cost": mc}
    return data


HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><title>BlockSys 实验看板</title>
<style>
body{background:#0d1117;color:#e6edf3;font-family:-apple-system,'PingFang SC',sans-serif;margin:0;padding:24px}
h1{font-size:20px;margin:0 0 4px} .sub{color:#8b949e;font-size:13px;margin-bottom:20px}
.card{background:#161b22;border:1px solid #30363d;border-radius:10px;padding:16px;margin-bottom:16px}
.model{margin-bottom:14px} .mname{font-weight:600;margin-bottom:6px}
.row{display:flex;align-items:center;gap:8px;margin:4px 0;font-size:12px}
.dl{width:130px;color:#8b949e;flex-shrink:0}
.bar{flex:1;height:16px;background:#21262d;border-radius:8px;overflow:hidden;position:relative}
.fill{height:100%;background:linear-gradient(90deg,#238636,#2ea043);transition:width .5s}
.fill.part{background:linear-gradient(90deg,#9e6a03,#d29922)}
.fill.bad{background:linear-gradient(90deg,#8b1a1a,#da3633)}
.pct{width:110px;text-align:right;font-variant-numeric:tabular-nums;color:#8b949e}
.stat{display:inline-block;margin-right:18px} .stat b{font-size:22px;color:#58a6ff}
.big{font-size:28px;color:#3fb950} .warn{color:#d29922}
table{width:100%;border-collapse:collapse;font-size:12px} td{padding:3px 6px;border-top:1px solid #21262d}
.refresh{color:#3fb950;font-size:11px} .spin{display:inline-block;animation:r 1s linear infinite}@keyframes r{to{transform:rotate(360deg)}}
</style></head><body>
<h1>🧪 BlockSys'27 实验看板</h1>
<div class="sub">六模型 × 四数据集 · 数据直读本机 results_main · <span class="refresh">↻ 5s 自动刷新 <span class="spin">⟳</span></span></div>
<div class="card"><span class="stat">总花费 <b class="big" id="cost">—</b></span>
<span class="stat">在跑进程 <b id="procs">—</b></span>
<span class="stat">更新时刻 <b id="ts">—</b></span></div>
<div id="board"></div>
<script>
const DS=[["curated","背题基线",143],["solidifi","SolidiFI 全量",350],["solidifi100","SolidiFI 抽样",100],["solidifi_small","小合约子集",64],["solidifi_nl100","词法中性对照",100],["clean","净例 v2",15],["clean_v3","净例 v4.1",2]];
function bar(ok,to,er,exp){const done=ok+to+er;const p=Math.min(done/exp*100,100);const cls=p>=99.9?'fill':(done?'fill part':'fill bad');return `<div class="row"><div class="dl">${name}</div><div class="bar"><div class="${cls}" style="width:${p}%"></div></div><div class="pct">${ok}/${exp} ${to?`⏱${to}`:''} ${er?`✗${er}`:''}</div></div>`}
let name='';
function render(d){document.getElementById('cost').textContent='¥'+d.total_cost.toFixed(2);
document.getElementById('procs').textContent=d.procs;document.getElementById('ts').textContent=d.ts;
let h='';for(const[m,v]of Object.entries(d.models)){h+=`<div class="card"><div class="mname">${v.label} <span style="color:#8b949e;font-weight:400;font-size:12px">¥${v.cost.toFixed(2)}</span></div>`;
for(const[k,lab,exp]of DS){const b=v.buckets[k];name=lab;h+=bar(b.ok,b.timeout,b.error,exp);}
h+='</div>';}
document.getElementById('board').innerHTML=h;}
async function tick(){try{const r=await fetch('/api/progress');render(await r.json())}catch(e){}}
tick();setInterval(tick,5000);
</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/api/progress"):
            body = json.dumps(collect(), ensure_ascii=False).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML.encode())


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    print(f"看板: http://localhost:{port}")
    HTTPServer(("127.0.0.1", port), H).serve_forever()
