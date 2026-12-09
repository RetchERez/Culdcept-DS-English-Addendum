"""Encoder for CULDCEPT.DAT type 3 (LZSS): flag byte LSB-first, 1=literal,
0=ref (b0, b1): dist=((b1&0xF0)<<4)|b0 (1..4095), len=(b1&0xF)+3 (3..18)."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from culddat import varint

def compress_stream(d,maxchain=64):
    n=len(d);out=bytearray();i=0;head={};prev=[-1]*n
    def ins(p):
        if p+2<n:
            k=d[p:p+3];prev[p]=head.get(k,-1);head[k]=p
    while i<n:
        fpos=len(out);out.append(0);flags=0
        for bit in range(8):
            if i>=n: break
            best=0;bd=0
            if i+2<n:
                c=head.get(d[i:i+3],-1);ch=0;lim=min(18,n-i)
                while c>=0 and i-c<=4095 and ch<maxchain:
                    l=3
                    while l<lim and d[c+l]==d[i+l]: l+=1
                    if l>best: best=l;bd=i-c
                    if l==lim: break
                    c=prev[c];ch+=1
            if best>=3:
                out.append(bd&0xFF);out.append(((bd>>4)&0xF0)|(best-3))
                for p in range(i,i+best): ins(p)
                i+=best
            else:
                flags|=1<<bit;out.append(d[i]);ins(i);i+=1
        out[fpos]=flags
    return bytes(out)

def entry(d): return b'\x03'+varint(len(d))+compress_stream(d)

def decompress(e):
    """reference decoder (python) for the stream after type+varint"""
    assert e[0]==3
    if e[1]&0x80: n=((e[1]&0x7f)<<8)|e[2]|(e[3]<<15);p=4
    else: n=(e[1]<<8)|e[2];p=3
    o=bytearray()
    while len(o)<n:
        f=e[p]|0x100;p+=1
        while f!=1 and len(o)<n:
            if f&1: o.append(e[p]);p+=1
            else:
                b0,b1=e[p],e[p+1];p+=2;dist=((b1&0xF0)<<4)|b0
                for _ in range((b1&0xF)+3): o.append(o[-dist])
            f>>=1
    return bytes(o[:n])
