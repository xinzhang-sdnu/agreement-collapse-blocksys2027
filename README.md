# Agreement Collapse on Real Contracts — Replication Package

**Paper:** *Agreement Collapse on Real Contracts: A Cost-Aware Evaluation of Six Chinese-Hosted LLMs and Slither for Smart Contract Vulnerability Detection*  

This replication package contains the prompts, per-call API records, ground-truth and annotation records, analysis scripts, and figure sources for the study.

## Archiving and citation

Archived versions of this package are available on Zenodo:

- Concept DOI (all versions): [10.5281/zenodo.25752834](https://doi.org/10.5281/zenodo.25752834)
- v1.0.0: [10.5281/zenodo.25752835](https://doi.org/10.5281/zenodo.25752835)

Cite the concept DOI to refer to the package in general, or the version DOI to refer to exactly the v1.0.0 release.

## Directory layout

- `paper/` — the six figure PDFs as they appear in the paper (`fig1_instrument`, `fig2_rq1_ceiling`, `fig3_agreement_collapse`, `fig4_truth_frontier`, `fig5_cost_f1`, `fig6_thinking_tax`) and `figures/icons/` (brand icons used as markers). `paper/figure_sources/` holds the plotting code: one script per figure plus the shared `figlib.py`, which recompute every number live from `results_main/` and `data/` (see `paper/figure_sources/README.md`; `FIGURE_OUT=/tmp/fig1.png python fig1_instrument.py`). The manuscript source is not part of this package.
- `prompts/p1-zh-json.txt` — the verbatim prompt used for every LLM call.
- `results_main/` — per-call JSON records (`state`, `verdict`, `usage`, `latency_s`, and `cost_cny` where the vendor price was configured; Doubao baseline records omit `cost_cny` and can be repriced from `usage` and `config/models.yaml`) for all benchmarks, the wild set, repeatability runs, the thinking ablation, and the comment-injection probe; plus summary JSON/CSV files and `mythril/` per-contract issue summaries.
- `data/` — wild contract sources (`wild_raw/`), injected variants (`wild_inject/`), the 73-contract truth set (`wild_truth_merged.json`), review/adjudication records, the SmartBugs-curated inputs and the curated clean set (`main/clean`), and Slither outputs (`wild_slither/`). The 350 SolidiFI contracts are not redistributed; they are taken verbatim from the public SolidiFI-benchmark repository. All file paths recorded in manifests, per-call JSON, and Slither outputs are relative to the package root.
- `scripts/` — evaluation client and analysis scripts.
- `notes/` — annotation records (`wild-answers*.txt`), the 31-label AI review sheet, and experiment notes (protocol ablation, repeatability, truth audit, injection).
- `config/models.yaml` — model IDs, endpoint metadata, and vendor tier prices used for cost accounting.

## Cost ledger

The paper's cost ledger comprises **4,684 unique metered calls costing $24.9** (vendor prices are CNY-denominated and converted at ¥7.1/USD; per-call records store `cost_cny`). Per-vendor spend: Doubao $0.97, Qwen $1.93, GLM $2.88, DeepSeek $5.06, Kimi $5.72, ERNIE $8.35. Slither is free. Per-call records allow exact re-computation; DeepSeek calls made during weekday peak windows are charged at 2× the base tier price.

## Reproducing the main analyses

Use Python 3 with `openai`, `pyyaml`, `python-dotenv` (see project `.venv`). Create a `.env` with the vendor API keys named in `models.yaml` (`DEEPSEEK_API_KEY`, `DASHSCOPE_API_KEY`, `MOONSHOT_API_KEY`, `QIANFAN_API_KEY`, `ARK_API_KEY`, etc.).

```bash
# Re-run one model on a directory of contracts
python scripts/eval_client.py run deepseek/deepseek-flash data/wild_raw --out results_main/deepseek-flash/wild

# Statistical uncertainty (bootstrap 95% CIs + exact McNemar)
python scripts/stats_significance.py

# Protocol ablations (compile gate, majority vote, criteria B1/B2)
python scripts/protocol_ablation.py

# Repeatability over three runs
python scripts/repeatability.py

# Truth-quality audit (kappa, B-zone-only, review sheet)
python scripts/truth_audit.py

# Slither severity sensitivity
python scripts/slither_severity.py

# Mythril secondary static baseline (requires Mythril 0.24.8)
python scripts/mythril_baseline.py

# Comment-injection experiment: generate variants and analyse
python scripts/make_injections.py
python scripts/inject_analysis.py
```

The analysis scripts read the per-call JSON files and write the JSON summaries under `results_main/`; no API keys are stored in any record or script.

## Ground truth

The 73-contract truth set (32 vulnerable, 41 clean) is defined in `data/wild_truth_merged.json`, with provenance recorded per contract. Dual annotation records are `notes/wild-answers.txt` (author) and `notes/wild-answers-ai.txt` (Gemini); the 31 AI-adopted labels were re-audited by the author (`notes/W9-ai-label-review.md`). Criterion A counts only externally triggerable loss; owner-gated, locked-fund, griefing, and pattern-only defects are excluded, and the B1/B2 sensitivity results are in `results_main/protocol_ablation.json`.

## License

- Code (`scripts/`, `paper/figure_sources/`): MIT, see `LICENSE`.
- Data, annotation records, prompts, outputs, and documentation: CC BY 4.0, see `LICENSE-DATA`.
- Third-party material keeps its original licence and is not relicensed here: the SmartBugs-curated and SolidiFI-benchmark contracts (public repositories), on-chain Ethereum contract sources, and vendor model outputs (subject to the respective terms of service).
