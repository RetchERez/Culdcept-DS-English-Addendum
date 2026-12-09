"""Extract sub-blobs of stored (type 0) CULDCEPT.DAT container entries.
A container's stored payload is a table of big-endian 24-bit offsets (from the entry's first byte),
terminated by 0; each sub-blob is a normal compressed record (type byte + varint + data).
usage: nest_extract.py DAT arm9_jp.bin itcm.bin outdir"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import culddat,culdcomp

def subs(dat,E,n):
    o,s=E[n][:2];raw=dat[o:o+s]
    if not s or raw[0]!=0: return None
    if raw[1]&0x80: hl=((raw[1]&0x7f)<<8)|raw[2]|(raw[3]<<15);p=4
    else: hl=(raw[1]<<8)|raw[2];p=3
    hdr=raw[p:p+hl];offs=[]
    for i in range(0,hl-2,3):
        v=(hdr[i]<<16)|(hdr[i+1]<<8)|hdr[i+2]
        if v==0: break
        offs.append(v)
    if not offs or any(not(p+hl<=v<s) for v in offs) or offs!=sorted(offs): return None
    ends=offs[1:]+[s]
    return [(v,raw[v:e]) for v,e in zip(offs,ends)]

def main(datf,arm9,itcm,out):
    dat=open(datf,'rb').read();E=culddat.entries(dat)
    D=culdcomp.Decomp(open(arm9,'rb').read(),open(itcm,'rb').read())
    os.makedirs(out,exist_ok=True);cnt=0
    for n in range(len(E)):
        ss=subs(dat,E,n)
        if not ss: continue
        for k,(off,blob) in enumerate(ss):
            try: r=culdcomp.decompress_entry(D,blob)
            except Exception: r=None
            if r: open(os.path.join(out,'%04d_%02d.bin'%(n,k)),'wb').write(r);cnt+=1
    print('extracted',cnt)
if __name__=='__main__': main(*sys.argv[1:])
