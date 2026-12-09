"""English Wi-Fi idle warning graphic (DAT entry 118).
usage: wifi_warning.py work_dir [preview.png]
Entry 118 is one compressed sprite file: 0x60-byte cell header, 16-colour palette at
0x60, then four 64x64 4bpp pieces laid out left to right (256x64 image). The Japanese
("次のターンまでに入力操作がなければ、試合を中断します") is replaced with English drawn in
the file's own grey ramp. Writes build/dat/0118.bin (raw; build_rom compresses it)."""
import sys,os,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import culdcomp,culddat
from PIL import Image,ImageDraw,ImageFont
LINES=['If there is no input by your next turn,','the match will be suspended.']
FONT='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
GREYS=[15,14,13,11,9,5,4,3,2,1]          # palette indices, light -> dark
def load(w):
    D=culdcomp.Decomp(open(f'{w}/dec/arm9_jp.bin','rb').read(),open(f'{w}/dec/itcm.bin','rb').read())
    A=open(f'{w}/x_eng/CULDCEPT.DAT','rb').read();E=culddat.entries(A);o,s=E[118]
    r=culdcomp.decompress_entry(D,A[o:o+s]);assert len(r)==0x2080;return r
def unpack(r):
    im=[[0]*256 for _ in range(64)]
    for p in range(4):
        for t in range(64):
            b0=0x80+(p*64+t)*32
            for y in range(8):
                for x in range(8):
                    b=r[b0+y*4+x//2];im[(t//8)*8+y][p*64+(t%8)*8+x]=(b>>4) if x&1 else b&15
    return im
def pack(r,im):
    r=bytearray(r)
    for p in range(4):
        for t in range(64):
            b0=0x80+(p*64+t)*32
            for y in range(8):
                for x in range(0,8,2):
                    yy=(t//8)*8+y;xx=p*64+(t%8)*8+x
                    r[b0+y*4+x//2]=im[yy][xx]|(im[yy][xx+1]<<4)
    return bytes(r)
def build(w):
    r=load(w);im=unpack(r)
    rows=[y for y in range(64) if sum(1 for x in range(256) if im[y][x] in (6,8,10))>200]  # red bars
    y0=max(y for y in rows if y<32)+1;y1=min(y for y in rows if y>32)
    # icon: leftmost red block inside the band
    icon_x1=max(x for y in range(y0,y1) for x in range(0,80) if im[y][x] in (6,8,10))
    x0=icon_x1+8;x1=253
    for y in range(y0,y1):
        for x in range(x0,256): im[y][x]=15
    S=4;W=(x1-x0)*S;H=(y1-y0)*S
    size=14
    while True:
        f=ImageFont.truetype(FONT,size*S);wd=max(f.getlength(t) for t in LINES)
        if wd<=W: break
        size-=0.5
    big=Image.new('L',(W,H),0);d=ImageDraw.Draw(big)
    lh=size*S*1.25;top=(H-lh*len(LINES))/2
    for i,t in enumerate(LINES): d.text((0,top+i*lh),t,font=f,fill=255)
    sm=big.resize((x1-x0,y1-y0),Image.LANCZOS)
    for y in range(y1-y0):
        for x in range(x1-x0):
            a=sm.getpixel((x,y))
            if a>8: im[y0+y][x0+x]=GREYS[min(len(GREYS)-1,round(a/255*(len(GREYS)-1)))]
    return pack(r,im),im,r
def preview(im,r,path):
    pal=[struct.unpack_from('<H',r,0x60+2*i)[0] for i in range(16)]
    pal=[((c&31)<<3,((c>>5)&31)<<3,((c>>10)&31)<<3) for c in pal]
    p=Image.new('RGB',(256,64))
    for y in range(64):
        for x in range(256): p.putpixel((x,y),pal[im[y][x]])
    p.save(path)
if __name__=='__main__':
    w=sys.argv[1];new,im,r=build(w)
    os.makedirs(f'{w}/build/dat',exist_ok=True);open(f'{w}/build/dat/0118.bin','wb').write(new)
    if len(sys.argv)>2: preview(im,r,sys.argv[2])
    print('wifi warning: entry 118 written')
