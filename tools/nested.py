"""Sub-archive helpers: many CULDCEPT.DAT entries are u32 offset tables of sub-files (offset table length = first offset)."""
import struct
def sub_offsets(d):
    if len(d)<8: return None
    first=struct.unpack_from('<I',d,0)[0]
    if first<4 or first%4 or first>len(d) or first>0x10000: return None
    n=first//4;offs=list(struct.unpack_from('<%dI'%n,d,0))
    if any(o>len(d) for o in offs) or any(offs[k]>offs[k+1] for k in range(n-1) if offs[k+1]): return None
    return offs
def split(d):
    offs=sub_offsets(d)
    if not offs: return None
    ends=sorted(set(o for o in offs if o)|{len(d)});out=[]
    for o in offs:
        e=next(x for x in ends if x>o) if o<len(d) else o
        out.append((o,d[o:e]))
    return out
