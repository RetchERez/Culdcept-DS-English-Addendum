"""English labels for the post-match Analysis tables (DAT entries 125 and 126, bottom screen tilemaps).
usage: analysis_table.py work_dir   (reads dat_eng/0125.bin, 0126.bin; writes build/dat/)"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, tilescreen as T
from rules_panel import textmask
from PIL import Image
HD,HI,HS,HB=0xd,7,4,0xb      # header fill / ink / shadow / lower border
LF,LI,LS=0xc,4,0xb           # label fill / ink / shadow
PAGES={125:(['Magic at End','Tolls Received','Tolls Paid'],[['MP','Land','Sym'],['No.','Max','Total'],['No.','Max','Total']]),
       126:(['Attacking','Defending','Other'],[['No.','Won',None],['No.','Won',None],['Spell','Land','Laps']])}
def draw(img,mk,x,y,ink,shadow,ok):
    h,w=mk.shape
    for dy in range(h):
        for dx in range(w):
            if mk[dy,dx] and img[y+dy,x+dx+1] in ok: img[y+dy,x+dx+1]=shadow
    for dy in range(h):
        for dx in range(w):
            if mk[dy,dx]: img[y+dy,x+dx]=ink
def page(d,heads,labels):
    img,pal,ent=T.render(d);img=img.copy()
    for g in range(3):
        y0=12+50*g
        band=img[y0:y0+9,8:248];band[np.isin(band,[HI,HS])]=HD
        row=img[y0+9,8:248];row[row==HS]=HB
        mk=textmask(heads[g],9,True);h,w=mk.shape
        draw(img,mk,128-w//2,y0+(9-h)//2+1,HI,HS,(HD,))
        for r in range(3):
            if labels[g][r] is None: continue
            ly=25+50*g+12*r
            img[ly-1:ly+10,6:33]=LF
            mk=textmask(labels[g][r],9)
            ys=np.where(mk.any(1))[0];xs=np.where(mk.any(0))[0];mk=mk[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1];h,w=mk.shape
            assert w<=26 and h<=10,(labels[g][r],w,h)
            a=ly+4
            while img[a-1,10]==LF: a-=1
            b=ly+4
            while img[b+1,10]==LF: b+=1
            cap=min(h,7)                       # centre the cap height, let descenders hang
            draw(img,mk,6+(27-w)//2,a+(b-a+1-cap)//2,LI,LF,(LF,))
    nd,n,o=T.encode(d,img)
    assert n<=o,'more tiles than the original (%d > %d): the game loads them into a fixed VRAM slot'%(n,o)
    return nd,img,pal,n,o
def main(w):
    prev=[]
    for n,(heads,labels) in PAGES.items():
        d=open(f'{w}/dat_eng/{n:04d}.bin','rb').read()
        nd,img,pal,nt,ot=page(d,heads,labels)
        open(f'{w}/build/dat/{n:04d}.bin','wb').write(nd);prev.append(T.to_rgb(img,pal))
        print('analysis table: entry %d, %d tiles (orig %d), %d bytes (orig %d)'%(n,nt,ot,len(nd),len(d)))
    return prev
if __name__=='__main__':
    p=main(sys.argv[1])
    if len(sys.argv)>2:
        C=Image.new('RGB',(256,384))
        for i,im in enumerate(p): C.paste(im,(0,192*i))
        C.resize((512,768),Image.NEAREST).save(sys.argv[2])
