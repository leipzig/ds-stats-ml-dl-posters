"""Builds dist/statistical-plots-24x36.html from build/cards.json and build/thumbs/.

Run from the statistical-plots/ directory after `Rscript src/plots.R`:
    python3 src/build.py
The page uses the fonts in dist/fonts/ and embeds the thumbnails, so it is one
file plus the fonts folder.
"""
import base64, html, json, os, re, shutil

W, H = 2304, 3456  # 24 x 36 in at 96 px/in
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
cards = json.load(open(os.path.join(ROOT, 'build/cards.json')))

GROUPS = {
    'Classifier performance': ('Classifier performance', '#1f5f99'),
    'Diagnostic & clinical': ('Diagnostic & clinical utility', '#127a73'),
    'Model development': ('Model development & interpretation', '#6b4597'),
    'Model interpretation': ('Model development & interpretation', '#6b4597'),
    'Differential expression': ('Omics & hypothesis testing', '#b3541e'),
    'Hypothesis testing': ('Omics & hypothesis testing', '#b3541e'),
    'GWAS': ('Omics & hypothesis testing', '#b3541e'),
    'Omics': ('Omics & hypothesis testing', '#b3541e'),
    'Dimensionality reduction': ('Omics & hypothesis testing', '#b3541e'),
    'Pathway analysis': ('Omics & hypothesis testing', '#b3541e'),
    'Regression diagnostics': ('Regression & method comparison', '#2f7a3c'),
    'Method comparison': ('Regression & method comparison', '#2f7a3c'),
    'Survival': ('Survival, meta-analysis & clustering', '#a3324f'),
    'Meta-analysis': ('Survival, meta-analysis & clustering', '#a3324f'),
    'Clustering': ('Survival, meta-analysis & clustering', '#a3324f'),
}
e = lambda s: html.escape(s, quote=True)


def img_uri(name):
    with open(os.path.join(ROOT, 'build/thumbs', name), 'rb') as f:
        return 'data:image/png;base64,' + base64.b64encode(f.read()).decode()


def card_html(c):
    _, col = GROUPS[c['family']]
    return f'''<article style="background: #ffffff; border: 1px solid #dcdad2; border-top: 5px solid {col}; border-radius: 10px; padding: 12px 14px 12px 12px; display: flex; flex-direction: column; gap: 10px; min-width: 0; box-sizing: border-box">
<div style="display: flex; gap: 14px; align-items: flex-start">
<img src="{img_uri(c['img'])}" alt="{e(c['title'])} example" style="width: 187px; height: 140px; flex: none; object-fit: contain">
<div style="display: flex; flex-direction: column; gap: 5px; min-width: 0">
<div style="font-family: 'Space Grotesk', sans-serif; font-size: 21px; font-weight: 700; line-height: 1.1; color: #17171a">{e(c['title'])}</div>
<div style="font-size: 11px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: {col}">{e(c['family'])}</div>
<div style="font-size: 15px; line-height: 1.32; color: #2a2a2e">{e(c['when'])}</div>
</div>
</div>
<div style="display: flex; flex-direction: column; gap: 4px">
<div style="font-family: 'JetBrains Mono', monospace; font-size: 12px; line-height: 1.3; color: #5d5d63">{e(c['data'])}</div>
<pre style="margin: 0; background: #f3f2ec; border-radius: 6px; padding: 8px 10px; font-family: 'JetBrains Mono', monospace; font-size: 13px; line-height: 1.36; color: #1c1c20; white-space: pre; overflow: hidden">{e(c['code'])}</pre>
</div>
</article>'''


legend, seen = [], []
for g, col in GROUPS.values():
    if g in seen:
        continue
    seen.append(g)
    legend.append(f'<div style="display: flex; align-items: center; gap: 10px"><span style="width: 18px; height: 18px; border-radius: 4px; background: {col}; flex: none"></span><span style="font-size: 17px; color: #2a2a2e">{e(g)}</span></div>')

notes = '''<article style="grid-column: span 2; background: #17171a; color: #f3f2ec; border-radius: 10px; padding: 22px 26px; display: flex; flex-direction: column; gap: 12px; box-sizing: border-box">
<div style="font-family: 'Space Grotesk', sans-serif; font-size: 26px; font-weight: 700">Reading the cards</div>
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px 28px; font-size: 15px; line-height: 1.4">
<div><b>Grey line:</b> the data frame each snippet expects. Column names are the ones the code uses, so rename yours or edit the <code style="font-family: 'JetBrains Mono', monospace">aes()</code>.</div>
<div><b>Packages:</b> ggplot2 throughout, plus broom (model and survival tidying), survival and cluster where named. No ggplot extensions needed.</div>
<div><b>Imbalanced classes:</b> lead with precision–recall and report prevalence; ROC alone looks optimistic when negatives dominate.</div>
<div><b>Purpose-built options:</b> pROC, EnhancedVolcano, qqman, ComplexHeatmap, survminer, enrichplot and dcurves add labels and tables on top of these basics.</div>
</div>
</article>'''

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>A field guide to statistical plots</title>
<link rel="stylesheet" href="fonts/fonts.css">
<style>
@page {{ size: {W}px {H}px; margin: 0; }}
html, body {{ margin: 0; background: #f7f6f1; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
[style*="JetBrains Mono"] {{ font-variant-ligatures: none; font-feature-settings: "liga" 0, "calt" 0; }}
</style>
</head>
<body>
<div style="width: {W}px; height: {H}px; box-sizing: border-box; padding: 56px 60px 48px; background: #f7f6f1; font-family: Inter, sans-serif; color: #17171a; display: flex; flex-direction: column; gap: 26px; overflow: hidden">
<header style="display: flex; flex-direction: column; gap: 14px; padding-bottom: 20px; border-bottom: 3px solid #17171a">
<h1 style="margin: 0; font-family: 'Space Grotesk', sans-serif; font-size: 100px; line-height: 1; font-weight: 700; letter-spacing: -0.02em; white-space: nowrap">A field guide to statistical plots</h1>
<div style="display: flex; justify-content: space-between; align-items: center; gap: 40px">
<div style="font-size: 30px; line-height: 1.3; color: #3a3a40">38 evaluation and diagnostic plots: when to use each, and how to draw it in ggplot2</div>
<div style="display: grid; grid-template-columns: repeat(3, auto); gap: 8px 28px; flex: none">
{''.join(legend)}
</div>
</div>
</header>
<main style="flex: 1; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px 26px; min-height: 0">
{chr(10).join(card_html(c) for c in cards)}
{notes}
</main>
<footer style="display: flex; justify-content: space-between; gap: 32px; font-size: 16px; color: #4a4a50">
<div>Every thumbnail was drawn by running the code on its card against simulated data (R 4.3, ggplot2 3.4.4, theme_minimal, legends hidden).</div>
<div style="font-weight: 600; color: #17171a; flex: none">Jeremy Leipzig, PhD</div>
</footer>
</div>
</body>
</html>
'''

dist = os.path.join(ROOT, 'dist')
os.makedirs(dist, exist_ok=True)
open(os.path.join(dist, 'statistical-plots-24x36.html'), 'w').write(page)

# Fonts: copy the Fontsource faces the page uses into dist/fonts/
fonts = {'inter': [400, 600, 700], 'space-grotesk': [500, 700], 'jetbrains-mono': [400, 500]}
fdir = os.path.join(dist, 'fonts')
shutil.rmtree(fdir, ignore_errors=True)
os.makedirs(os.path.join(fdir, 'files'))
css = []
for fam, weights in fonts.items():
    src = os.path.join(ROOT, 'node_modules/@fontsource', fam)
    for w in weights:
        block = open(os.path.join(src, f'{w}.css')).read()
        block = re.sub(r",\s*url\(\./files/[^)]+\.woff\) format\('woff'\)", '', block)
        for name in re.findall(r'url\(\./files/([^)]+\.woff2)\)', block):
            shutil.copy(os.path.join(src, 'files', name), os.path.join(fdir, 'files', name))
        css.append(block.replace('url(./files/', 'url(files/'))
open(os.path.join(fdir, 'fonts.css'), 'w').write('\n'.join(css))
json.dump({'width': W, 'height': H}, open(os.path.join(ROOT, 'build/size.json'), 'w'))
print(f'wrote dist/statistical-plots-24x36.html with {len(cards)} cards')
