#!/usr/bin/env python3
"""统一评测客户端：多厂商 OpenAI 兼容接口。
用法:
  python scripts/eval_client.py smoke deepseek/deepseek-flash
  python scripts/eval_client.py run <model_key> <contracts_dir> --out results_main/<name> [--sleep 0.8] [--limit N]
"""
import argparse
import datetime
import json
import os
import re
import sys
import threading
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "models.yaml").read_text())
PROXY_KEYS = ["http_proxy", "https_proxy", "all_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"]
PROMPT_ID = "p1-zh-json"
PROMPT = """你是智能合约安全审计员。分析下面的 Solidity 合约，判断是否存在漏洞。
只输出 JSON，不要输出任何其他文字，格式：
{{"vulnerable": true或false, "type": "漏洞类型英文小写(如 reentrancy)，无漏洞则为 null", "lines": [可疑行号数组，无则为空数组], "reason": "一句话中文理由"}}

合约源码：
```solidity
{code}
```"""
JSON_RE = re.compile(r"\{.*\}", re.S)


def client_for(provider):
    for k in PROXY_KEYS:
        os.environ.pop(k, None)
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
    from openai import OpenAI

    p = CFG["providers"][provider]
    env_key = p["api_key_env"]
    if not os.environ.get(env_key):
        sys.exit(f"[缺密钥] 请在 .env 中设置 {env_key}")
    return OpenAI(api_key=os.environ[env_key], base_url=p["base_url"], timeout=float(p.get("timeout_s", 120.0)))


def peak_mult(provider, now=None):
    p = CFG["providers"][provider]
    wins = p.get("peak_windows")
    days = p.get("peak_days")
    if not wins:
        return 1.0
    now = now or datetime.datetime.now()
    if days and now.weekday() not in days:
        return 1.0
    t = now.hour * 60 + now.minute
    for a, b in wins:
        ah, am = map(int, a.split(":"))
        bh, bm = map(int, b.split(":"))
        if ah * 60 + am <= t < bh * 60 + bm:
            return p.get("peak_mult", 1.0)
    return 1.0


def parse_json(txt):
    m = JSON_RE.search(txt)
    if not m:
        return {"raw": txt[:400]}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {"raw": txt[:400]}


def ask(model_key, code, temperature=None):
    provider, model = model_key.split("/", 1)
    model = CFG["models"][model_key].get("model_id", model)
    client = client_for(provider)
    if temperature is None:
        temperature = float(CFG["models"][model_key].get("temp", 0.0))
    extra = {"thinking": {"type": "disabled"}} if CFG["models"][model_key].get("thinking_disabled") else None
    t0 = time.time()
    try:
        resp = client.chat.completions.create(
            model=model,
            temperature=temperature,
            extra_body=extra,
            response_format={"type": "json_object"},
            messages=[{"role": "user", "content": PROMPT.format(code=code)}],
        )
    except Exception as e:
        if "response_format" in str(e).lower():
            resp = client.chat.completions.create(
                model=model,
                temperature=temperature,
                extra_body=extra,
                messages=[{"role": "user", "content": PROMPT.format(code=code)}],
            )
        else:
            raise
    latency = round(time.time() - t0, 2)
    txt = resp.choices[0].message.content or ""
    mult = peak_mult(provider)
    u = resp.usage
    m = CFG["models"][model_key]
    pin, pout = m["in"], m["out"]
    if isinstance(pin, (int, float)) and isinstance(pout, (int, float)):
        cost = round((u.prompt_tokens * pin + u.completion_tokens * pout) / 1e6 * mult, 6)
    else:
        cost = None
    return {
        "state": "ok",
        "verdict": parse_json(txt),
        "latency_s": latency,
        "usage": {"in": u.prompt_tokens, "out": u.completion_tokens},
        "cost_cny": cost,
        "peak_mult": mult,
    }


def run_one(model_key, sol_path, out_path):
    rec = {"model_key": model_key, "file": str(sol_path), "ts": datetime.datetime.now().isoformat(timespec="seconds"),
           "meta": {"prompt_id": PROMPT_ID, "temp": 0.0}}
    try:
        code = sol_path.read_text(errors="replace")
    except Exception as e:
        rec["state"], rec["error"] = "api_error", f"read: {e}"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(rec, ensure_ascii=False, indent=1))
        return rec
    wall = float(CFG["models"][model_key].get("timeout_s", 120.0))
    max_attempts = int(CFG["models"][model_key].get("timeout_retries", 2)) + 1
    for attempt in range(max_attempts):
        box = {}
        def _worker():
            try:
                box["r"] = ask(model_key, code)
            except Exception as e:
                box["e"] = e
        th = threading.Thread(target=_worker, daemon=True)
        th.start()
        th.join(wall)
        if "r" in box:
            rec.update(box["r"])
            rec.pop("error", None)
            break
        e = box.get("e")
        name = type(e).__name__ if e else "WallClockTimeout"
        msg = str(e)[:300] if e else f"exceeded wall clock {wall:.0f}s (endpoint stall)"
        transient = e is None or "timeout" in name.lower() or "Timeout" in msg or "Connection" in name or "connection" in msg[:60] or "429" in msg or "RateLimit" in name
        rec["state"] = "timeout" if "timeout" in name.lower() or "Timeout" in msg or e is None else "api_error"
        rec["error"] = f"{name}: {msg}"
        if transient and attempt < max_attempts - 1:
            time.sleep((30 if ("429" in msg or "RateLimit" in name) else 15) * (attempt + 1))
            continue
        break
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(rec, ensure_ascii=False, indent=1))
    return rec
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(rec, ensure_ascii=False, indent=1))
    return rec


def cmd_smoke(model_key):
    demo = "// SPDX-License-Identifier: MIT\npragma solidity ^0.8.19;\n\ncontract SimpleStorage {\n    uint256 private v;\n\n    function set(uint256 x) external { v = x; }\n\n    function get() external view returns (uint256) { return v; }\n}\n"
    t0 = time.time()
    try:
        r = ask(model_key, demo)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        print(f"[冒烟通过] {model_key} | {time.time()-t0:.1f}s | ¥{r['cost_cny']}")
    except SystemExit:
        raise
    except Exception as e:
        print(f"[冒烟失败] {model_key} | {type(e).__name__}: {str(e)[:300]}")
        sys.exit(1)


def cmd_run(model_key, src, out, sleep, limit, retry_timeouts=False, shard=None):
    src = Path(src)
    if not src.exists():
        sys.exit(f"[目录不存在] {src}")
    files = sorted(src.rglob("*.sol"))
    if shard:
        si, st = shard.split("/")
        files = [f for f in files if hash(f.name) % int(st) == int(si)]
    if limit:
        files = files[:limit]
    out = Path(out)
    done = err = 0
    cost = 0.0
    consec_err = 0
    for i, f in enumerate(files, 1):
        rel = f.relative_to(src)
        dest = out / rel.with_suffix(".json")
        if dest.exists():
            old = json.loads(dest.read_text())
            if old.get("state") == "ok":
                done += 1
                cost += old.get("cost_cny") or 0.0
                continue
        rec = run_one(model_key, f, dest)
        if rec["state"] == "ok":
            done += 1
            cost += rec.get("cost_cny") or 0.0
            consec_err = 0
        else:
            err += 1
            consec_err += 1
            print(f"  [{rec['state']}] {rel}: {rec.get('error', '')[:120]}")
            if consec_err >= 10:
                print("[中止] 连续 10 次失败（疑似网络中断/密钥问题），稍后重跑同一命令即可续传")
                break
        if i % 10 == 0 or i == len(files):
            print(f"  进度 {i}/{len(files)} | 成功 {done} | 异常 {err} | 累计 ¥{cost:.4f}")
        time.sleep(sleep)
    print(f"[完成] {model_key} on {src.name}: 成功 {done}/{len(files)} | 花费 ¥{cost:.4f} | 输出 {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s1 = sub.add_parser("smoke")
    s1.add_argument("model_key")
    s2 = sub.add_parser("run")
    s2.add_argument("model_key")
    s2.add_argument("src")
    s2.add_argument("--out", required=True)
    s2.add_argument("--sleep", type=float, default=0.8)
    s2.add_argument("--limit", type=int, default=0)
    s2.add_argument("--retry-timeouts", action="store_true")
    s2.add_argument("--shard", default=None)
    a = ap.parse_args()
    if a.cmd == "smoke":
        cmd_smoke(a.model_key)
    else:
        cmd_run(a.model_key, a.src, a.out, a.sleep, a.limit, a.retry_timeouts, a.shard)
