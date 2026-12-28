#!/usr/bin/env python3
"""思考模式消融对比: 开思考 vs 关思考 (curated 143, 同 prompt/temp 规范)."""
import json, glob, os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def load_dir(base):
    out = {}
    for f in glob.glob(str(ROOT / base / '**' / '*.json'), recursive=True):
        d = json.load(open(f))
        if d.get('state') != 'ok':
            continue
        out[Path(d['file']).stem] = d
    return out

PAIRS = [
    ('Kimi K2.6', 'results_main/kimi-k2.6', 'results_main/kimi-k2.6-thinking-c143'),
    ('Doubao Seed 2.1 Lite', 'results_main/doubao-seed-2-1-lite', 'results_main/doubao-THINKING-c143'),
]

for name, base_dir, think_dir in PAIRS:
    b, t = load_dir(base_dir), load_dir(think_dir)
    common = sorted(set(b) & set(t))
    flip_to_v = [s for s in common if not (b[s]['verdict'] or {}).get('vulnerable') and (t[s]['verdict'] or {}).get('vulnerable')]
    flip_to_c = [s for s in common if (b[s]['verdict'] or {}).get('vulnerable') and not (t[s]['verdict'] or {}).get('vulnerable')]
    bl = sum(b[s].get('latency_s') or 0 for s in common) / len(common)
    tl = sum(t[s].get('latency_s') or 0 for s in common) / len(common)
    bi = sum((b[s].get('usage') or {}).get('in', 0) for s in common)
    bo = sum((b[s].get('usage') or {}).get('out', 0) for s in common)
    ti = sum((t[s].get('usage') or {}).get('in', 0) for s in common)
    to = sum((t[s].get('usage') or {}).get('out', 0) for s in common)
    print(f"\n══ {name}  (共同 {len(common)} 份)")
    print(f"  净→漏洞翻转 {len(flip_to_v)}: {[s[:28] for s in flip_to_v[:8]]}")
    print(f"  漏洞→净翻转 {len(flip_to_c)}: {[s[:28] for s in flip_to_c[:8]]}")
    print(f"  延迟均值: 关思考 {bl:.1f}s → 开思考 {tl:.1f}s ({tl/bl:.1f}x)")
    print(f"  输出均值: 关思考 {bo/len(common):.0f} → 开思考 {to/len(common):.0f} tokens ({to/max(bo,1):.1f}x)")
    print(f"  成本: 关思考≈¥{bi*0+0:.2f}  开思考输出tokens {to:,} vs {bo:,} (计费按各家单价另算)")
