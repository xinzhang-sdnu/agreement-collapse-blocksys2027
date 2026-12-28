#!/usr/bin/env python3
"""合并用户/AI 双人独立标注 → 终版真值表 (W4 定稿规则)。

定稿规则 (2026-12-16 用户裁决):
  RULINGS   : 用户对冲突/悬置的最终裁决, 直接采纳
  照单采纳  : A/C 区 (编号>61) 用户未逐条标注者, 采纳 AI 暂判 (用户"其余照单"授权)
  用户权威  : 用户已标而 AI 未采样者 (63/64), 采纳用户标签 (作者=第一标注人)
  双人一致  : 双方独立判定相同, 直接采纳 (最强证据)
  剔除      : 任一方 ? / 用户判剔 / 不可编译
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REVIEW = json.load(open(ROOT / 'data/wild_review.json'))
STEMS = [r['contract'] for r in REVIEW]

# ── 用户最终裁决 (2026-12-16: "26假 57假 31真 74剔 70真 其余照单") ──
RULINGS = {26: '假', 57: '假', 31: '真', 70: '真'}
EXCLUDE = {74, 65}      # 74=无pragma死代码; 65=双人复核后用户裁决'?'(文件中'假'系复核前旧存档)
ADOPT_AI_ZONE = 65          # 编号>65 且用户未标注 → 采纳 AI 暂判 (照单)


def parse(path):
    labels = {}
    for line in open(path, encoding='utf-8'):
        s = line.strip()
        if not s or s.startswith('#'):
            continue
        m = re.match(r'^(\d+):\s*(真|假|\?)', s)
        if m:
            labels[int(m.group(1))] = m.group(2)
    return labels


def main():
    user = parse(ROOT / 'notes/wild-answers.txt')
    ai = parse(ROOT / 'notes/wild-answers-ai.txt')

    import glob as _g
    compilable = set()
    for f in _g.glob(str(ROOT / 'data/wild_slither/*.json')):
        d = json.load(open(f))
        if isinstance(d, dict) and d.get('results') is not None:
            compilable.add(Path(f).stem)

    truth, provenance, excluded = {}, {}, []
    zones = {'B': [0, 0], 'A': [0, 0]}          # B/A 分区 [一致数, 双标注重叠数]
    for n in range(1, len(STEMS) + 1):
        u, a = user.get(n), ai.get(n)
        if n in EXCLUDE:
            excluded.append((n, '用户判剔(无pragma死代码)'))
            continue
        if n in RULINGS:
            truth[n] = RULINGS[n]
            provenance[n] = '用户裁决'
            continue
        if STEMS[n-1] not in compilable:
            excluded.append((n, '不可编译剔除'))
            continue
        if u == '?' or a == '?':
            excluded.append((n, '?剔除'))
            continue
        if u is not None and a is not None:
            zone = 'B' if n <= 61 else 'A'
            zones[zone][1] += 1
            if u == a:
                truth[n] = u
                provenance[n] = '双人一致'
                zones[zone][0] += 1
            else:
                print(f"!! 未裁决冲突 #{n}: 你={u} AI={a} (按用户原判采纳)")
                truth[n] = u
                provenance[n] = '冲突-用户原判'
            continue
        if u is not None:                        # 用户已标, AI 未采样 → 用户权威
            truth[n] = u
            provenance[n] = '用户权威'
            continue
        if a is not None and n > ADOPT_AI_ZONE:  # A/C 区 AI 暂判 → 照单采纳
            truth[n] = a
            provenance[n] = '照单采纳'
            continue
        excluded.append((n, '无双标注'))          # B 区 AI 未采样且用户未标的空档(如有)

    n_true = sum(1 for v in truth.values() if v == '真')
    print(f"终版真值: {len(truth)} 份  (真 {n_true} / 假 {len(truth)-n_true})")
    from collections import Counter
    print("来源分布:", dict(Counter(provenance.values())))
    for z, (a, t) in zones.items():
        if t:
            print(f"{z} 区双人一致率: {a}/{t} = {a/t:.0%}")
    print(f"剔除: {len(excluded)} 份")

    out = {
        'truth': {STEMS[n-1]: ('true' if v == '真' else 'false') for n, v in truth.items()},
        'numbers': {str(n): v for n, v in truth.items()},
        'provenance': {str(n): p for n, p in provenance.items()},
        'excluded': {STEMS[n-1]: why for n, why in excluded},
        'agreement': {z: {'agree': a, 'overlap': t} for z, (a, t) in zones.items()},
    }
    json.dump(out, open(ROOT / 'data/wild_truth_merged.json', 'w'), ensure_ascii=False, indent=1)
    print("→ data/wild_truth_merged.json 终版已写出")


if __name__ == '__main__':
    main()
