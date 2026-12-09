"""Map title banners (shown when a battle starts): replace the Japanese lettering with English.
Each map container (CULDCEPT.DAT 136-146) holds a 200x64 BGR555 banner as sub-blob 4.
usage: map_banners.py work_dir   (reads x_eng/CULDCEPT.DAT, writes build/nest/NNNN_04.bin)
The emblem/background are kept; the old lettering is inpainted (with matching grain) and
English is drawn in a bold serif with the original cream-to-orange gradient and drop shadow."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import culddat,culdcomp,nest_repack
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
F='/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
BOX={136:(96,8,180,60),137:(96,8,180,60),138:(96,8,184,60),139:(96,8,182,60),140:(96,8,177,60),
     141:(96,8,182,60),142:(96,8,182,56),143:(92,8,182,60),144:(96,8,182,60),145:(88,14,192,52),146:(92,8,192,60)}
TXT={136:('Fort City','Roka'),137:('Trade City','Sneff'),138:('Mystic Mountains','Karin'),139:('Desert of Death','Goza'),
     140:('Icy Village','Kelder'),141:('Fertile Land','Talio'),142:('Scorching Hell','Gilman'),143:('Forest of No Return','Bisteam'),
     144:('Ruined City','Nabath'),145:(None,'Dark Abyss'),146:('Legendary Coliseum','Arena')}
SRC={}
def erase(i):
    a=SRC[i].copy()
    x0,y0,x1,y1=BOX[i]
    g=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY).astype(int)
    gm=cv2.cvtColor(cv2.medianBlur(a,15),cv2.COLOR_RGB2GRAY).astype(int)
    m=(np.abs(g-gm)>11).astype(np.uint8)
    box=np.zeros_like(m);box[y0:y1,x0:x1]=1;m&=box
    m=cv2.dilate(m,np.ones((5,5),np.uint8))&box
    out=cv2.inpaint(a,m*255,5,cv2.INPAINT_TELEA).astype(int)
    # restore grain: high-pass of unmasked pixels, tiled into the masked area
    hp=a.astype(int)-cv2.GaussianBlur(a,(0,0),2).astype(int)
    src=hp[:, :x0] if x0>40 else hp
    rng=np.random.default_rng(i)
    ys,xs=np.nonzero(m)
    sy=rng.integers(0,src.shape[0],len(ys));sx=rng.integers(0,src.shape[1],len(xs))
    out[ys,xs]+=np.clip(src[sy,sx],-12,12)
    return np.clip(out,0,255).astype(np.uint8)
def fit(text,maxw,size):
    while size>6:
        f=ImageFont.truetype(F,size)
        if f.getbbox(text)[2]<=maxw: return f
        size-=1
    return f
def draw(i):
    base=erase(i);x0,y0,x1,y1=BOX[i];S=4
    W,H=200*S,64*S
    small,big=TXT[i];cx=(x0+x1)/2*S;maxw=(x1-x0-4)*S
    layer=Image.new('L',(W,H),0);dr=ImageDraw.Draw(layer)
    items=[]
    if small:
        fs=fit(small,maxw,13*S);fb=fit(big,maxw,24*S)
        items=[(small,fs,22*S),(big,fb,47*S)]
    else:
        fb=fit(big,maxw,22*S);items=[(big,fb,40*S)]
    for t,f,baseline in items:
        bb=f.getbbox(t);w=bb[2]-bb[0]
        dr.text((cx-w/2-bb[0],baseline),t,font=f,fill=255,anchor='ls')
    # gradient fill: cream at top of each glyph line to orange at bottom
    ys=np.arange(H)[:,None]
    grad=np.zeros((H,W,3),float)
    top=np.array([255,242,205.]);bot=np.array([236,158,72.])
    for t,f,baseline in items:
        asc=f.getbbox(t)[1];h=baseline-(baseline+f.getbbox(t,anchor='ls')[1])
        ytop=baseline+f.getbbox(t,anchor='ls')[1];ybot=baseline
        k=np.clip((ys-ytop)/max(1,ybot-ytop),0,1)
        sel=(ys>=ytop-2*S)&(ys<=ybot+3*S)
        grad=np.where(sel[...,None],top*(1-k[...,None])+bot*k[...,None],grad)
    L=np.asarray(layer,float)/255
    shadow=np.asarray(layer.filter(ImageFilter.GaussianBlur(1.2*S)),float)/255
    shadow=np.roll(np.roll(shadow,int(1.5*S),0),int(1.5*S),1)
    big_base=np.asarray(Image.fromarray(base).resize((W,H),Image.NEAREST),float)
    out=big_base*(1-0.85*shadow[...,None])+np.array([25,8,0.])*0.85*shadow[...,None]
    out=out*(1-L[...,None])+grad*L[...,None]
    res=Image.fromarray(np.clip(out,0,255).astype(np.uint8)).resize((200,64),Image.LANCZOS)
    return res

def load(w):
    D=culdcomp.Decomp(open(f'{w}/dec/arm9_jp.bin','rb').read(),open(f'{w}/dec/itcm.bin','rb').read())
    A=open(f'{w}/x_eng/CULDCEPT.DAT','rb').read();E=culddat.entries(A)
    for i in TXT:
        o,s=E[i];raw=A[o:o+s];st,_=nest_repack.layout(raw)
        r=culdcomp.decompress_entry(D,raw[st[4]:]);assert len(r)==25600,(i,len(r))
        a=np.frombuffer(r,'<u2').reshape(64,200)
        SRC[i]=np.stack([(a&31)<<3,((a>>5)&31)<<3,((a>>10)&31)<<3],-1).astype(np.uint8)
def encode(im):
    a=np.asarray(im.convert('RGB')).astype(np.uint16)>>3
    return (0x8000|a[...,0]|(a[...,1]<<5)|(a[...,2]<<10)).astype('<u2').tobytes()
if __name__=='__main__':
    w=sys.argv[1];load(w);os.makedirs(f'{w}/build/nest',exist_ok=True)
    for i in TXT:
        open(f'{w}/build/nest/%04d_04.bin'%i,'wb').write(encode(draw(i)))
    print('map banners:',len(TXT))
