# Usage: run from a folder containing x_jp/, x_eng/ (from ndsfs.py) and dec/ (arm9_jp.bin, itcm.bin). Writes dat_jp/ and dat_eng/.
import sys,os,collections;sys.path.insert(0,'/home/user/tools');import culddat,culdcomp
D=culdcomp.Decomp(open('dec/arm9_jp.bin','rb').read(),open('dec/itcm.bin','rb').read())
for tag in ('jp','eng'):
    A=open(f'x_{tag}/CULDCEPT.DAT','rb').read();os.makedirs(f'dat_{tag}',exist_ok=True);st=collections.Counter()
    for i,(o,s) in enumerate(culddat.entries(A)):
        d=A[o:o+s]
        try: out=culdcomp.decompress_entry(D,d)
        except Exception as e: out=None;st['err']+=1
        if out is None: out=d;st['raw_type_%d'%d[0]]+=1
        else: st['dec_type_%d'%d[0]]+=1
        open(f'dat_{tag}/{i:04d}.bin','wb').write(out)
    print(tag,dict(st),flush=True)
