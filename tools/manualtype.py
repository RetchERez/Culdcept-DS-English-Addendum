"""Typeset English manual pages for Culdcept DS and encode them back to the game's formats.

Page spec (dict):
  title: str                     header bar text (top screen)
  sub:   str|None                orange sub-header (top screen, under title)
  top / bottom: list of items    flowed from a start y
  keep_top / keep_bottom: [(x0,y0,x1,y1), ...]  regions copied verbatim from the Japanese page
  bar: 'full' | 'gloss'          bottom button bar variant
Items:
  ('y', n)                 set cursor y
  ('gap', n)               add vertical space
  ('h', text)              bold heading
  ('p', text, indent=6)    wrapped paragraph
  ('b', text)              bullet (black square) with hanging indent
  ('n', text)              note (reference mark) with hanging indent
  ('t', term, text)        glossary entry: bold term, then indented definition
  ('icon', box, text)      icon cropped from JP page box, text wrapped right of it
  ('img', box, x, y)       paste JP crop at (x,y)
  ('clear', box)           restore clean background in box
  ('at', x, y, text, opts) absolute text; opts: dict(size, bold, color, center, anchor_w)
Inline markup: **bold**, {{blue}}.
"""
import re,struct
import numpy as np
from PIL import Image,ImageDraw,ImageFont

FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONTB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
BLACK=(16,16,16);BLUE=(24,48,224);WHITE=(255,255,255)
SIZE=12;LINE=12;LEFT=9;RIGHT=250

_fc={}
def font(bold=False,size=None):
    size=size or SIZE;k=(bold,size)
    if k not in _fc: _fc[k]=ImageFont.truetype(FONTB if bold else FONT,size)
    return _fc[k]

def tokens(text):
    """split markup into (word, bold, blue) tokens; '\n' forces a break"""
    out=[];bold=blue=False
    for part in re.split(r'(\*\*|\{\{|\}\}|\n)',text):
        if part=='**': bold=not bold;continue
        if part=='{{': blue=True;continue
        if part=='}}': blue=False;continue
        if part=='\n': out.append(('\n',bold,blue));continue
        for w in re.findall(r'\S+\s*|\s+',part): out.append((w,bold,blue))
    return out

def layout(text,x0,width,indent=None,size=None):
    """returns list of lines; each line = [(x,word,bold,blue)]; indent = x of continuation lines"""
    indent=x0 if indent is None else indent
    lines=[[]];x=x0;lim=x0+width
    for w,b,bl in tokens(text):
        if w=='\n': lines.append([]);x=indent;continue
        f=font(b,size);wl=f.getlength(w);wr=f.getlength(w.rstrip())
        if x+wr>lim and lines[-1]:
            lines.append([]);x=indent
            if not w.strip(): continue
        lines[-1].append((x,w,b,bl));x+=wl
        lim=indent+width-(indent-x0) if len(lines)>1 else x0+width
    return lines

def smartq(t):
    """straight double quotes -> curly, alternating open/close"""
    out='';o=True
    for ch in t:
        if ch=='"': out+='\u201c' if o else '\u201d';o=not o
        elif ch=="'": out+='\u2019'
        else: out+=ch
    return out

class Canvas:
    def __init__(s,bg):
        s.im=bg.copy();s.d=ImageDraw.Draw(s.im);s.y=0;s.bg=bg
    def draw_lines(s,lines,y,size=None,color=BLACK,lh=None):
        lh=lh or LINE
        for ln in lines:
            for x,w,b,bl in ln:
                s.d.text((x,y),w,font=font(b,size),fill=BLUE if bl else color)
            y+=lh
        return y
    def para(s,text,x=None,indent=None,width=None,size=None,color=BLACK,lh=None):
        text=smartq(text)
        x=LEFT if x is None else x
        width=(RIGHT-x) if width is None else width
        s.y=s.draw_lines(layout(text,x,width,indent,size),s.y,size,color,lh)

def run_items(c,items,jp):
    for it in items:
        k=it[0]
        if k=='y': c.y=it[1]
        elif k=='gap': c.y+=it[1]
        elif k=='h': c.para('**'+it[1]+'**')
        elif k=='p': c.para(it[1],x=it[2] if len(it)>2 else LEFT)
        elif k=='b':
            c.d.rectangle((LEFT+1,c.y+3,LEFT+6,c.y+8),fill=BLACK);c.para(it[1],x=LEFT+10)
        elif k=='n':
            c.d.text((LEFT,c.y),'*',font=font(True),fill=BLACK);c.para(it[1],x=LEFT+9)
        elif k=='t':
            c.para('**'+it[1]+'**');c.para(it[2],x=LEFT+8);c.y+=1
        elif k=='icon':
            x0,y0,x1,y1=it[1];c.im.paste(jp.crop(it[1]),(LEFT,c.y-1));tx=LEFT+(x1-x0)+3
            y=c.y;c.para(it[2],x=tx);c.y=max(c.y,y+(y1-y0))+1
        elif k=='img':
            c.im.paste(jp.crop(it[1]),(it[2],it[3]))
        elif k=='clear':
            c.im.paste(c.bg.crop(it[1]),it[1][:2])
        elif k=='at':
            _,x,y,text=it[:4];o=it[4] if len(it)>4 else {}
            f=font(o.get('bold',False),o.get('size'))
            if o.get('center'): x=x-f.getlength(text)/2
            if o.get('right'): x=x-f.getlength(text)
            col=o.get('color',BLACK)
            if o.get('outline'):
                for dx,dy in ((-1,0),(1,0),(0,-1),(0,1)): c.d.text((x+dx,y+dy),text,font=f,fill=o['outline'])
            c.d.text((x,y),text,font=f,fill=col)

# ---------- encoders ----------
def bgr555(rgb):
    r,g,b=[min(31,(v+4)>>3) for v in rgb];return r|g<<5|b<<10

def encode_bottom(im,orig):
    """8bpp linear, 0x20 header, 256 colours"""
    # index 0 is transparent on hardware: use 255 colours at indices 1..255
    q=im.convert('RGB').quantize(255,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
    pal=q.getpalette()[:765];pal+= [0]*(765-len(pal))
    out=bytearray(orig[:0x20])+orig[0x20:0x22]
    for k in range(255): out+=struct.pack('<H',bgr555(pal[3*k:3*k+3]))
    out+=bytes(b+1 for b in q.tobytes());assert len(out)==len(orig);return bytes(out)

def _kmeans(px,k,iters=8):
    px=px.astype(np.float32);u=np.unique(px,axis=0)
    if len(u)<=k: c=u
    else:
        c=u[np.linspace(0,len(u)-1,k).astype(int)]
        for _ in range(iters):
            lab=((px[:,None,:]-c[None])**2).sum(2).argmin(1)
            for j in range(len(c)):
                m=px[lab==j]
                if len(m): c[j]=m.mean(0)
    c=np.vstack([c,np.zeros((k-len(c),3),np.float32)]) if len(c)<k else c
    return c

def encode_top(im,orig,banks=16,rounds=6):
    """4bpp tiled 256x192, 16 palettes of 16 colours, one palette per 8x8 tile"""
    a=np.array(im.convert('RGB')).astype(np.float32)
    # snap to 15-bit so palette matches what hardware shows
    a=np.round(a/8.225)*8.225
    tiles=a.reshape(24,8,32,8,3).transpose(0,2,1,3,4).reshape(768,64,3)
    # init: cluster tiles by mean colour+std
    feat=np.hstack([tiles.mean(1),tiles.std(1)])
    cent=feat[np.linspace(0,767,banks).astype(int)].copy()
    for _ in range(10):
        lab=((feat[:,None]-cent[None])**2).sum(2).argmin(1)
        for j in range(banks):
            if (lab==j).any(): cent[j]=feat[lab==j].mean(0)
    for r in range(rounds):
        pals=[_kmeans(tiles[lab==j].reshape(-1,3),15) if (lab==j).any() else np.zeros((15,3),np.float32) for j in range(banks)]
        P=np.stack(pals)  # banks,15,3 (index 0 of each bank is transparent on hardware)
        err=((tiles[:,None,:,None,:]-P[None,:,None,:,:])**2).sum(-1).min(-1).sum(-1)  # 768,banks
        lab=err.argmin(1)
    pals=[_kmeans(tiles[lab==j].reshape(-1,3),15,12) if (lab==j).any() else np.zeros((15,3),np.float32) for j in range(banks)]
    P=np.clip(np.stack(pals),0,255)
    out=bytearray(orig[:0x10])
    for j in range(banks):
        out+=orig[0x10+32*j:0x10+32*j+2]   # slot 0: transparent, keep original
        for k in range(15): out+=struct.pack('<H',bgr555([int(v) for v in P[j,k]]))
    pix=bytearray()
    for t in range(768):
        idx=((tiles[t][:,None,:]-P[lab[t]][None])**2).sum(-1).argmin(1)+1
        for i in range(0,64,2): pix.append(int(idx[i])|int(idx[i+1])<<4)
    out+=pix+bytes(int(x) for x in lab)
    assert len(out)==len(orig),(len(out),len(orig));return bytes(out)
