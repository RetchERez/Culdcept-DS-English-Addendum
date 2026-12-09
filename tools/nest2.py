"""Generic container walk: stored entry = 00, u16 BE first-blob offset H (from entry start),
then BE u24 offsets of the remaining blobs up to H. Each blob is a compressed record."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import culddat,culdcomp
def starts(raw):
    s=len(raw)
    if s<6 or raw[0]!=0 or raw[1]&0x80: return None
    H=(raw[1]<<8)|raw[2]
    if not(6<=H<s) or (H-3)%3: return None
    st=[H]
    for i in range(3,H,3):
        v=(raw[i]<<16)|(raw[i+1]<<8)|raw[i+2]
        if v==0: break
        st.append(v)
    st=sorted(set(st))
    if any(not(H<=v<s) for v in st): return None
    return st
def blobs(raw):
    st=starts(raw)
    if not st: return None
    return [(v,raw[v:e]) for v,e in zip(st,st[1:]+[len(raw)])]
if __name__=='__main__':
    datf,arm9,itcm,out=sys.argv[1:5]
    dat=open(datf,'rb').read();E=culddat.entries(dat)
    D=culdcomp.Decomp(open(arm9,'rb').read(),open(itcm,'rb').read())
    for n in range(len(E)):
        o,s=E[n][:2];bb=blobs(dat[o:o+s])
        if not bb: continue
        ok=0
        for k,(v,b) in enumerate(bb):
            try: r=culdcomp.decompress_entry(D,b)
            except Exception: r=None
            if r: open(os.path.join(out,'%04d_%02d.bin'%(n,k)),'wb').write(r);ok+=1
        print(n,len(bb),ok)
