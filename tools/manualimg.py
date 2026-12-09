"""Manual page formats. Top: 4bpp tiled, 0x10 header, 256-colour palette (16 banks), 768 tiles, then 1 bank byte per tile.
Bottom: 8bpp linear, 0x20 header, 256-colour palette."""
import struct
from PIL import Image
def bgr(c): return ((c&31)<<3|(c&31)>>2,(c>>5&31)<<3|(c>>5&31)>>2,(c>>10&31)<<3|(c>>10&31)>>2)
def pal(d,o,n=256): return [bgr(struct.unpack_from('<H',d,o+2*k)[0]) for k in range(n)]
def top_render(d):
    hs=d[0];w,h=struct.unpack_from('<HH',d,4);P=pal(d,hs);px=hs+512;nt=(w//8)*(h//8);banks=d[px+nt*32:px+nt*33]
    im=Image.new('RGB',(w,h));p=im.load();tw=w//8
    for t in range(nt):
        tx,ty=(t%tw)*8,(t//tw)*8;bk=banks[t]&15
        for yy in range(8):
            for xx in range(8):
                b=d[px+t*32+yy*4+xx//2];v=(b>>(4*(xx&1)))&15;p[tx+xx,ty+yy]=P[bk*16+v] if v else P[0]  # index 0 = transparent -> backdrop
    return im
def bottom_render(d):
    hs=struct.unpack_from('<H',d,0)[0];w,h=struct.unpack_from('<HH',d,4);pc=struct.unpack_from('<H',d,0xa)[0]
    P=pal(d,hs,pc);px=hs+pc*2;im=Image.new('RGB',(w,h));im.putdata([P[v] for v in d[px:px+w*h]]);return im
