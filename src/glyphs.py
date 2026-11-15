"""Small schematic SVG sketches drawn on each architecture card (decorative, aria-hidden)."""
import random
random.seed(7)
def svg(body):
    return f'<svg viewBox="0 0 160 36" width="100%" height="36" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="display: block">{body}</svg>'

def perceptron():
    s=''.join(f'<circle cx="8" cy="{y}" r="3"></circle><line x1="11" y1="{y}" x2="52" y2="18"></line>' for y in (6,18,30))
    s+='<circle cx="60" cy="18" r="8"></circle><text x="60" y="21.5" font-size="10" text-anchor="middle" fill="currentColor" stroke="none" font-family="IBM Plex Mono, monospace">Σ</text><line x1="68" y1="18" x2="96" y2="18"></line><path d="M102 28 H116 V8 H132"></path><line x1="138" y1="18" x2="152" y2="18"></line><circle cx="155" cy="18" r="2.5" fill="currentColor"></circle>'
    return svg(s)
def mlp():
    cols=[(14,[6,18,30]),(60,[4,13,23,32]),(106,[4,13,23,32]),(150,[18])]
    s=''
    for (x1,ys1),(x2,ys2) in zip(cols,cols[1:]):
        for a in ys1:
            for b in ys2: s+=f'<line x1="{x1}" y1="{a}" x2="{x2}" y2="{b}" stroke-width="0.7" opacity="0.55"></line>'
    for x,ys in cols:
        for y in ys: s+=f'<circle cx="{x}" cy="{y}" r="2.8" fill="#FFFFFF"></circle>'
    return svg(s)
def cnn():
    s='<rect x="4" y="2" width="30" height="30" fill="#FFFFFF"></rect><rect x="10" y="5" width="30" height="30" fill="#FFFFFF"></rect><rect x="16" y="11" width="9" height="9" fill="currentColor" opacity="0.25"></rect><line x1="25" y1="11" x2="64" y2="12"></line><line x1="25" y1="20" x2="64" y2="20"></line>'
    for i in range(3): s+=f'<rect x="{60+i*5}" y="{9+i*2}" width="16" height="16" fill="#FFFFFF"></rect>'
    for i in range(4): s+=f'<rect x="{98+i*4}" y="{12+i*2}" width="8" height="8" fill="#FFFFFF"></rect>'
    for y in (8,15,22,29): s+=f'<circle cx="146" cy="{y}" r="2.4" fill="currentColor"></circle>'
    return svg(s)
def resnet():
    return svg('<line x1="2" y1="26" x2="30" y2="26"></line><rect x="30" y="19" width="30" height="14" rx="2" fill="#FFFFFF"></rect><line x1="60" y1="26" x2="76" y2="26"></line><rect x="76" y="19" width="30" height="14" rx="2" fill="#FFFFFF"></rect><line x1="106" y1="26" x2="120" y2="26"></line><circle cx="126" cy="26" r="6" fill="#FFFFFF"></circle><line x1="126" y1="22.5" x2="126" y2="29.5"></line><line x1="122.5" y1="26" x2="129.5" y2="26"></line><line x1="132" y1="26" x2="158" y2="26"></line><path d="M16 26 C16 2, 126 2, 126 20" stroke-dasharray="3 3"></path>')
def unet():
    s='<line x1="15" y1="7" x2="133" y2="7" stroke-dasharray="3 3" stroke-width="1"></line><line x1="35" y1="17" x2="113" y2="17" stroke-dasharray="3 3" stroke-width="1"></line>'
    for x,y,w,h in [(4,2,11,10),(24,12,11,10),(44,22,11,10),(62,26,36,8),(105,22,11,10),(113,12,11,10),(133,2,11,10)]:
        pass
    blocks=[(4,2,11,10),(24,12,11,10),(46,24,11,10),(66,28,28,6),(103,24,11,10),(124,12,11,10),(145,2,11,10)]
    for x,y,w,h in blocks: s+=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.5" fill="#FFFFFF"></rect>'
    return svg(s)
def rnn():
    s=''
    xs=[20,60,100,140]
    for i,x in enumerate(xs):
        s+=f'<line x1="{x}" y1="34" x2="{x}" y2="24"></line><rect x="{x-7}" y="11" width="14" height="13" rx="3" fill="#FFFFFF"></rect><line x1="{x}" y1="11" x2="{x}" y2="2"></line>'
        if i<3: s+=f'<line x1="{x+7}" y1="17.5" x2="{x+33}" y2="17.5"></line><path d="M{x+29} 14.5 L{x+33} 17.5 L{x+29} 20.5"></path>'
    return svg(s)
def lstm():
    return svg('<line x1="2" y1="6" x2="158" y2="6" stroke-width="2.4"></line><rect x="18" y="14" width="124" height="20" rx="4" fill="#FFFFFF"></rect>'
        + ''.join(f'<circle cx="{x}" cy="6" r="4.5" fill="#FFFFFF"></circle>' for x in (52,92))
        + '<line x1="49.5" y1="3.5" x2="54.5" y2="8.5" stroke-width="1.2"></line><line x1="54.5" y1="3.5" x2="49.5" y2="8.5" stroke-width="1.2"></line><line x1="92" y1="3.5" x2="92" y2="8.5" stroke-width="1.2"></line><line x1="89.5" y1="6" x2="94.5" y2="6" stroke-width="1.2"></line>'
        + ''.join(f'<line x1="{x}" y1="10.5" x2="{x}" y2="19"></line><circle cx="{x}" cy="24" r="4.5" fill="currentColor" opacity="0.3"></circle>' for x in (52,92))
        + '<circle cx="120" cy="24" r="4.5" fill="currentColor" opacity="0.3"></circle><line x1="120" y1="19.5" x2="120" y2="6"></line>')
def gru():
    return svg('<line x1="2" y1="6" x2="158" y2="6" stroke-width="2.4"></line><rect x="30" y="14" width="100" height="20" rx="4" fill="#FFFFFF"></rect>'
        + ''.join(f'<line x1="{x}" y1="10.5" x2="{x}" y2="19"></line><circle cx="{x}" cy="24" r="4.5" fill="currentColor" opacity="0.3"></circle><circle cx="{x}" cy="6" r="4.5" fill="#FFFFFF"></circle>' for x in (62,98)))
def attention():
    ys=[4,11,18,25,32]; w=[0.15,0.45,1,0.35,0.12]
    s='<circle cx="12" cy="18" r="5" fill="currentColor"></circle><text x="3" y="34" font-size="8" fill="currentColor" stroke="none" font-family="IBM Plex Mono, monospace">Q</text>'
    for y,a in zip(ys,w): s+=f'<line x1="17" y1="18" x2="104" y2="{y}" opacity="{max(a,0.18)}" stroke-width="{0.8+a*2.6}"></line><circle cx="108" cy="{y}" r="2.8" fill="#FFFFFF"></circle><rect x="124" y="{y-2.5}" width="{6+a*28}" height="5" rx="1" fill="currentColor" stroke="none" opacity="{max(a,0.25)}"></rect>'
    s+='<text x="104" y="35.5" font-size="0" fill="none"></text>'
    return svg(s)
def transformer():
    s=''
    for i in range(3): s+=f'<rect x="22" y="{3+i*11}" width="40" height="8" rx="2" fill="#FFFFFF"></rect>'
    for i in range(3): s+=f'<rect x="98" y="{3+i*11}" width="40" height="8" rx="2" fill="#FFFFFF"></rect>'
    s+='<path d="M62 7 C80 7, 80 18, 98 18"></path><path d="M93 15.5 L98 18 L93 20.5"></path><line x1="142" y1="7" x2="156" y2="7"></line><line x1="6" y1="29" x2="20" y2="29"></line>'
    return svg(s)
def moe():
    s='<circle cx="8" cy="18" r="3.5" fill="currentColor"></circle><line x1="12" y1="18" x2="40" y2="18"></line><path d="M48 10 L56 18 L48 26 L40 18 Z" fill="#FFFFFF"></path>'
    ys=[3,11,19,27]; on=[1,3]
    for i,y in enumerate(ys):
        a = i in on
        s+=f'<line x1="56" y1="18" x2="96" y2="{y+3}" {"" if a else "stroke-dasharray=\"2 3\" opacity=\"0.4\""}></line><rect x="96" y="{y}" width="34" height="6" rx="1.5" fill="{"currentColor" if a else "#FFFFFF"}" {"" if a else "opacity=\"0.5\""}></rect>'
        if a: s+=f'<line x1="130" y1="{y+3}" x2="150" y2="18"></line>'
    s+='<circle cx="153" cy="18" r="3" fill="#FFFFFF"></circle>'
    return svg(s)
def ae(vae=False):
    s='<path d="M10 2 L66 13 L66 23 L10 34 Z" fill="#FFFFFF"></path><path d="M150 2 L94 13 L94 23 L150 34 Z" fill="#FFFFFF"></path>'
    if vae:
        s+='<path d="M68 26 C74 26, 76 8, 80 8 C84 8, 86 26, 92 26" stroke-width="1.4"></path><line x1="68" y1="26" x2="92" y2="26" stroke-width="0.8"></line>'
    else:
        s+='<rect x="72" y="13" width="16" height="10" rx="2" fill="currentColor" opacity="0.35"></rect><line x1="66" y1="18" x2="72" y2="18"></line><line x1="88" y1="18" x2="94" y2="18"></line>'
    return svg(s)
def gan():
    s=''
    for x,y in [(4,6),(9,14),(3,22),(10,29),(6,33)]: s+=f'<circle cx="{x}" cy="{y}" r="1.2" fill="currentColor" stroke="none"></circle>'
    s+='<line x1="15" y1="18" x2="30" y2="18"></line><rect x="30" y="8" width="30" height="20" rx="3" fill="#FFFFFF"></rect><text x="45" y="21.5" font-size="10" text-anchor="middle" fill="currentColor" stroke="none" font-family="IBM Plex Mono, monospace">G</text>'
    s+='<line x1="60" y1="18" x2="90" y2="18"></line><path d="M86 15 L90 18 L86 21"></path><rect x="90" y="8" width="30" height="20" rx="3" fill="#FFFFFF"></rect><text x="105" y="21.5" font-size="10" text-anchor="middle" fill="currentColor" stroke="none" font-family="IBM Plex Mono, monospace">D</text>'
    s+='<line x1="150" y1="18" x2="120" y2="18"></line><path d="M124 15 L120 18 L124 21"></path><rect x="148" y="12" width="10" height="12" rx="1" fill="currentColor" opacity="0.3"></rect>'
    s+='<path d="M105 28 C105 36, 45 36, 45 28" stroke-dasharray="2 3"></path>'
    return svg(s)
def diffusion():
    s=''
    n=[26,16,9,4,0]
    for i,k in enumerate(n):
        x=4+i*32
        s+=f'<rect x="{x}" y="4" width="28" height="28" rx="2" fill="#FFFFFF"></rect>'
        clean=1-k/26
        if clean>0: s+=f'<circle cx="{x+14}" cy="18" r="7" fill="currentColor" opacity="{0.15+0.75*clean:.2f}" stroke="none"></circle>'
        for _ in range(k): s+=f'<circle cx="{x+2+random.random()*24:.1f}" cy="{6+random.random()*24:.1f}" r="0.9" fill="currentColor" stroke="none"></circle>'
    return svg(s)

def vit():
    s=''
    for r in range(3):
        for c in range(3): s+=f'<rect x="{4+c*10}" y="{4+r*10}" width="9" height="9" fill="#FFFFFF" stroke-width="1.2"></rect>'
    for i in range(5): s+=f'<rect x="{52+i*14}" y="14" width="10" height="8" rx="1.5" fill="currentColor" opacity="0.35" stroke="none"></rect>'
    s+='<line x1="38" y1="18" x2="48" y2="18"></line><rect x="124" y="6" width="32" height="24" rx="3" fill="#FFFFFF"></rect><line x1="120" y1="18" x2="124" y2="18"></line>'
    return svg(s)
def mamba():
    s='<line x1="2" y1="18" x2="158" y2="18" stroke-width="2.4"></line>'
    for i,x in enumerate([24,62,100,138]):
        s+=f'<line x1="{x}" y1="34" x2="{x}" y2="22"></line><circle cx="{x}" cy="18" r="5" fill="#FFFFFF"></circle><line x1="{x}" y1="13" x2="{x}" y2="3"></line>'
        s+=f'<path d="M{x+8} 30 Q{x+14} 24 {x+12} 21" stroke-width="1" opacity="0.6"></path>'
    return svg(s)
def ldm():
    s='<path d="M4 4 L34 12 L34 24 L4 32 Z" fill="#FFFFFF"></path><path d="M156 4 L126 12 L126 24 L156 32 Z" fill="#FFFFFF"></path>'
    n=[10,5,0]
    for i,k in enumerate(n):
        x=46+i*26
        s+=f'<rect x="{x}" y="8" width="20" height="20" rx="2" fill="#FFFFFF"></rect>'
        cl=1-k/10
        if cl>0: s+=f'<circle cx="{x+10}" cy="18" r="5" fill="currentColor" opacity="{0.2+0.7*cl:.2f}" stroke="none"></circle>'
        for _ in range(k): s+=f'<circle cx="{x+2+random.random()*16:.1f}" cy="{10+random.random()*16:.1f}" r="0.9" fill="currentColor" stroke="none"></circle>'
    return svg(s)



GLYPHS = {"perceptron": perceptron, "mlp": mlp, "cnn": cnn, "resnet": resnet, "unet": unet,
          "rnn": rnn, "lstm": lstm, "gru": gru, "attention": attention, "transformer": transformer,
          "moe": moe, "ae": ae, "vae": lambda: ae(True), "gan": gan, "diffusion": diffusion,
          "vit": vit, "mamba": mamba, "ldm": ldm}

def glyph(name):
    random.seed(3)
    return GLYPHS[name]()
