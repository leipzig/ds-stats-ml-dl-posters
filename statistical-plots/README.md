# A field guide to statistical plots

A poster by Jeremy Leipzig, PhD: 38 evaluation and diagnostic plots, from ROC and precision–recall curves to volcano, Manhattan and Bland–Altman plots. Each card says when to use the plot and gives the ggplot2 code that draws it. 24×36 in, portrait.

![Poster preview](dist/preview.png)

**Full size:** [PNG](dist/statistical-plots-24x36.png) · [PDF](dist/statistical-plots-24x36.pdf) · [HTML](dist/statistical-plots-24x36.html)

## What's on it

| Family | Plots |
|---|---|
| Classifier performance | ROC, precision–recall, precision–recall–gain, DET, threshold plot, confusion matrix, calibration, KS, cumulative gains, lift, cost curve |
| Diagnostic & clinical utility | PPV / NPV vs prevalence, decision curve |
| Model development & interpretation | Learning curve, validation curve, SHAP summary, partial dependence / ICE |
| Omics & hypothesis testing | Volcano, MA, p-value histogram, QQ plot of p-values, Manhattan, clustered heatmap, PCA scores, scree, UMAP / t-SNE, GSEA enrichment, enrichment dot plot |
| Regression & method comparison | Residuals vs fitted, normal Q-Q, scale-location, residuals vs leverage, Bland–Altman |
| Survival, meta-analysis & clustering | Kaplan–Meier, forest, funnel, elbow, silhouette |

Every thumbnail is the output of the code printed on its card, run on simulated data. The code uses ggplot2 plus broom, survival and cluster for a few data-prep steps; no ggplot2 extensions.

## Files

| Path | What it is |
|---|---|
| `dist/statistical-plots-24x36.pdf` | Print-ready PDF: one page, 24×36 in, vector text, fonts embedded. Print at 100%, not "fit to page" |
| `dist/statistical-plots-24x36.html` | Standalone page with local fonts (`dist/fonts/`) and the thumbnails embedded |
| `dist/statistical-plots-24x36.png` | Raster of the poster at 150 dpi |
| `dist/preview.png` | 2000 px wide preview for the READMEs |
| `src/plots.R` | Simulates the data, runs each card's code, writes `build/cards.json` and `build/thumbs/` |
| `src/build.py` | Writes the standalone HTML from `build/` |
| `src/render.mjs` | Renders the HTML to PDF and PNG with Playwright |
| `src/Main.dc.html`, `src/canvas.json` | The original Claude Design canvas files. Its images point at the canvas's own uploads, so it renders only inside that canvas |

## Building

Needs R (ggplot2, survival, broom, cluster, dplyr, jsonlite, ragg), Python 3 and Node.

```
npm install
make            # or: npm run build
```

To change a card's text or code, edit its entry in `src/plots.R`: the code string there is both what is printed and what is run. Set `CHROME_PATH` to use an installed Chrome instead of Playwright's Chromium.

## Licence

[CC BY 4.0](LICENSE).

Fonts: Inter, Space Grotesk, JetBrains Mono (SIL Open Font License), bundled via Fontsource.
