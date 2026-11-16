# The confusion matrix

A poster by Jeremy Leipzig, PhD: every rate, ratio and score a binary test yields, derived from four counts (TP, FN, FP, TN). Two sizes, same design: 36×24 in and 24×18 in, landscape.

![Poster preview](dist/preview.png)

**Full size:** [PNG](dist/confusion-matrix-36x24.png) · PDF [36×24](dist/confusion-matrix-36x24.pdf) / [24×18](dist/confusion-matrix-24x18.pdf) · HTML [36×24](dist/confusion-matrix-36x24.html) / [24×18](dist/confusion-matrix-24x18.html)

## Files

| Path | What it is |
|---|---|
| `dist/confusion-matrix-<size>.pdf` | Print-ready PDF: one page, exact size, vector text, fonts embedded. Print at 100%, not "fit to page" |
| `dist/confusion-matrix-<size>.html` | Standalone page with local fonts (`dist/fonts/`). Open in a browser, or print to PDF with a custom page size matching the poster |
| `dist/confusion-matrix-36x24.png` | Raster of the 36×24 poster at 72 dpi |
| `dist/preview.png` | 2000 px wide preview for the READMEs |
| `src/` | The original Claude Design canvas files: `Main.dc.html` (36×24), `Small.dc.html` (24×18), `canvas.json` (layout) |

## Editing

The files in `src/` use the Design runtime (`support.js`) and `{{accent}}` placeholders, so they render only inside a Design canvas. For anything else, edit the standalone HTML in `dist/`.

## Sources and licence

Content adapted from Wikipedia, "Positive and negative predictive values", CC BY-SA 4.0. This poster is shared under the same licence, [CC BY-SA 4.0](LICENSE).

Fonts: Source Sans 3, Source Serif 4, JetBrains Mono (SIL Open Font License), bundled via Fontsource.
