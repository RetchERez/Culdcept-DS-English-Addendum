"""Story Mode prologue (DAT 915 'SCEN'): 28 A3I5 textures, 256x16, texels at P[k-1]+64 where P[k] are the
16-byte all-white palettes. Alpha (top 3 bits) carries the glyph coverage, index 0 = white.
usage: prologue_text.py dat_915.bin lines.txt out.bin [preview.png]"""
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
F='/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'
def palettes(d):
    P=[];i=0
    while True:
        i=d.find(b'\xff\x7f'*8,i)
        if i<0: return P
        P.append(i);i+=16
def draw(text,size,align='c'):
    f=ImageFont.truetype(F,size);SS=4
    fb=ImageFont.truetype(F,size*SS);bb=fb.getbbox(text)
    w=(bb[2]-bb[0])//SS
    im=Image.new('L',(256*SS,16*SS),0);dr=ImageDraw.Draw(im)
    x=(128-w//2) if align=='c' else (236-w)
    dr.text((x*SS-bb[0],13*SS),text,font=fb,fill=255,anchor='ls')
    a=np.array(im.resize((256,16),Image.LANCZOS)).astype(np.float32)/255
    return np.clip(np.round(a*7),0,7).astype(np.uint8),w
def main(src,lines,dst,prev=None):
    d=bytearray(open(src,'rb').read());P=palettes(d);assert len(P)==29
    L=[l.rstrip('\n') for l in open(lines,encoding='utf-8') if not l.startswith('#')];assert len(L)==28
    size=13;rows=[]
    for k,t in enumerate(L,1):
        a,w=draw(t,size,'r' if k==1 else 'c');assert w<=250,(t,w)
        o=P[k-1]+64;d[o:o+4096]=(a.reshape(-1)<<5).astype(np.uint8).tobytes();rows.append(a)
    open(dst,'wb').write(d)
    if prev:
        S=Image.new('RGB',(256,28*18),(20,16,12))
        for k,a in enumerate(rows):
            S.paste(Image.fromarray((a*36).astype(np.uint8)).convert('RGB'),(0,k*18))
        S.resize((512,S.height*2),Image.NEAREST).save(prev)
if __name__=='__main__': main(*sys.argv[1:])
