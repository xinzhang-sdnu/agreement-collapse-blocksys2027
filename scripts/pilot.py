import csv
import json
import os
import shutil
import sys
import tarfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CURATED = ROOT / "data/smartbugs-curated/dataset/reentrancy"
SAMPLES = ROOT / "data/smartbugs/samples/0.4.x"
PILOT = ROOT / "data/smartbugs/pilot_contracts"
MANIFEST = ROOT / "pilot_manifest.csv"
LLM_DIR = ROOT / "results_llm/pilot"
SLITHER_RES = ROOT / "data/smartbugs/results/slither-0.11.6"
MATRIX_CSV = ROOT / "pilot_matrix.csv"

PROXY_KEYS = ("http_proxy", "https_proxy", "all_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY")
SAMPLE_EXCLUDE = {"BecToken.sol", "SimpleDAO.sol"}
N_VULN, N_CLEAN = 20, 8

PROMPT = """你是智能合约安全审计员。分析下面的 Solidity 合约，判断是否存在漏洞。
只输出 JSON，不要输出任何其他文字，格式：
{{"vulnerable": true或false, "type": "漏洞类型英文小写(如 reentrancy)，无漏洞则为 null", "lines": [可疑行号数组，无则为空数组], "reason": "一句话中文理由"}}

合约源码：
```solidity
{code}
```"""


def cmd_build():
    if PILOT.exists():
        shutil.rmtree(PILOT)
    PILOT.mkdir(parents=True)
    rows = []
    for p in sorted(CURATED.glob("*.sol"))[:N_VULN]:
        shutil.copy(p, PILOT / p.name)
        rows.append((p.name, 1, "curated_reentrancy"))
    cleans = [p for p in sorted(SAMPLES.glob("*.sol")) if p.name not in SAMPLE_EXCLUDE]
    for p in cleans[:N_CLEAN]:
        shutil.copy(p, PILOT / p.name)
        rows.append((p.name, 0, "samples_provisional"))
    with open(MANIFEST, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["file", "label", "source"])
        w.writerows(rows)
    n_v = sum(1 for r in rows if r[1] == 1)
    print(f"清单已生成: {MANIFEST}")
    print(f"正例(reentrancy): {n_v} 份 | 负例(samples,标签暂定): {len(rows) - n_v} 份")
    print(f"合约已复制到: {PILOT}")


def load_client():
    for k in PROXY_KEYS:
        os.environ.pop(k, None)
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
    from openai import OpenAI

    return OpenAI(
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url="https://api.deepseek.com",
        timeout=180,
    )


def cmd_llm():
    LLM_DIR.mkdir(parents=True, exist_ok=True)
    client = load_client()
    rows = list(csv.DictReader(open(MANIFEST)))
    total_cost = 0.0
    done = 0
    for i, r in enumerate(rows, 1):
        outp = LLM_DIR / (Path(r["file"]).stem + ".json")
        if outp.exists():
            done += 1
            continue
        code = (PILOT / r["file"]).read_text()
        ok = False
        for attempt in (1, 2, 3):
            try:
                resp = client.chat.completions.create(
                    model="deepseek-chat",
                    messages=[{"role": "user", "content": PROMPT.format(code=code)}],
                    temperature=0,
                    max_tokens=300,
                    response_format={"type": "json_object"},
                )
                v = json.loads(resp.choices[0].message.content)
                cost = resp.usage.prompt_tokens / 1e6 * 1.0 + resp.usage.completion_tokens / 1e6 * 4.0
                v["_meta"] = {
                    "file": r["file"],
                    "true_label": int(r["label"]),
                    "cost_cny": round(cost, 6),
                }
                outp.write_text(json.dumps(v, ensure_ascii=False, indent=2))
                total_cost += cost
                done += 1
                flag = "漏洞" if v.get("vulnerable") else "干净"
                print(f"[{done}/{len(rows)}] {r['file']} -> {flag} ({v.get('type')}) ¥{cost:.4f}")
                ok = True
                break
            except Exception as e:
                print(f"  {r['file']} 第{attempt}次失败: {e}")
                time.sleep(5)
        if not ok:
            print(f"  {r['file']} 三次重试均失败，已跳过")
        time.sleep(1.5)
    print(f"\nLLM 完成 {done}/{len(rows)}，本轮新增花费约 ¥{total_cost:.3f}")


def parse_slither():
    verdicts = {}
    if not SLITHER_RES.exists():
        return verdicts
    for jf in SLITHER_RES.glob("*/*/*.json"):
        name = jf.parent.name
        ts = jf.parent.parent.name
        if name not in verdicts or ts > verdicts[name][0]:
            verdicts[name] = (ts, jf)
    out = {}
    for name, (ts, jf) in verdicts.items():
        try:
            d = json.load(open(jf))
            tar_name = d.get("result", {}).get("output")
            if not tar_name:
                out[name] = (None, "no-output")
                continue
            tar_path = jf.parent / tar_name
            with tarfile.open(tar_path) as t:
                member = [m for m in t.getnames() if m.endswith(".json")][0]
                raw = json.loads(t.extractfile(member).read())
            dets = raw.get("results", {}).get("detectors", [])
            checks = [(x.get("impact"), x.get("check")) for x in dets]
            vul = any(imp in ("High", "Medium") for imp, _ in checks)
            out[name] = (1 if vul else 0, ",".join(f"{c}({i})" for i, c in checks if i != "Informational") or "仅informational")
        except Exception as e:
            out[name] = (None, f"parse-error:{e}")
    return out


def confusion(name, pairs):
    tp = sum(1 for y, p in pairs if y == 1 and p == 1)
    fp = sum(1 for y, p in pairs if y == 0 and p == 1)
    fn = sum(1 for y, p in pairs if y == 1 and p == 0)
    tn = sum(1 for y, p in pairs if y == 0 and p == 0)
    prec = tp / (tp + fp) if tp + fp else 0
    rec = tp / (tp + fn) if tp + fn else 0
    acc = (tp + tn) / len(pairs) if pairs else 0
    print(f"\n[{name}] 2x2 混淆矩阵 (真实=行, 判定=列)")
    print(f"              判有漏洞   判无漏洞")
    print(f"  真有漏洞      TP={tp:<4}    FN={fn:<4}")
    print(f"  真无漏洞      FP={fp:<4}    TN={tn:<4}")
    print(f"  精确率 P={prec:.2f} | 召回率 R={rec:.2f} | 准确率 Acc={acc:.2f}  (n={len(pairs)})")
    return tp, fp, fn, tn


def cmd_collect():
    rows = list(csv.DictReader(open(MANIFEST)))
    slither = parse_slither()
    out_rows = []
    slither_pairs, llm_pairs = [], []
    for r in rows:
        f = r["file"]
        stem = Path(f).stem
        label = int(r["label"])
        sv, sdetail = slither.get(f, (None, "no-run"))
        llm_v, llm_type, llm_cost = None, "", ""
        lp = LLM_DIR / (stem + ".json")
        if lp.exists():
            v = json.load(open(lp))
            if v.get("_meta", {}).get("error"):
                llm_v = None
            else:
                llm_v = 1 if v.get("vulnerable") else 0
                llm_type = v.get("type") or ""
                llm_cost = v.get("_meta", {}).get("cost_cny", "")
        if sv is not None:
            slither_pairs.append((label, sv))
        if llm_v is not None:
            llm_pairs.append((label, llm_v))
        out_rows.append([f, label, r["source"], sv, sdetail, llm_v, llm_type, llm_cost])
    with open(MATRIX_CSV, "w", newline="") as fcsv:
        w = csv.writer(fcsv)
        w.writerow(["file", "true_label", "source", "slither_vul", "slither_detail", "llm_vul", "llm_type", "llm_cost_cny"])
        w.writerows(out_rows)
    if slither_pairs:
        confusion("Slither", slither_pairs)
    if llm_pairs:
        confusion("DeepSeek", llm_pairs)
    if not slither_pairs and not llm_pairs:
        print("还没有可汇总的结果：先跑 slither 批量和 llm 批量")
    missing_llm = [r["file"] for r in rows if not (LLM_DIR / (Path(r["file"]).stem + ".json")).exists()]
    missing_sl = [r["file"] for r in rows if r["file"] not in slither]
    if missing_llm:
        print(f"\nLLM 未覆盖 {len(missing_llm)} 份: {missing_llm[:3]}{'...' if len(missing_llm) > 3 else ''}")
    if missing_sl:
        print(f"Slither 未覆盖 {len(missing_sl)} 份: {missing_sl[:3]}{'...' if len(missing_sl) > 3 else ''}")
    print(f"\n明细已写入: {MATRIX_CSV}")


if __name__ == "__main__":
    cmds = {"build": cmd_build, "llm": cmd_llm, "collect": cmd_collect}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        print("用法: python pilot.py build|llm|collect")
        sys.exit(1)
    cmds[sys.argv[1]]()
