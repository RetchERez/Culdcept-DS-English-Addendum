"""Render Culdcept DS bitmap entries: header u16 hdrsize(0x20), u16 flags, u16 w, u16 h, u8 bpp, ..., u16 palcount@0x0a; palette BGR555 follows header, pixels follow palette."""
import struct
from PIL import Image
def render(d):
    if len(d)<0x40 or struct.unpack_from('<H',d,0)[0]!=0x20: return None
    w,h=struct.unpack_from('<HH',d,4);bpp=d[8];pc=struct.unpack_from('<H',d,0xa)[0]
    if not(0<w<=1024 and 0<h<=1024 and bpp in (4,8) and 0<pc<=256): return None
    po=0x20;px=po+pc*2;need=w*h*bpp//8
    if px+need>len(d): return None
    pal=[]
    for k in range(pc):
        c=struct.unpack_from('<H',d,po+2*k)[0];pal.append(((c&31)<<3,(c>>5&31)<<3,(c>>10&31)<<3))
    pal+= [(255,0,255)]*(256-len(pal))
    im=Image.new('RGB',(w,h));p=im.load();q=px
    for y in range(h):
        for x in range(w):
            if bpp==8: v=d[q];q+=1
            else:
                v=d[q+(x>>1)]>>(4*(x&1))&15
            p[x,y]=pal[v]
        if bpp==4: q+=w//2
    return im
