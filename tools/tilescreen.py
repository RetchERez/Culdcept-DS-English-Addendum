"""Tile-set + tilemap containers in CULDCEPT.DAT (e.g. entries 108, 115):
u32 palette_off, u32 tiles_off, u32 map_off; 16-colour palette; 4bpp tiles; map = u8 w, u8 h (tiles) + u16 entries.
render() -> (indexed numpy array HxW, palette); encode() rebuilds tiles+map from an indexed image."""
import struct
import numpy as np
from PIL import Image

def parse(d):
    po,to,mo=struct.unpack_from('<3I',d,0)
    pal=[((v&31)<<3,((v>>5)&31)<<3,((v>>10)&31)<<3) for v in struct.unpack_from('<16H',d,po)]
    w,h=d[mo],d[mo+1];ent=struct.unpack_from('<%dH'%(w*h),d,mo+2)
    nt=(mo-to)//32
    tiles=np.zeros((nt,8,8),np.uint8)
    raw=np.frombuffer(d[to:to+nt*32],np.uint8).reshape(nt,8,4)
    tiles[:,:,0::2]=raw&15;tiles[:,:,1::2]=raw>>4
    return po,to,mo,pal,w,h,list(ent),tiles

def render(d):
    po,to,mo,pal,w,h,ent,tiles=parse(d)
    img=np.zeros((h*8,w*8),np.uint8)
    for i,e in enumerate(ent):
        t=tiles[e&0x3ff]
        if e&0x400: t=t[:,::-1]
        if e&0x800: t=t[::-1]
        img[(i//w)*8:(i//w)*8+8,(i%w)*8:(i%w)*8+8]=t
    return img,pal,ent

def to_rgb(img,pal):
    P=np.array(pal,np.uint8);return Image.fromarray(P[img])

def encode(d,img):
    """rebuild tiles+map from indexed img, keeping palette bits of the original map; returns new entry bytes"""
    po,to,mo,pal,w,h,ent,tiles=parse(d)
    uniq={};tl=[];newent=[]
    for i,e in enumerate(ent):
        t=img[(i//w)*8:(i//w)*8+8,(i%w)*8:(i%w)*8+8]
        found=None
        for fl,v in ((0,t),(0x400,t[:,::-1]),(0x800,t[::-1]),(0xc00,t[::-1,::-1])):
            k=v.tobytes()
            if k in uniq: found=uniq[k]|fl;break
        if found is None:
            uniq[t.tobytes()]=len(tl);tl.append(t.copy());found=len(tl)-1
        newent.append((e&0xf000)|found)
    tb=bytearray()
    for t in tl:
        for y in range(8):
            for x in range(0,8,2): tb.append(int(t[y,x])|int(t[y,x+1])<<4)
    head=bytearray(d[:to])
    newmo=to+len(tb)
    struct.pack_into('<I',head,8,newmo)
    mp=bytes([w,h])+struct.pack('<%dH'%len(newent),*newent)
    return bytes(head)+bytes(tb)+mp+d[mo+2+2*w*h:],len(tl),len(tiles)
