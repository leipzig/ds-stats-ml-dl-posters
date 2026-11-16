#!/usr/bin/env python3
"""Build the poster from data/poster.yaml.

Outputs (in dist/):
  nn-architectures.html      standalone page (open in any browser; print or host on GitHub Pages)
  nn-architectures.dc.html   the same poster as a Claude Design canvas artboard
Then `node src/render.mjs` turns nn-architectures.html into PNG and PDF.

Card heights are measured in a headless browser (`node src/measure.mjs`) so the
packing is tight; pass --no-measure to fall back to text-length estimates.
"""
import argparse, html, json, math, os, re, subprocess, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from glyphs import glyph          # noqa: E402
import explainer                  # noqa: E402

INK, MUTED, PAPER, RULE = "#16181D", "#4B5160", "#F6F5F1", "#D9D6CE"
TECH_C, MARK_C = "#0369A1", "#6B6F7A"
CW, TW, MW = 284, 236, 150            # card widths: architecture, idea, model chip
GAP = 12                              # minimum gap between cards
HEAD, AXH = 230, 150
FTOP = HEAD + AXH + 24
MONS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def esc(s):
    return html.escape(str(s), quote=False)


def to_year(d):
    """'2017-06' -> 2017.458 (middle of June); numbers pass through."""
    if isinstance(d, (int, float)):
        return float(d)
    y, m = str(d).split("-")
    return int(y) + (int(m) - 0.5) / 12


def month_label(d):
    y, m = str(d).split("-")
    return f"{MONS[int(m) - 1]} {y}"


def load_logo(path):
    """Read a 24x24 single-colour SVG and return (path d, fill-rule)."""
    s = open(os.path.join(ROOT, path)).read()
    d = re.search(r'\sd="([^"]+)"', s).group(1)
    fr = re.search(r'fill-rule="([^"]+)"', s)
    return d, (fr.group(1) if fr else "nonzero")


def build(data, heights, measure_mode=False, width=5600, t0=2030.0, alpha=0.15):
    W = width
    LX, RX = 64, W - 64 - MW
    Y0, Y1 = 1956.0, 2026.95
    src = data["sources"]

    def mark(key):
        if not key:
            return ""
        return (f'<span style="color: {MARK_C}; font-size: 0.8em; line-height: 0; position: relative; '
                f'top: -0.35em">{src[key]["mark"]}</span>')

    fams = {f["name"]: f for f in data["families"]}
    labs = {l["name"]: l for l in data["labs"]}
    archs, ideas, models = data["architectures"], data["ideas"], data["models"]

    # ---------- time axis: log-time blended with event density ----------
    def lg(y):
        return (math.log(t0 - Y0) - math.log(t0 - y)) / (math.log(t0 - Y0) - math.log(t0 - Y1))

    ev = sorted([(to_year(a["date"]), CW * 340) for a in archs] + [(to_year(i["date"]), TW * 138) for i in ideas]
                + [(to_year(m["date"]), MW * 80) for m in models])
    tot = sum(a for _, a in ev)

    def dens(y):
        acc, v = 0.0, lg(y)
        for t, a in ev:
            lo, hi = lg(max(Y0, t - 0.6)), lg(min(Y1, t + 0.6))
            if v >= hi:
                acc += a
            elif v > lo:
                acc += a * (v - lo) / (hi - lo)
        return acc / tot

    def X(y):
        return LX + (RX - LX) * (alpha * lg(y) + (1 - alpha) * dens(y))

    # ---------- packing: each card's left edge at its date, dropped to the first free slot ----------
    placed, nodes, els = [], {}, []

    def fits(x, y, w, h):
        return all(not (px < x + w + GAP and x < px + pw + GAP and py < y + h + GAP and y < py + ph + GAP)
                   for px, py, pw, ph in placed)

    def drop(x, w, h):
        cands = sorted({FTOP} | {py + ph + GAP for px, py, pw, ph in placed if px < x + w + GAP and x < px + pw + GAP})
        y = next(c for c in cands if fits(x, c, w, h))
        placed.append((x, y, w, h))
        return y

    def hstyle(h):
        return "height: auto" if measure_mode else f"height: {h}px"

    def est(text, ppc, width):
        words, lines, cur = re.sub(r"<[^>]+>", "", text).split(), 1, 0
        for w in words:
            wl = len(w) * ppc
            if cur and cur + ppc * 0.55 + wl > width:
                lines, cur = lines + 1, wl
            else:
                cur = wl if not cur else cur + ppc * 0.55 + wl
        return lines

    # architecture cards
    TR = None
    for a in archs:
        fam = fams[a["family"]]
        col = fam["color"]
        nm = a["name"]
        h = heights.get(nm) or (110 + est(nm, 11.6, 162) * 23 + est(a["authors"], 7, 252) * 17
                                + est(a["does"], 7.9, 252) * 20 + est("Used for " + a["used_for"], 7.6, 252) * 19)
        x = round(X(to_year(a["date"])))
        y = drop(x, CW, h)
        nodes[nm] = (x, y, CW, h, col)
        if nm == "Transformer":
            TR = (x, y, CW, h)
        els.append((nm, f'''<article style="position: absolute; left: {x}px; top: {y}px; width: {CW}px; {hstyle(h)}; box-sizing: border-box; background: #FFFFFF; border: 1px solid {RULE}; border-top: 6px solid {col}; border-radius: 12px; padding: 12px 16px 14px; display: flex; flex-direction: column; gap: 7px">
<div style="font-family: 'IBM Plex Mono', monospace; font-size: 11px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: {col}">{esc(fam["name"])}</div>
<div style="display: flex; justify-content: space-between; align-items: baseline; gap: 8px; margin-top: -2px">
<h3 style="margin: 0; font-family: 'Space Grotesk', sans-serif; font-size: 20px; line-height: 1.12; font-weight: 700; color: {INK}">{esc(nm)}</h3>
<span style="font-family: 'IBM Plex Mono', monospace; font-size: 14px; font-weight: 600; color: {col}; white-space: nowrap">{esc(a["year_label"])}</span>
</div>
<div style="font-size: 12.5px; line-height: 1.3; color: {MUTED}; margin-top: -3px">{esc(a["authors"])}</div>
<div style="color: {col}; padding: 1px 0">{glyph(a["glyph"])}</div>
<p style="margin: 0; font-size: 14px; line-height: 1.4; color: {INK}">{esc(a["does"])}{mark(a.get("source"))}</p>
<p style="margin: 0; font-size: 13.5px; line-height: 1.38; color: {MUTED}"><span style="font-family: 'IBM Plex Mono', monospace; font-size: 11px; font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase; color: {col}">Used for </span>{esc(a["used_for"])}</p>
</article>'''))

    # encoder/decoder inset, placed as close as possible to the Transformer card
    S, EW, EH = 0.62, 1640, 860
    EWs, EHs = round(EW * S), round(EH * S)
    tx, ty, tw, th = TR
    best = None
    ys = sorted({FTOP, ty} | {py + ph + GAP for px, py, pw, ph in placed})
    for ex0 in range(max(LX, tx - EWs - 300), min(W - 64 - EWs, tx + tw + 300), 10):
        for y in ys:
            if fits(ex0, y, EWs, EHs):
                d = math.hypot(ex0 + EWs / 2 - tx - tw / 2, y + EHs / 2 - ty - th / 2)
                if best is None or d < best[2]:
                    best = (ex0, y, d)
                break
    ex0, ey, _ = best
    placed.append((ex0, ey, EWs, EHs))
    inset = (f'<div style="position: absolute; left: {ex0}px; top: {ey}px; width: {EW}px; height: {EH}px; transform: scale({S}); transform-origin: 0 0">'
             f'<div style="position: absolute; left: 0; top: 0; width: {EW}px; height: {EH}px; box-sizing: border-box; background: #FFFFFF; border: 1.5px solid #6D28D9; border-radius: 16px"></div>'
             + explainer.render(24, 54, INK, MUTED, RULE) + '</div>')

    # LLM idea cards
    for i in ideas:
        nm = i["name"]
        h = heights.get(nm) or (51 + est(nm, 9.9, 208) * 20 + est(i["text"], 7.3, 208) * 18)
        x = round(X(to_year(i["date"])))
        y = drop(x, TW, h)
        nodes[nm] = (x, y, TW, h, TECH_C)
        label = i.get("date_label") or (month_label(i["date"]) if isinstance(i["date"], str) else str(int(i["date"])))
        els.append((nm, f'''<article style="position: absolute; left: {x}px; top: {y}px; width: {TW}px; {hstyle(h)}; box-sizing: border-box; background: #F0F7FC; border: 1px solid #B9D7EA; border-radius: 10px; padding: 11px 14px; display: flex; flex-direction: column; gap: 4px">
<div style="display: flex; justify-content: space-between; gap: 6px"><span style="font-family: 'IBM Plex Mono', monospace; font-size: 11px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: {TECH_C}">LLM idea</span><span style="font-family: 'IBM Plex Mono', monospace; font-size: 12px; font-weight: 600; color: {TECH_C}">{esc(label)}</span></div>
<h3 style="margin: 0; font-family: 'Space Grotesk', sans-serif; font-size: 17px; line-height: 1.15; font-weight: 700; color: {INK}">{esc(nm)}</h3>
<p style="margin: 0; font-size: 13px; line-height: 1.38; color: {MUTED}">{esc(i["text"])}{mark(i.get("source"))}</p>
</article>'''))

    # model chips
    def badge(lab, size=24):
        L = labs[lab]
        c = L["color"]
        if "logo" in L:
            d, fr = load_logo(L["logo"])
            inner = (f'<svg viewBox="0 0 24 24" width="{round(size * 0.6)}" height="{round(size * 0.6)}" fill="currentColor" '
                     f'aria-hidden="true"><path fill-rule="{fr}" d="{d}"></path></svg>')
        else:
            inner = esc(L.get("monogram", lab[:2]))
        return (f'<span role="img" aria-label="{esc(lab)}" style="flex: 0 0 {size}px; width: {size}px; height: {size}px; '
                f'border-radius: {size // 2}px; background: {c}; color: #FFFFFF; display: inline-flex; align-items: center; '
                f"justify-content: center; font-family: 'Space Grotesk', sans-serif; font-size: 11.5px; font-weight: 700; "
                f'letter-spacing: -0.02em">{inner}</span>')

    for m in sorted(models, key=lambda m: to_year(m["date"])):
        nm, lab = m["name"], m["lab"]
        col = labs[lab]["color"]
        note = m.get("note", "")
        h = heights.get(nm) or (46 + est(nm, 9.0, 128) * 20 + (2 + est(note, 6.9, 128) * 15 if note else 0))
        x = round(X(to_year(m["date"])))
        y = drop(x, MW, h)
        nodes[nm] = (x, y, MW, h, col)
        label = m.get("date_label") or month_label(m["date"])
        note_html = f'<span style="font-size: 12px; line-height: 15px; color: {MUTED}">{esc(note)}{mark(m.get("source"))}</span>' if note or m.get("source") else ""
        els.append((nm, f'''<div style="position: absolute; left: {x}px; top: {y}px; width: {MW}px; {hstyle(h)}; box-sizing: border-box; background: #FFFFFF; border: 2px solid {col}; border-radius: 8px; padding: 7px 9px; display: flex; flex-direction: column; gap: 2px">
<div style="display: flex; align-items: center; gap: 7px">{badge(lab)}<span style="font-family: 'IBM Plex Mono', monospace; font-size: 11px; font-weight: 600; color: #9A3412; white-space: nowrap">{esc(label)}</span></div>
<span style="font-family: 'Space Grotesk', sans-serif; font-size: 15px; line-height: 20px; font-weight: 700; color: {INK}">{esc(nm)}</span>
{note_html}
</div>'''))

    if measure_mode:
        return els, None, None

    H = max(py + ph for px, py, pw, ph in placed) + 120

    # ---------- builds-on arrows ----------
    markers, paths = {}, []
    for e in data["edges"]:
        a, b = e["from"], e["to"]
        if a not in nodes or b not in nodes:
            print(f"warning: edge {a!r} -> {b!r} names a card that does not exist", file=sys.stderr)
            continue
        ax_, ay_, aw, ah, ac = nodes[a]
        bx, by, bw, bh, _ = nodes[b]
        if bx >= ax_ + aw + 24:
            x1, y1, x2, y2 = ax_ + aw, ay_ + min(40, ah / 2), bx - 2, by + min(40, bh / 2)
            dx = max(50, (x2 - x1) * 0.5)
            d = f"M{x1:.0f} {y1:.0f} C{x1 + dx:.0f} {y1:.0f} {x2 - dx:.0f} {y2:.0f} {x2:.0f} {y2:.0f}"
        else:
            if by > ay_ + ah:
                x1, y1, x2, y2 = ax_ + aw * 0.5, ay_ + ah, bx + min(bw * 0.3, 60), by - 2
            else:
                x1, y1, x2, y2 = ax_ + aw * 0.5, ay_, bx + min(bw * 0.3, 60), by + bh + 2
            dy = max(40, abs(y2 - y1) * 0.5) * (1 if y2 > y1 else -1)
            d = f"M{x1:.0f} {y1:.0f} C{x1:.0f} {y1 + dy:.0f} {x2:.0f} {y2 - dy:.0f} {x2:.0f} {y2:.0f}"
        mid = markers.setdefault(ac, f"ah{len(markers)}")
        paths.append(f'<path d="{d}" stroke="{ac}" stroke-width="3" fill="none" stroke-opacity="0.7" stroke-linecap="round" marker-end="url(#{mid})"></path>')
    defs = "".join(f'<marker id="{i}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" fill="{c}"></path></marker>' for c, i in markers.items())
    edges_svg = (f'<svg aria-hidden="true" width="{W}" height="{H}" viewBox="0 0 {W} {H}" style="position: absolute; left: 0; top: 0; '
                 f'width: {W}px; height: {H}px; overflow: visible; pointer-events: none"><defs>{defs}</defs>{"".join(paths)}</svg>')

    # ---------- axis, grid ----------
    ticks, last = [], -1e9
    for t in [1958, 1960, 1970, 1980, 1986, 1990, 1997, 2000, 2005, 2010, 2012, 2013, 2014, 2015, 2016] + list(range(2017, 2027)):
        if X(t) - last >= (130 if t >= 2017 else 92):
            ticks.append(t)
            last = X(t)
    grid = "".join(f'<div style="position: absolute; left: {X(t):.0f}px; top: {HEAD + 60}px; width: 1px; height: {H - HEAD - 140}px; background: #E2DFD6"></div>' for t in ticks)
    ax = ""
    for era in data["eras"]:
        a, b = max(Y0, float(era["from"])), min(Y1, float(era["to"]))
        ax += (f'<div style="position: absolute; left: {X(a):.0f}px; top: {HEAD}px; width: {X(b) - X(a):.0f}px; height: 36px; background: {era["color"]}; '
               f"display: flex; align-items: center; padding-left: 14px; box-sizing: border-box; font-family: 'IBM Plex Mono', monospace; font-size: 14px; "
               f'font-weight: 600; letter-spacing: 0.1em; text-transform: uppercase; color: {INK}; overflow: hidden; white-space: nowrap">{esc(era["label"])}</div>')
    ax += f'<div style="position: absolute; left: {X(Y0):.0f}px; top: {HEAD + 48}px; width: {X(Y1) - X(Y0):.0f}px; height: 2px; background: {INK}"></div>'
    for t in ticks:
        ax += (f'<div style="position: absolute; left: {X(t):.0f}px; top: {HEAD + 48}px; width: 2px; height: 22px; background: {INK}"></div>'
               f"<div style=\"position: absolute; left: {X(t) + 7:.0f}px; top: {HEAD + 52}px; font-family: 'Space Grotesk', sans-serif; "
               f'font-size: {40 if t >= 2017 else 26}px; line-height: 1; font-weight: 700; color: {INK}">{t}</div>')
    for yy in range(1956, 2027):
        if yy not in ticks:
            ax += f'<div style="position: absolute; left: {X(yy):.0f}px; top: {HEAD + 48}px; width: 1px; height: 9px; background: #8A8678"></div>'
    for ms in data["milestones"]:
        t = to_year(ms["date"])
        ax += (f'<div style="position: absolute; left: {X(t) - 6:.0f}px; top: {HEAD + 108}px; width: 12px; height: 12px; border-radius: 6px; background: #C2410C"></div>'
               f'<div style="position: absolute; left: {X(t) + 11:.0f}px; top: {HEAD + 102}px; font-size: 17px; font-weight: 600; color: #9A3412; white-space: nowrap">{esc(ms["label"])}</div>')

    # ---------- header, legend, footer ----------
    chip = '<span style="display: inline-flex; align-items: center; gap: 8px">'
    legend = "".join(f'{chip}<span style="width: 18px; height: 18px; border-radius: 4px; background: {f["color"]}"></span>{esc(f["name"])}</span>' for f in data["families"])
    legend += (f'{chip}<svg width="34" height="14" viewBox="0 0 34 14" aria-hidden="true"><path d="M2 7 H26" stroke="{INK}" stroke-width="3" stroke-linecap="round"></path>'
               f'<path d="M24 2 L32 7 L24 12 Z" fill="{INK}"></path></svg>builds on</span>')
    legend += f'{chip}<span style="width: 18px; height: 18px; border-radius: 4px; background: #F0F7FC; border: 1px solid #B9D7EA"></span>LLM idea</span>'
    legend2 = "".join(f'<span style="display: inline-flex; align-items: center; gap: 7px">{badge(l["name"])}{esc(l.get("legend", l["name"]))}</span>' for l in data["labs"])
    header = f'''<header style="position: absolute; left: 64px; top: 43px; width: {W - 128}px; display: flex; justify-content: space-between; align-items: flex-end; gap: 48px">
<div style="display: flex; flex-direction: column; gap: 12px">
<div style="font-family: 'IBM Plex Mono', monospace; font-size: 17px; font-weight: 600; letter-spacing: 0.14em; text-transform: uppercase; color: {MUTED}">{esc(data["eyebrow"])}</div>
<div style="display: flex; align-items: baseline; gap: 32px"><h1 style="margin: 0; font-family: 'Space Grotesk', sans-serif; font-size: 104px; line-height: 0.95; font-weight: 700; letter-spacing: -0.03em; color: {INK}; white-space: nowrap">{esc(data["title"])}</h1><div style="font-size: 24px; font-weight: 600; color: #C2410C; white-space: nowrap">{esc(data["byline"])}</div></div>
</div>
<div style="display: flex; flex-direction: column; gap: 14px; align-items: flex-end; padding-bottom: 6px">
<p style="margin: 0; max-width: 760px; font-size: 18px; line-height: 1.45; color: {MUTED}; text-align: right">{esc(data["intro"])}</p>
<div style="display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 10px 22px; font-size: 16px; font-weight: 600; color: {INK}">{legend}</div>
<div style="display: flex; flex-wrap: wrap; justify-content: flex-end; align-items: center; gap: 10px 18px; font-size: 16px; font-weight: 600; color: {INK}"><span style="font-family: 'IBM Plex Mono', monospace; font-size: 13px; letter-spacing: 0.08em; text-transform: uppercase; color: {MUTED}">LLM models by lab</span>{legend2}</div>
</div>
</header>'''
    credits = " ".join(f'{s["mark"]} {esc(s["credit"])}' for s in src.values())
    footer = (f'<footer style="position: absolute; left: 64px; top: {H - 70}px; width: {W - 128}px; display: flex; justify-content: space-between; gap: 40px; font-size: 15px; color: {MUTED}">'
              f'<span>{credits} Years mark first publication; where two are given, the idea came first and the version that took off came later. '
              f'Sketches are schematic. Model dates are public release months; 2025–26 dates come from public release trackers.</span>'
              f'<span style="white-space: nowrap">Axis: log-time, stretched where events cluster; read dates from the tick labels</span></footer>')

    body = (f'<div style="position: relative; width: {W}px; height: {H}px; background: {PAPER}; font-family: Inter, system-ui, sans-serif; color: {INK}; overflow: hidden">\n'
            f'<div aria-hidden="true">{grid}</div>\n{edges_svg}\n{header}\n<div aria-label="Timeline axis">{ax}</div>\n'
            + "\n".join(e for _, e in els)
            + f'\n<section aria-label="Encoder vs decoder explainer">{inset}</section>\n{footer}\n</div>')
    return body, W, H


FONTS_LINK = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
              '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&amp;family=Space+Grotesk:wght@400;500;700'
              '&amp;family=IBM+Plex+Mono:wght@400;600&amp;display=swap" rel="stylesheet">')
BASE_CSS = "body{margin:0}\nbody *{text-wrap:pretty}\nh1,h2,h3{text-wrap:balance}"


def standalone(body, title):
    return (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>{esc(title)}</title>\n{FONTS_LINK}\n'
            f'<style>\n{BASE_CSS}\n</style>\n</head>\n<body>\n{body}\n</body>\n</html>\n')


def design_canvas(body, title, W, H):
    return (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>{esc(title)}</title>\n<script src="./support.js"></script>\n'
            f'</head>\n<body>\n<x-dc>\n<helmet>\n{FONTS_LINK}\n<style>\n{BASE_CSS}\n</style>\n</helmet>\n{body}\n</x-dc>\n'
            f'<script type="text/x-dc" data-dc-script data-props=\'{{"$preview":{{"width":{W},"height":{H}}}}}\'>\n'
            'class Component extends DCLogic {\nrenderVals() {\nreturn {};\n}\n}\n</script>\n</body>\n</html>\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default=os.path.join(ROOT, "data", "poster.yaml"))
    ap.add_argument("--out", default=os.path.join(ROOT, "dist"))
    ap.add_argument("--no-measure", action="store_true", help="estimate card heights instead of measuring them")
    args = ap.parse_args()

    data = yaml.safe_load(open(args.data))
    os.makedirs(args.out, exist_ok=True)
    build_dir = os.path.join(ROOT, "build")
    os.makedirs(build_dir, exist_ok=True)

    heights = {}
    if not args.no_measure:
        els, _, _ = build(data, {}, measure_mode=True)
        page = "".join(e.replace(" style=", f' data-mid="{html.escape(n, quote=True)}" style=', 1) for n, e in els)
        open(os.path.join(build_dir, "measure.html"), "w").write(standalone(f'<div style="position: relative; font-family: Inter, system-ui, sans-serif; color: {INK}">{page}</div>', "measure"))
        try:
            subprocess.run(["node", os.path.join(HERE, "measure.mjs")], cwd=ROOT, check=True)
            heights = json.load(open(os.path.join(build_dir, "heights.json")))
        except (OSError, subprocess.CalledProcessError) as e:
            print(f"measuring failed ({e}); using estimated heights", file=sys.stderr)

    body, W, H = build(data, heights)
    title = data["title"]
    open(os.path.join(args.out, "nn-architectures.html"), "w").write(standalone(body, title))
    open(os.path.join(args.out, "nn-architectures.dc.html"), "w").write(design_canvas(body, title, W, H))
    json.dump({"width": W, "height": H}, open(os.path.join(build_dir, "size.json"), "w"))
    print(f"wrote dist/nn-architectures.html and dist/nn-architectures.dc.html ({W} x {H} px)")


if __name__ == "__main__":
    main()
