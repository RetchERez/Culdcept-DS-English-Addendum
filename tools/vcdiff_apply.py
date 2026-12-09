"""Minimal VCDIFF (xdelta3, no secondary compression) decoder: vcdiff_apply.py source patch out"""
import sys,zlib
def table():
    T=[((3,0),(0,0))]+[((1,s),(0,0)) for s in range(18)]
    for m in range(9):
        T.append(((4+m,0),(0,0)))
        T+= [((4+m,s),(0,0)) for s in range(4,19)]
    for m in range(6):
        for a in range(1,5):
            T+= [((1,a),(4+m,c)) for c in range(4,7)]
    for m in range(6,9):
        T+= [((1,a),(4+m,4)) for a in range(1,5)]
    T+= [((4+m,4),(1,1)) for m in range(9)]
    return T
T=table()
def vi(b,p):
    v=0
    while True:
        x=b[p];p+=1;v=(v<<7)|(x&0x7f)
        if not x&0x80: return v,p
def adler32(b): return zlib.adler32(b)&0xffffffff
def apply(src,d):
    assert d[:3]==b'\xd6\xc3\xc4'
    ind=d[4];p=5
    assert not ind&3,'secondary compression / custom table unsupported'
    if ind&4: n,p=vi(d,p);p+=n
    out=bytearray();bad=0
    while p<len(d):
        wi=d[p];p+=1;sl=sp=0
        if wi&3: sl,p=vi(d,p);sp,p=vi(d,p)
        seg=src[sp:sp+sl] if wi&1 else out[sp:sp+sl]
        dl,p=vi(d,p);tl,p=vi(d,p);p+=1
        a,p=vi(d,p);i,p=vi(d,p);c,p=vi(d,p)
        ck=None
        if wi&4: ck=int.from_bytes(d[p:p+4],'big');p+=4
        data=d[p:p+a];inst=d[p+a:p+a+i];addr=d[p+a+i:p+a+i+c];p+=a+i+c
        w=bytearray();dp=ip=ap=0;near=[0]*4;ni=0;same=[0]*768
        while ip<len(inst):
            op=inst[ip];ip+=1
            for typ,size in T[op]:
                if typ==0: continue
                if size==0: size,ip=vi(inst,ip)
                if typ==1: w+=data[dp:dp+size];dp+=size
                elif typ==3: w+=data[dp:dp+1]*size;dp+=1
                else:
                    mode=typ-4;here=sl+len(w)
                    if mode==0: v,ap=vi(addr,ap)
                    elif mode==1: v,ap=vi(addr,ap);v=here-v
                    elif mode<6: v,ap=vi(addr,ap);v+=near[mode-2]
                    else: v=same[(mode-6)*256+addr[ap]];ap+=1
                    near[ni]=v;ni=(ni+1)%4;same[v%768]=v
                    if v+size<=sl: w+=seg[v:v+size]
                    else:
                        for k in range(size):
                            q=v+k;w.append(seg[q] if q<sl else w[q-sl])
        assert len(w)==tl
        if ck is not None and adler32(bytes(w))!=ck: bad+=1
        out+=w
    return bytes(out),bad
if __name__=='__main__':
    s=open(sys.argv[1],'rb').read();d=open(sys.argv[2],'rb').read()
    o,bad=apply(s,d);open(sys.argv[3],'wb').write(o)
    print('wrote',len(o),'bytes; windows with checksum mismatch:',bad)
