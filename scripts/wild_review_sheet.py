#!/usr/bin/env python3
"""野外集人工核验清单 v2(傻瓜版): 内嵌代码片段 + 人话解释 + AI辅助意见.
输出 notes/wild-review-sheet.md
"""
import glob
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CHECK_ZH = {
    "timestamp": ("时间戳依赖", "合约的关键结果(输赢/解锁/价格)是否真的取决于区块时间? 是→真; 只是记录时间/事件排序→假"),
    "reentrancy-unlimited-gas": ("重入(无限gas)", "转账把控制权交出去后才更新账本? 对方可反复提款→真; 转的是无回调的普通转账/账本先更新→假"),
    "reentrancy-no-eth": ("重入(无ETH)", "外部调用后才改状态变量, 攻击者可借回调二次进入? 关键看是否有真金白银可套→真; 仅状态标志→假"),
    "reentrancy-eth": ("重入(ETH)", "同上, 且涉及以太坊转账"),
    "calls-loop": ("循环内转账", "循环里逐个转账, 一个失败会卡死整个循环(拒付门)? 涉及真钱→真; 只是gas浪费/可跳过→假"),
    "suicidal": ("任何人可自毁", "destruct/selfdestruct 无权限保护? 任何人都可触发→真(严重); 有 onlyOwner→假"),
    "arbitrary-send-eth": ("任意转账ETH", "普通用户能指定任意收款地址转走合约的钱? →真; 仅owner可转→假"),
    "controlled-delegatecall": ("受控委托调用", "delegatecall 的目标地址用户可控? →真(极严重); 写死在代码里→假"),
    "delegatecall": ("委托调用", "delegatecall 目标是否可被影响? 用户可控→真"),
    "unhandled-exceptions": ("未处理异常", "send/transfer/call 返回值被忽略, 失败了账本照样记账? →真; 有检查→假"),
    "unchecked-low-level": ("未检查底层调用", "call/send 返回值没接住? 失败被吞→真"),
    "locked-ether": ("锁死资金", "合约收钱但没有任何取款路径? →真"),
    "incorrect-equality": ("错误等值判断", "用 == 比较本应 >= 的余额/时间, 资金可能卡死? →真"),
    "erc20-interface": ("ERC20接口", "接口规范问题, 一般不算安全漏洞→多半假"),
    "shadowing-abstract": ("变量遮蔽", "命名遮蔽, 一般不算漏洞→多半假"),
    "shadowing-state": ("状态变量遮蔽", "继承链上同名变量, 可能真有影响→看代码"),
    "void-cst": ("构造函数拼写", "constructor 写错成普通函数, 初始化失效→真(若真被误用)"),
    "arbitrary-send-erc20": ("任意转 ERC20 代币", "普通用户能指定任意地址转走合约持有的代币? →真; 仅 owner/授权者可转→假"),
    "tautology": ("恒真条件", "类似 if(x >= x) 的永真判断, 通常是死代码或逻辑错误→多半假, 看它守护的是什么"),
    "unused-return": ("忽略返回值", "调用了函数但没接住返回值——信息级居多, 关键资金操作被忽略才算真"),
    "erc20-indexed": ("ERC20 事件", "事件参数缺 indexed, 接口兼容问题→假"),
    "costly-loop": ("昂贵循环", "循环操作过多可能 gas 耗尽, 一般不算安全漏洞→多半假"),
}

NOISE = {"naming-convention", "deprecated-standards", "solc-version", "constable-states",
         "external-function", "too-many-digits", "unindexed-event", "dead-code",
         "immutable-states", "pragma", "outdated-compiler", "assembly"}


def model_verdict(model, stem):
    for f in glob.glob(str(ROOT / f"results_main/{model}/wild/*.json")):
        d = json.load(open(f))
        if Path(d["file"]).stem == stem and d.get("state") == "ok":
            v = d.get("verdict") or {}
            return bool(v.get("vulnerable")), str(v.get("reason") or "")[:90]
    return None, "无记录"


def snippet(path, lines, radius=2):
    try:
        all_lines = path.read_text(errors="ignore").splitlines()
    except Exception:
        return "(源码缺失)"
    idx = [l for l in lines if 1 <= l <= len(all_lines)]
    if not idx:
        return "(行号越界)"
    lo, hi = max(min(idx) - radius, 1), min(max(idx) + radius, len(all_lines))
    out = []
    for i in range(lo, hi + 1):
        mark = "▶" if i in idx else " "
        out.append(f"  {mark} L{i}: {all_lines[i-1][:110]}")
    return "\n".join(out)


def main():
    entries = []
    for f in sorted(glob.glob(str(ROOT / "data/wild_slither/*.json"))):
        stem = Path(f).stem
        d = json.load(open(f))
        dets = []
        if isinstance(d, dict):
            dets = (d.get("results") or {}).get("detectors", []) or []
        hm = [x for x in dets if x.get("impact") in ("High", "Medium")]
        ds_v, ds_r = model_verdict("deepseek-flash", stem)
        ki_v, ki_r = model_verdict("kimi-k2.6", stem)
        src = ROOT / f"data/wild_raw/{stem}.sol"
        blocks = []
        for x in hm:
            check = x.get("check", "?")
            if check in NOISE:
                continue
            els = x.get("elements") or []
            lines = []
            if els and isinstance(els[0], dict):
                lines = (els[0].get("source_mapping") or {}).get("lines") or []
            zh = CHECK_ZH.get(check, (check, "Slither 判定 H/M 级告警, 请看代码自行判断"))
            blocks.append((check, zh, lines or []))
        sl_clean = len(hm) == 0
        vs = [v for v in (not sl_clean and bool(blocks), ds_v, ki_v) if v is not None]
        if all(vs):
            cls = "A-三方均判漏洞"
        elif not any(vs):
            cls = "C-三方均判净"
        else:
            cls = "B-有分歧"
        entries.append({"stem": stem, "cls": cls, "blocks": blocks, "slither_hm": len(hm),
                        "ds": (ds_v, ds_r), "ki": (ki_v, ki_r), "src": src})
    order = {"B-有分歧": 0, "A-三方均判漏洞": 1, "C-三方均判净": 2}
    entries.sort(key=lambda e: (order[e["cls"]], -e["slither_hm"]))

    out = ["# 野外集人工核验清单 v2（傻瓜版）", "",
           "**你不需要懂 Solidity。** 每条已内嵌告警处代码片段+人话解释。像看裁判回放：",
           "证据摆在你面前，你只需要回答'这个合约真的有这个问题吗？' 真/假/? 三选一。",
           "? 完全合法——不确定就标 ?，这类合约最后剔除，宁缺毋滥。", "",
           "**看不懂时的小抄**：先读'人话解释'那一行的问题，再看 ▶ 标记的代码行回答它。",
           "两家的意见仅作参考（他们都会犯错），你的判断以代码片段为准。", ""]
    for i, e in enumerate(entries, 1):
        out.append(f"## {i}. {e['stem'][:22]}…  [{e['cls']}]")
        if not e["blocks"]:
            out.append("- Slither: 无 High/Medium 告警")
        for check, (zh, guide), lines in e["blocks"]:
            out.append(f"- **{zh}**（Slither {check}）")
            out.append(f"  - 判断要点: {guide}")
            out.append("  - 代码片段:")
            out.append("```")
            out.append(snippet(e["src"], lines))
            out.append("```")
        out.append(f"- DeepSeek: {('漏洞' if e['ds'][0] else '净') if e['ds'][0] is not None else '—'} — {e['ds'][1]}")
        out.append(f"- Kimi: {('漏洞' if e['ki'][0] else '净') if e['ki'][0] is not None else '—'} — {e['ki'][1]}")
        out.append("- **你的判定: [ ] 真 / [ ] 假 / [ ] ?**")
        out.append("")
    (ROOT / "notes/wild-review-sheet.md").write_text("\n".join(out), encoding="utf-8")
    from collections import Counter
    cnt = Counter(e["cls"] for e in entries)
    print(f"v2 清单已生成: notes/wild-review-sheet.md ({len(entries)} 条)")
    print("分布:", dict(cnt))


if __name__ == "__main__":
    main()
