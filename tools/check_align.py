"""Alignment guard: check_align.py work_dir built.nds
For every CULDCEPT.DAT entry the build replaced, compare the 4-byte alignment of its
offset tables (raw and decompressed) and nest sub-entries with theli's entry (eng.nds).
The ARM9 rotates unaligned 32-bit loads instead of faulting, so an offset table that
moves off a 4-byte boundary makes the game read wrong offsets (v1.0 crash after the
first story battle, entry 164). Exits 1 if any entry gets a new misalignment."""
import sys,os,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ndsfs,culddat,culdcomp,nest_extract

def dat(p):
    d=open(p,'rb').read();h,fat,names=ndsfs.parse(d)
    i=[k for k,v in names.items() if v.endswith('CULDCEPT.DAT')][0];s,e=fat[i];return d[s:e]

def table(b,off=0):
    """u32 offset table at b[off:] if it looks like one (first entry = table size)."""
    if off<0 or off+8>len(b) or off%4: return None
    f=struct.unpack_from('<I',b,off)[0]
    if f==0 or f%4 or f>4096 or off+f>len(b): return None
    t=list(struct.unpack_from('<%dI'%(f//4),b,off))
    return t if all(x<=len(b) for x in t) else None

def misaligned(b):
    """Number of offsets in the top-level table that are not 4-byte aligned (None: no table)."""
    t=table(b)
    return None if not t else sum(1 for x in t if x%4)

def main(w,rom):
    D=culdcomp.Decomp(open(f'{w}/dec/arm9_jp.bin','rb').read(),open(f'{w}/dec/itcm.bin','rb').read())
    A=dat(f'{w}/eng.nds');B=dat(rom);ea=culddat.entries(A);eb=culddat.entries(B);fails=[]
    if len(ea)!=len(eb): fails.append('entry count %d -> %d'%(len(ea),len(eb)))
    fails+=['entry %d starts unaligned'%i for i,(o,s) in enumerate(eb) if o%4]
    checked=0
    for i,((oa,sa),(ob,sb)) in enumerate(zip(ea,eb)):
        ra=A[oa:oa+sa];rb=B[ob:ob+sb]
        if ra==rb: continue
        checked+=1
        for kind,x,y in (('raw',ra,rb),('decompressed',culdcomp.decompress_entry(D,ra) or b'',culdcomp.decompress_entry(D,rb) or b'')):
            ma,mb=misaligned(x),misaligned(y)
            if ma is not None and mb is not None and mb>ma:
                fails.append('entry %d %s offset table: %d unaligned offsets (original %d)'%(i,kind,mb,ma))
        sa_=nest_extract.subs(A,ea,i) or [];sb_=nest_extract.subs(B,eb,i) or []
        if sum(1 for o,_ in sb_ if o%4)>sum(1 for o,_ in sa_ if o%4):
            fails.append('entry %d nest sub-entries newly unaligned'%i)
    for f in fails: print('ALIGN FAIL:',f)
    print('alignment check: %d replaced entries, %s'%(checked,'FAILED' if fails else 'ok'))
    return 1 if fails else 0

if __name__=='__main__': sys.exit(main(*sys.argv[1:3]))
