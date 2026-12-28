# Figure sources

One script per figure in the paper (Figs. 1–6). All numbers are computed
live from `results_main/`, `data/wild_truth_merged.json`, and `data/wild_slither/`
at the package root; no figure value is hard-coded. `figlib.py` holds the shared
palette, style, and data loaders (matplotlib + PyMuPDF for the brand icons in
`paper/figures/icons/`).

```bash
cd paper/figure_sources
FIGURE_OUT=/tmp/fig1_instrument.png python fig1_instrument.py   # writes PNG + PDF + SVG
```

Each script writes `<FIGURE_OUT>` (PNG) plus `.pdf` and `.svg` with the same
stem. Figures are drawn at the final print width (4.78 in) and included in
the manuscript at `width=\textwidth`.
