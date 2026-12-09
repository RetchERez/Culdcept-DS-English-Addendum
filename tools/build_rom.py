"""Full build: English v1 ROM + translations -> English v2 ROM.
usage: build_rom.py work_dir out.nds
work_dir must contain eng.nds, x_eng/ (ndsfs extract), dec/arm9_jp.bin, build/arm9.bin (optional), build/dat/NNNN.bin (raw, uncompressed; written as type-3 LZSS)"""
import sys,os,glob
sys.path.insert(0,os.path.dirname(__file__));import ndsbuild,culddat,lzss3,nest_repack,ndsfs
def crc16(d):
    c=0xffff
    for b in d:
        c^=b
        for _ in range(8): c=(c>>1)^0xA001 if c&1 else c>>1
    return c
def fix_banner(rom,title='Culdcept DS\nSEGA'):
    """English banner title (DS menu / game lists) in all six language slots; recompute banner CRC."""
    import struct
    r=bytearray(rom);b=struct.unpack_from('<I',r,0x68)[0]
    t=title.encode('utf-16le');t+=b'\0'*(0x100-len(t))
    for i in range(6): r[b+0x240+i*0x100:b+0x340+i*0x100]=t
    struct.pack_into('<H',r,b+2,crc16(r[b+0x20:b+0x840]))
    return bytes(r)
def main(w,out):
    rom=open(f'{w}/eng.nds','rb').read()
    arm9=open(f'{w}/build/arm9.bin','rb').read() if os.path.exists(f'{w}/build/arm9.bin') else None
    pt=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','translation','arm9_patches.tsv')
    if arm9 and os.path.exists(pt):
        arm9=bytearray(arm9)
        for ln in open(pt,encoding='utf-8'):
            if not ln.strip() or ln.startswith('#'): continue
            a,h=ln.split('\t')[:2];a=int(a,16)-0x2000000;h=bytes.fromhex(h)
            arm9[a:a+len(h)]=h
        sd=f'{w}/build/subs'
        if os.path.exists(f'{sd}/arm9.tsv'):   # ending-movie subtitle hooks (see ending_subs.py)
            for ln in open(f'{sd}/arm9.tsv'):
                a,old,new,_=ln.split('\t');a=int(a,16)-0x2000000
                assert arm9[a:a+4]==bytes.fromhex(old),('hook site changed',hex(a))
                arm9[a:a+4]=bytes.fromhex(new)
        arm9=bytes(arm9)
    rep={}
    for f in glob.glob(f'{w}/build/dat/*.bin'):
        raw=open(f,'rb').read();z=lzss3.entry(raw)
        assert lzss3.decompress(z)==raw
        rep[int(os.path.basename(f)[:4])]=z if len(z)<len(raw)+3 else culddat.stored(raw)
    src=open(f'{w}/x_eng/CULDCEPT.DAT','rb').read();E=culddat.entries(src);nest={}
    for f in glob.glob(f'{w}/build/nest/*.bin'):
        b=os.path.basename(f)[:-4];n,k=int(b[:4]),int(b[5:7])
        nest.setdefault(n,{})[k]=open(f,'rb').read()
    for n,new in nest.items():
        assert n not in rep;o,s=E[n][:2];rep[n]=nest_repack.repack(src[o:o+s],new)
    for f in glob.glob(f'{w}/build/raw/*.bin'):   # pre-built raw entries (own container formats)
        n=int(os.path.basename(f)[:4]);assert n not in rep;rep[n]=open(f,'rb').read()
    dat=culddat.repack(src,rep)
    files={'CULDCEPT.DAT':dat};y9=[]
    sd=f'{w}/build/subs'
    if os.path.exists(f'{sd}/y9.tsv'):
        import struct
        h=ndsfs.parse(rom)[0]
        for ln in open(f'{sd}/y9.tsv'):
            ov,size,bss=[int(x,16) for x in ln.split()];e=h['ov9_off']+32*ov
            fid=struct.unpack_from('<I',rom,e+24)[0];files[fid]=open(f'{sd}/ov{ov}.bin','rb').read()
            assert len(files[fid])==size;y9.append((e,size,bss))
    new=ndsbuild.build(rom,arm9=arm9,files=files)
    if y9:
        import struct
        new=bytearray(new)
        for e,size,bss in y9: struct.pack_into('<I',new,e+8,size);struct.pack_into('<I',new,e+12,bss);struct.pack_into('<I',new,e+28,0)
        struct.pack_into('<H',new,0x15e,ndsbuild.crc16(new[:0x15e]));new=bytes(new)
    new=fix_banner(new)
    assert len(new)<=128<<20
    print('ROM size %d (64 MiB = %d, free %d)'%(len(new),64<<20,(64<<20)-len(new)))
    open(out,'wb').write(new);print('built',out,len(new),'bytes; replaced DAT entries:',sorted(rep))
if __name__=='__main__': main(*sys.argv[1:3])
