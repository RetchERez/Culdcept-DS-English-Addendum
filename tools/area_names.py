"""English area names for the 18 maps (DAT entry 164).
usage: area_names.py work_dir   (reads x_eng/CULDCEPT.DAT, writes build/raw/0164.bin)

Entry 164 is a u32 offset table of 18 map records. Each record is a u32 table of
4 parts; part 2 is compressed map data that ends with the map's area names
(NUL-separated Shift-JIS, e.g. "中央エリア"). The Land Info panel and Info Mode
show them. The names are replaced in place (English is shorter) and part 2 is
recompressed; record and entry offset tables are rewritten."""
import sys,os,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import culdcomp,culddat,lzss3
NAMES={'中央エリア':'Central','東エリア':'East','西エリア':'West','北エリア':'North',
       '南エリア':'South','外エリア':'Outer','内エリア':'Inner'}
def table(b):
    n=struct.unpack_from('<I',b,0)[0]//4
    return list(struct.unpack_from('<%dI'%n,b,0))
def fix_part(r):
    r=bytearray(r);n=0
    for jp,en in NAMES.items():
        j=jp.encode('cp932')
        i=0
        while True:
            i=r.find(b'\0'+j+b'\0',i)
            if i<0: break
            e=en.encode('ascii');r[i+1:i+1+len(j)]=e+b'\0'*(len(j)-len(e));n+=1;i+=1
    return bytes(r),n
def build(w):
    D=culdcomp.Decomp(open(f'{w}/dec/arm9_jp.bin','rb').read(),open(f'{w}/dec/itcm.bin','rb').read())
    A=open(f'{w}/x_eng/CULDCEPT.DAT','rb').read();E=culddat.entries(A);o,s=E[164];raw=A[o:o+s]
    top=table(raw);assert all(top)
    ends=top[1:]+[len(raw)];recs=[];total=0
    for a,b in zip(top,ends):
        rec=raw[a:b];p=table(rec)
        cuts=sorted(set(x for x in p[:5] if x));bounds=cuts[1:]+[len(rec)]
        r=culdcomp.decompress_entry(D,rec[p[2]:])
        new,n=fix_part(r);total+=n
        z=lzss3.entry(new);assert lzss3.decompress(z)==new
        out=bytearray(rec[:cuts[0]]);mp={}
        for x,y in zip(cuts,bounds):
            mp[x]=len(out);out+=z if x==p[2] else rec[x:y]
        offs=[mp[x] if x else 0 for x in p[:5]]+p[5:]  # slots 0-4: part offsets; slot 5: size of part 4
        struct.pack_into('<%dI'%len(p),out,0,*offs)
        assert culdcomp.decompress_entry(D,bytes(out[offs[2]:])+b'\0'*0)==new
        recs.append(bytes(out))
    out=bytearray(raw[:top[0]]);offs=[]
    for r in recs:
        # Each record starts with a u32 offset table that the game reads with plain 32-bit loads;
        # the ARM9 rotates unaligned loads, so records must stay 4-byte aligned like the original.
        while len(out)%4: out.append(0)
        offs.append(len(out));out+=r
    assert all(o%4==0 for o in offs)
    struct.pack_into('<%dI'%len(offs),out,0,*offs)
    assert not any(j.encode('cp932') in b''.join([culdcomp.decompress_entry(D,r[table(r)[2]:]) for r in recs]) for j in NAMES)
    return bytes(out),total
if __name__=='__main__':
    w=sys.argv[1];d,n=build(w);os.makedirs(f'{w}/build/raw',exist_ok=True)
    open(f'{w}/build/raw/0164.bin','wb').write(d);print('area names: %d replaced, entry 164 %d bytes'%(n,len(d)))
