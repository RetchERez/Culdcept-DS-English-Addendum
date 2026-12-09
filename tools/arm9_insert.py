"""Insert translated strings into the English ARM9.
usage: arm9_insert.py eng_arm9.bin jp_arm9_decompressed.bin strings.tsv out.bin"""
import sys,struct
B=0x2000000
def main(engp,jpp,tsv,outp):
    e=bytearray(open(engp,'rb').read());j=open(jpp,'rb').read()
    ptrs={}
    for k in range(0,len(e)-3,4):
        v=struct.unpack_from('<I',e,k)[0]-B
        if 0<=v<len(e): ptrs.setdefault(v,[]).append(k)
    targets=set(ptrs)
    # free pool: bytes that were JP text and are now dead zero padding
    pool=[];i=0
    while i<len(e):
        if e[i]==0 and j[i]!=0 and i>0 and e[i-1]==0:
            s=i
            while i<len(e) and e[i]==0 and j[i]!=0 and i not in targets: i+=1
            if i-s>=6: pool.append([s,i-s])
        i+=1
    rows=[l.rstrip('\n').split('\t') for l in open(tsv,encoding='utf-8') if l.strip() and not l.startswith('#')]
    stats={'inplace':0,'moved':0}
    for off,jp,en in rows:
        o=int(off,16);jpb=jp.replace('\\n','\n').encode('cp932');enb=en.replace('\\n','\n').encode('cp932')+b'\0'
        assert e[o:o+len(jpb)]==jpb and e[o+len(jpb)]==0,('mismatch at',off,jp,e[o:o+len(jpb)])
        cap=len(jpb)+1
        while o+cap<len(e) and e[o+cap]==0 and (o+cap) not in targets: cap+=1
        if len(enb)<=cap:
            e[o:o+cap]=enb+b'\0'*(cap-len(enb));stats['inplace']+=1;continue
        if o not in ptrs: raise SystemExit(f'{off} does not fit ({len(enb)}>{cap}) and has no pointer')
        for p in pool:
            a=(p[0]+3)&~3;need=a-p[0]+len(enb)
            if need<=p[1]-1:  # keep a zero before next data
                e[a:a+len(enb)]=enb;p[1]-=need;p[0]+=need;break
        else: raise SystemExit('pool exhausted')
        for k in ptrs[o]: struct.pack_into('<I',e,k,B+a)
        e[o:o+len(jpb)+1]=b'\0'*(len(jpb)+1);stats['moved']+=1
    open(outp,'wb').write(e);print(stats,'pool left',sum(p[1] for p in pool))
if __name__=='__main__': main(*sys.argv[1:5])
