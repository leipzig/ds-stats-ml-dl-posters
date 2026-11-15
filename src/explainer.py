"""Encoder vs. decoder inset: Transformer -> BERT / T5 / GPT, drawn as placed cards and arrows."""

def render(ox, oy, INK, MUTED, RULE):
    AR="#8a8378"; HL="#9A3412"
    _aid=[0]
    def harrow(x,y,n,label,head=True,color=AR):
        if head:
            _aid[0]+=1; i=_aid[0]
            return f'<svg role="img" aria-label="{label}" width="{n}" height="8" viewBox="0 0 {n} 8" preserveAspectRatio="none" style="position: absolute; left: {x}px; top: {y-4}px; width: {n}px; height: 8px; overflow: visible; fill: none; stroke: {color}; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round"><defs><marker id="dc-arrow-head-filled-{i}" orient="auto" markerWidth="5" markerHeight="5" refX="2" refY="2" overflow="visible"><path d="M0 0 L4 2 L0 4 Z" fill="{color}" stroke="none" style="stroke: none; fill: {color}; fill: context-stroke"/></marker></defs><path d="M 0 4 L {n-4} 4" marker-end="url(#dc-arrow-head-filled-{i})"></path></svg>'
        return f'<svg aria-hidden="true" width="{n}" height="8" viewBox="0 0 {n} 8" preserveAspectRatio="none" style="position: absolute; left: {x}px; top: {y-4}px; width: {n}px; height: 8px; overflow: visible; fill: none; stroke: {color}; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round"><path d="M 0 4 L {n} 4"></path></svg>'
    def vline(x,y,n,color=AR):
        return f'<svg aria-hidden="true" width="8" height="{n}" viewBox="0 0 8 {n}" preserveAspectRatio="none" style="position: absolute; left: {x-4}px; top: {y}px; width: 8px; height: {n}px; overflow: visible; fill: none; stroke: {color}; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round"><path d="M 4 0 L 4 {n}"></path></svg>'
    def ecard(x,y,w,h,html,border=RULE,bg="#FFFFFF",bw=1):
        return f'<div style="position: absolute; left: {x}px; top: {y}px; width: {w}px; height: {h}px; box-sizing: border-box; padding: 16px 20px; display: flex; align-items: center; background: {bg}; border: {bw}px solid {border}; border-radius: 12px; font-size: 16px; line-height: 24px; color: {INK}">{html}</div>'
    tok="font-family: 'IBM Plex Mono', monospace; font-size: 14px; background: #F1EFE9; padding: 1px 5px; border-radius: 4px"
    mask="font-family: 'IBM Plex Mono', monospace; font-size: 14px; background: #6D28D9; color: #FFFFFF; padding: 1px 5px; border-radius: 4px"
    nxt="font-family: 'IBM Plex Mono', monospace; font-size: 14px; background: #9A3412; color: #FFFFFF; padding: 1px 5px; border-radius: 4px"
    ex=''
    tops=[oy+100,oy+340,oy+580]; CHh=204; cy=[t+CHh//2 for t in tops]
    TRt=cy[1]-100
    # lines first, then cards, then labels
    ex+=harrow(ox+300,cy[1],96,"",head=False)
    ex+=vline(ox+396,cy[0],cy[2]-cy[0])
    names=["Encoder-only (BERT)","Encoder–decoder (T5)","Decoder-only (GPT)"]
    for i,c in enumerate(cy):
        ex+=harrow(ox+396,c,95,f"From Transformer to {names[i]}",color=(HL if i==2 else AR))
        ex+=harrow(ox+1052,c,95,f"From {names[i]} to its descendants",color=(HL if i==2 else AR))
    ex+=ecard(ox,TRt,300,200,'<span><b style="font-family: \'Space Grotesk\', sans-serif; font-size: 22px">Transformer</b> <span style="font-family: \'IBM Plex Mono\', monospace; font-size: 14px; color: #6D28D9">2017</span><br>Two halves: an <b>encoder</b> that reads the input, and a <b>decoder</b> that writes output one token at a time.</span>')
    ex+=ecard(ox+492,tops[0],560,CHh,f'<span><b style="font-family: \'Space Grotesk\', sans-serif; font-size: 20px">Encoder-only · BERT</b> <span style="font-family: \'IBM Plex Mono\', monospace; font-size: 14px; color: #6D28D9">Oct 2018</span><br>Non-autoregressive: sees the whole sentence at once; in effect an embedding function with linear layers added for tasks.<span style="color: #6B6F7A; font-size: 0.8em; line-height: 0; position: relative; top: -0.35em">†</span> Trained to fill in hidden words: <span style="{tok}">The</span> <span style="{mask}">[MASK]</span> <span style="{tok}">sat on the mat</span> → <b>cat</b>.</span>')
    ex+=ecard(ox+492,tops[1],560,CHh,f'<span><b style="font-family: \'Space Grotesk\', sans-serif; font-size: 20px">Encoder–decoder · T5</b> <span style="font-family: \'IBM Plex Mono\', monospace; font-size: 14px; color: #6D28D9">Oct 2019</span><br>Keeps both halves: the encoder reads the input, the decoder writes a new text from it. Natural fit for turning one text into another: translate, summarize, transcribe.</span>')
    ex+=ecard(ox+492,tops[2],560,CHh,f'<span><b style="font-family: \'Space Grotesk\', sans-serif; font-size: 20px">Decoder-only · GPT</b> <span style="font-family: \'IBM Plex Mono\', monospace; font-size: 14px; color: #9A3412">Jun 2018</span><br>Autoregressive, trained self-supervised by next-word prediction from the words to its left:<span style="color: #6B6F7A; font-size: 0.8em; line-height: 0; position: relative; top: -0.35em">†</span> <span style="{tok}">The cat sat on the</span> → <span style="{nxt}">mat</span>. Generates by feeding each word back in.</span>',border=HL,bw=2)
    ex+=ecard(ox+1148,tops[0],440,CHh,'<span><b>Used today for</b><br>Search ranking, classification, entity extraction, sentence embeddings for retrieval (RoBERTa, sentence-transformers).</span>',bg="#FBFAF7")
    ex+=ecard(ox+1148,tops[1],440,CHh,'<span><b>Used today for</b><br>Translation, summarization and speech-to-text (T5, BART, Whisper).</span>',bg="#FBFAF7")
    ex+=ecard(ox+1148,tops[2],440,CHh,'<span><b>This became the LLM</b><br>GPT-2 → GPT-3 → ChatGPT, and Claude, Gemini, Llama, DeepSeek, Qwen, Mistral, Grok: nearly every model in the rows to the right.</span>',border=HL,bw=2,bg="#FFF7F2")
    ex+=f'<h3 style="position: absolute; left: {ox}px; top: {oy-24}px; margin: 0; font-family: \'Space Grotesk\', sans-serif; font-size: 34px; line-height: 1.1; font-weight: 700; color: {INK}">Encoder vs. decoder: why BERT reads and GPT writes</h3>'
    ex+=f'<div style="position: absolute; left: {ox}px; top: {oy+26}px; width: 1268px; font-size: 18px; line-height: 1.4; color: {MUTED}">Both came out of the 2017 Transformer within months of each other in 2018. Each kept a different half, and that choice decided what it could do.</div>'
    return ex
