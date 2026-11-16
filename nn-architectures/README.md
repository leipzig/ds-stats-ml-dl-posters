# Neural Network Architectures & the Road to LLMs

A wide-format poster by Jeremy Leipzig, PhD: 18 neural network architectures, 18 ideas that turned Transformers into large language models, and 55 LLM releases from 9 labs, laid out on one timeline from the 1958 perceptron to 2026.

![Poster preview](dist/preview.png)

**Full size:** [PNG](dist/nn-architectures.png) · [PDF](dist/nn-architectures.pdf) · [HTML](dist/nn-architectures.html)

## What's on it

- **Architecture cards.** Each card covers what the architecture does, when it appeared and who introduced it, what it's used for, and a small schematic sketch. Cards are colored by family: feedforward, convolutional, recurrent, attention and generative.
- **LLM idea cards (blue).** Methods such as RLHF, scaling laws, LoRA, chain-of-thought, DPO and reasoning via RL.
- **Model chips.** Releases from OpenAI, Anthropic, Google, Meta, DeepSeek, Qwen, Mistral and xAI, plus one 2026 decision model. Each chip carries its lab's mark and release month.
- **Builds-on arrows.** They show where each idea comes from.
- **Encoder vs. decoder inset.** It shows how BERT, T5 and GPT each kept a different part of the original Transformer.

Each card's left edge sits at its date. The time axis is logarithmic and stretched where events cluster, so the crowded recent years get more room. Read dates from the tick labels, not from distances.

## Editing

All content lives in [`data/poster.yaml`](data/poster.yaml). To add or fix something, edit that file and rebuild. The layout, arrows and axis all adjust automatically.

```yaml
models:
- name: GPT-4o
  lab: OpenAI
  date: 2024-05          # YYYY-MM, or a decimal year like 1958.5
  note: one end-to-end “omni” network
  source: model-card     # adds the ‡ marker; see `sources:` at the top of the file

edges:
- from: Transformer      # draws a "builds on" arrow between two cards, by name
  to: Vision Transformer
```

- Architecture cards take a `glyph:` name from [`src/glyphs.py`](src/glyphs.py).
- Lab marks are single-color 24×24 SVGs in [`logos/`](logos/).

## Building

You need Python 3.9+ and Node 18+.

```sh
make setup   # pip install PyYAML, npm install (Playwright + fonts), download Chromium
make         # build dist/nn-architectures.html + nn-architectures.dc.html, then render PNG and PDF
```

The build measures every card in a headless browser so the packing is tight. `python3 src/build.py --no-measure` skips that step and estimates card heights from text length instead.

| Output | What it is |
|---|---|
| `dist/nn-architectures.html` | Standalone page; open in a browser, print, or serve with GitHub Pages |
| `dist/nn-architectures.pdf` | Vector PDF at the poster's full size |
| `dist/nn-architectures.png` | 1:1 raster |
| `dist/preview.png` | 2000 px wide preview for this README |
| `dist/nn-architectures.dc.html` | The same poster as a Claude Design canvas artboard |

## Sources

- **†** Architecture and idea definitions marked † are adapted from the [MLE-Flashcards](https://github.com/b7leung/MLE-Flashcards) deck by b7leung (GPL-3.0).
- **‡** Model notes marked ‡ come from each model's published model or system card, found through [ivylee/model-cards-and-datasheets](https://github.com/ivylee/model-cards-and-datasheets).
- Model release dates for 2025–26 come from public release trackers. The other dates are first publication dates; where two years are given, the idea came first and the version that took off came later.

## License

Content and code are released under the [GNU GPL v3](LICENSE), matching the license of the adapted flashcard text.

Company names and logos in `logos/` are trademarks of their owners. They identify each lab's models and imply no endorsement.
