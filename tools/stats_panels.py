"""English labels for the remaining lower-screen table panels (tile-screen entries, see tilescreen.py):
  109, 110  Cepter statistics tables (Item / Max / Avg / Min)
  116       second Cepter info panel (same labels as entry 115, see panel_labels.py)
  127       third post-match Analysis page (book name, ratio, types/cards)
usage: stats_panels.py work_dir [preview.png]"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, tilescreen as T
from rules_panel import textmask
import panel_labels as PL
from PIL import Image
def tm(s,size=9,bold=False):
    mk=textmask(s,size,bold);ys=np.where(mk.any(1))[0];xs=np.where(mk.any(0))[0]
    return mk[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
def blit(img,mk,x,y,ink,shadow=None,fill=None):
    h,w=mk.shape
    if shadow is not None:
        for dy in range(h):
            for dx in range(w):
                if mk[dy,dx] and img[y+dy,x+dx+1]==fill: img[y+dy,x+dx+1]=shadow
    for dy in range(h):
        for dx in range(w):
            if mk[dy,dx]: img[y+dy,x+dx]=ink
def runs(v):
    out=[];s=None
    for i,b in enumerate(list(v)+[False]):
        if b and s is None: s=i
        if not b and s is not None: out.append((s,i-1));s=None
    return out
def stat_table(d,rows):
    """rows: one (left,right) pair per label row, top to bottom"""
    img,pal,ent=T.render(d);img=img.copy()
    # header: Item / Max / Avg / Min
    band=img[15:24,12:250];assert set(np.unique(band))<={0xc,2,3},np.unique(band)
    band[:]=0xc
    blit(img,tm('Item',9,True),17,16,2)
    for cx,s in ((141,'Max'),(189,'Avg'),(237,'Min')):
        mk=tm(s,9,True);blit(img,mk,cx-mk.shape[1]//2,16,3)
    rr=runs(img[:,8]==8);assert len(rr)==len(rows),(len(rr),len(rows))
    for (a,b),(l,r) in zip(rr,rows):
        assert img[a,95]==8 and img[a,96]!=8
        img[a:b+1,8:96]=8
        y=a+(b-a+1-7)//2
        if l: blit(img,tm(l),11,y,1)
        if r: mk=tm(r);blit(img,mk,93-mk.shape[1],y,1)
        w=(tm(l).shape[1] if l else 0)+(tm(r).shape[1] if r else 0);assert w<=80,(l,r,w)
    return enc(d,img),img,pal
def cepter_panel(d):
    img,pal,ent=T.render(d);img=img.copy()
    rr=runs(img[:,5]==6);assert len(rr)==len(PL.LABELS),rr
    for (a,b),s in zip(rr,PL.LABELS):
        assert img[a,31]==6 and img[a,32]==7
        img[a:b+1,5:32]=6
        x=5+(27-PL.text_w(s))//2;y=a+(b-a+1-7)//2
        for c in s:
            for dy,row in enumerate(PL.G[c]):
                if row:
                    for dx,ch in enumerate(row):
                        if ch=='#': img[y+dy,x+dx]=3
            x+=PL.glyph_w(c)+1
    return enc(d,img),img,pal
def analysis3(d):
    img,pal,ent=T.render(d);img=img.copy()
    for y0,s,dx in ((4,'Book',-3),(28,'Ratio',-3),(77,'Types / Cards',1)):   # dx: keeps the tile count within the original
        band=img[y0:y0+9,8:248];band[np.isin(band,[2,1])]=9
        row=img[y0+9,8:248];row[row==1]=8
        mk=tm(s,9,True);h,w=mk.shape
        blit(img,mk,128-w//2+dx,y0+1+(7-min(h,7))//2,2,1,9)
    return enc(d,img),img,pal
JOBS={109:lambda d:stat_table(d,[('At End','Total'),('','Magic'),('','Land'),('','Symbols'),
                                 ('Tolls In','Count'),('','Magic'),('','Total'),
                                 ('Tolls Paid','Count'),('','Magic'),('','Total')]),
      110:lambda d:stat_table(d,[('Attack','Count'),('','Won'),('Defense','Count'),('','Won'),
                                 ('Spells Used',''),('Lands',''),('Laps','')]),
      116:cepter_panel,127:analysis3}
def enc(d,img):
    nd,n,o=T.encode(d,img)
    assert n<=o,'more tiles than the original (%d > %d): the game loads them into a fixed VRAM slot'%(n,o)
    return nd
def main(w,prev=None):
    ims=[]
    for n,fn in JOBS.items():
        d=open(f'{w}/dat_eng/{n:04d}.bin','rb').read();nd,img,pal=fn(d)
        open(f'{w}/build/dat/{n:04d}.bin','wb').write(nd);ims.append(T.to_rgb(img,pal))
        print('panel %d: %d bytes (orig %d)'%(n,len(nd),len(d)))
    if prev:
        C=Image.new('RGB',(512,384))
        for i,im in enumerate(ims): C.paste(im,(256*(i%2),192*(i//2)))
        C.resize((1024,768),Image.NEAREST).save(prev)
if __name__=='__main__': main(*sys.argv[1:])
