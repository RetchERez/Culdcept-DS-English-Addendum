"""Story chapter title cards: DAT 185 = table of BE u16 offsets (from entry start, first = table size),
each a compressed 200x96 4bpp image (0x20 header, 16 greys: 0 transparent, 1 black .. 15 white).
usage: chapter_cards.py raw_entry_185.bin titles.txt out_raw_entry.bin [preview.png]"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,lzss3
from PIL import Image,ImageDraw,ImageFont
F='/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
W,H=200,96;SS=4
def line(dr,text,cy,size,maxw=192):
    while True:
        f=ImageFont.truetype(F,size*SS);bb=f.getbbox(text)
        if (bb[2]-bb[0])/SS+4<=maxw or size<=12: break
        size-=1
    dr.text((W*SS//2,cy*SS),text,font=f,fill=255,anchor='mm',stroke_width=2*SS,stroke_fill=1)
TS=26
def fits(t,size):
    f=ImageFont.truetype(F,size*SS);bb=f.getbbox(t);return (bb[2]-bb[0])/SS+4<=192
def card(head,title):
    im=Image.new('L',(W*SS,H*SS),0);dr=ImageDraw.Draw(im)
    line(dr,head,20,17);line(dr,title,75,TS)
    # 0 = empty, 1 = outline, 255 = fill -> coverage maps
    a=np.array(im)
    cov=np.array(Image.fromarray(((a>0)*255).astype(np.uint8)).resize((W,H),Image.LANCZOS)).astype(np.float32)/255
    fill=np.array(Image.fromarray(((a==255)*255).astype(np.uint8)).resize((W,H),Image.LANCZOS)).astype(np.float32)/255
    g=np.clip(fill/np.maximum(cov,1e-3),0,1)          # brightness inside the glyph
    idx=np.where(cov<0.45,0,1+np.round(g*14)).astype(np.uint8)
    return idx
def encode(orig,idx):
    out=bytearray(orig[:0x40]);f=idx.reshape(-1)
    out+=bytes((f[i]|(f[i+1]<<4)) for i in range(0,len(f),2))
    assert len(out)==len(orig);return bytes(out)
def main(src,titles,dst,prev=None):
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    import culdcomp
    here=os.path.dirname(os.path.abspath(__file__))
    raw=open(src,'rb').read();Ht=int.from_bytes(raw[:2],'big')
    st=[int.from_bytes(raw[i:i+2],'big') for i in range(0,Ht,2)]
    T=[l.rstrip('\n').split('|') for l in open(titles,encoding='utf-8') if l.strip() and not l.startswith('#')]
    assert len(T)==len(st)==10
    global TS
    while not all(fits(t,TS) for _,t in T): TS-=1
    print('title size',TS)
    D=culdcomp.Decomp(open(os.environ['ARM9'],'rb').read(),open(os.environ['ITCM'],'rb').read())
    blobs=[];imgs=[]
    for a,(h,t) in zip(st,T):
        orig=culdcomp.decompress_entry(D,raw[a:]);idx=card(h,t);new=encode(orig,idx)
        z=lzss3.entry(new);assert lzss3.decompress(z)==new;blobs.append(z);imgs.append(idx)
    out=bytearray(Ht)
    for k,z in enumerate(blobs):
        out[2*k:2*k+2]=len(out).to_bytes(2,'big');out+=z
    assert len(out)<65536 and out[0]==0
    open(dst,'wb').write(out)
    if prev:
        S=Image.new('RGB',(2*204,5*100),(90,70,40))
        for k,i in enumerate(imgs):
            g=(np.maximum(i.astype(int)-1,0)*255//14).astype(np.uint8);rgb=Image.fromarray(g).convert('RGB')
            S.paste(rgb,((k%2)*204,(k//2)*100),Image.fromarray(((i>0)*255).astype(np.uint8)))
        S.resize((S.width*2,S.height*2),Image.NEAREST).save(prev)
if __name__=='__main__': main(*sys.argv[1:])
