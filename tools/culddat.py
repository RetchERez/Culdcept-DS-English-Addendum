"""CULDCEPT.DAT archive: table of (offset,size) u32 pairs; table length = first offset"""
import struct
def entries(d):
    first=struct.unpack_from('<I',d,0)[0];n=first//8
    return [struct.unpack_from('<II',d,8*i) for i in range(n)]

def varint(n):
    """Size header used after the type byte (decoder at ARM9 0x02093D74)."""
    if n<0x8000: return bytes([n>>8,n&0xff])
    if n<(1<<22): return bytes([0x80|((n>>8)&0x7f),n&0xff,n>>15])
    raise ValueError('size too large')
def stored(data): return b'\x00'+varint(len(data))+data
def repack(orig,replace):
    """orig: original DAT bytes; replace: {index: new raw entry bytes (already with type header)}"""
    ents=entries(orig);n=len(ents);hdr=8*n
    out=bytearray(hdr);
    for i,(o,s) in enumerate(ents):
        while len(out)%4: out.append(0)
        blob=replace.get(i,orig[o:o+s]);st=len(out);out+=blob
        import struct;struct.pack_into('<II',out,8*i,st,len(blob))
    return bytes(out)
