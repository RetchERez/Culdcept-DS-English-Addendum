"""Rebuild an NDS ROM replacing ARM9 and/or filesystem files.
Files after the first replaced file are re-laid out (0x200 aligned); FAT, header sizes and header CRC are fixed."""
import struct,sys
sys.path.insert(0,__file__.rsplit('/',1)[0]);import ndsfs
def crc16(d):
    c=0xffff
    for b in d:
        c^=b
        for _ in range(8): c=(c>>1)^0xa001 if c&1 else c>>1
    return c
def build(rom,arm9=None,files={}):
    d=bytearray(rom);h,fat,names=ndsfs.parse(d)
    if arm9 is not None:
        assert len(arm9)==h['arm9_size'],'ARM9 size change not supported'
        d[h['arm9_off']:h['arm9_off']+len(arm9)]=arm9
    byname={v:k for k,v in names.items()}
    repl={(n if isinstance(n,int) else byname[n]):data for n,data in files.items()}
    if repl:
        order=sorted(range(len(fat)),key=lambda i:fat[i][0])
        first=min(fat[i][0] for i in repl)
        blobs={i:(repl[i] if i in repl else bytes(d[fat[i][0]:fat[i][1]])) for i in order if fat[i][0]>=first}
        out=d[:first];newfat=list(fat)
        for i in order:
            if fat[i][0]<first: continue
            while len(out)%0x200: out.append(0)
            s=len(out);out+=blobs[i];newfat[i]=(s,len(out))
        d=out
        for i,(s,e) in enumerate(newfat): struct.pack_into('<II',d,h['fat_off']+8*i,s,e)
    used=len(d);struct.pack_into('<I',d,0x80,used)
    cap=0
    while (0x20000<<cap)<used: cap+=1
    d[0x14]=cap
    struct.pack_into('<H',d,0x15e,crc16(d[:0x15e]))
    return bytes(d)
