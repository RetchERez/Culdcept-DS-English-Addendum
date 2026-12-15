"""Rebuild a stored container entry with some sub-blobs replaced.
Blob indices match nest_extract.py (entry 84 style) / nest2.py (others)."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import nest2,lzss3
def layout(raw):
    """-> (blob starts, header byte range holding the u24 offsets)"""
    if raw[1]&0x80==0:
        hl=(raw[1]<<8)|raw[2]
        st=nest2.starts(raw)
        if st: return st,(0,st[0])
        # entry-84 style: type0, varint hl, then hl bytes of u24 offsets ended by 0
        offs=[]
        for i in range(3,3+hl-2,3):
            v=int.from_bytes(raw[i:i+3],'big')
            if v==0: break
            offs.append(v)
        return offs,(3,3+hl)
    raise ValueError('unsupported container')
def repack(raw,new):
    """new: {index: decompressed bytes}"""
    st,(h0,h1)=layout(raw);ends=st[1:]+[len(raw)]
    out=bytearray(raw[:st[0]]);mp={}
    for k,(a,b) in enumerate(zip(st,ends)):
        # Some blobs are read in place with 16/32-bit loads, so every blob keeps its original
        # offset modulo 4 (the ARM9 rotates or faults on unaligned loads).
        while len(out)%4!=a%4: out.append(0)
        mp[a]=len(out)
        if k in new:
            z=lzss3.entry(new[k]);assert lzss3.decompress(z)==new[k];out+=z
        else: out+=raw[a:b]
    for i in range(h0,h1-2,3):
        v=int.from_bytes(raw[i:i+3],'big')
        if v in mp: out[i:i+3]=mp[v].to_bytes(3,'big')
    assert layout(bytes(out))[0]==[mp[a] for a in st]
    assert all(mp[a]%4==a%4 for a in st)
    return bytes(out)
