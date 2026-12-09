"""Minimal VCDIFF (RFC 3284) encoder producing xdelta3-compatible patches.
Default code table, ADD/COPY(mode 0, VCD_SELF) only, adler32 per window (xdelta3 extension).
usage: vcdiff_encode.py source target out.xdelta"""
import sys,zlib
BLOCK=32;WIN=1<<22

def varint(n):
    b=[n&0x7f];n>>=7
    while n: b.append(0x80|(n&0x7f));n>>=7
    return bytes(reversed(b))

def index(src):
    h={}
    for i in range(0,len(src)-BLOCK+1,BLOCK):
        h.setdefault(src[i:i+BLOCK],i)
    return h

def ops_for(src,tgt,h,t0,t1):
    """greedy: find copies from src for tgt[t0:t1]; returns list of ('A',bytes) / ('C',srcaddr,len)"""
    ops=[];i=t0;lit=t0
    while i+BLOCK<=t1:
        s=h.get(tgt[i:i+BLOCK])
        if s is None:
            i+=1;continue
        # extend backwards and forwards
        b=0
        while i-b>lit and s-b>0 and tgt[i-b-1]==src[s-b-1]: b+=1
        a=i-b;sa=s-b;e=i+BLOCK;se=s+BLOCK
        while e<t1 and se<len(src) and tgt[e]==src[se]: e+=1;se+=1
        if a>lit: ops.append(('A',tgt[lit:a]))
        ops.append(('C',sa,e-a));i=lit=e
    if lit<t1: ops.append(('A',tgt[lit:t1]))
    return ops

def window(ops,tgt_chunk):
    copies=[o for o in ops if o[0]=='C']
    data=bytearray();inst=bytearray();addr=bytearray()
    if copies:
        lo=min(o[1] for o in copies);hi=max(o[1]+o[2] for o in copies)
    for o in ops:
        if o[0]=='A':
            inst+=bytes([1])+varint(len(o[1]));data+=o[1]
        else:
            inst+=bytes([19])+varint(o[2]);addr+=varint(o[1]-lo)
    body=bytearray()
    body+=varint(len(tgt_chunk))
    body+=bytes([0])       # delta indicator
    body+=varint(len(data))+varint(len(inst))+varint(len(addr))
    body+=zlib.adler32(tgt_chunk).to_bytes(4,'big')
    body+=data+inst+addr
    win=bytearray()
    if copies:
        win+=bytes([0x01|0x04])+varint(hi-lo)+varint(lo)
    else:
        win+=bytes([0x04])
    win+=varint(len(body)-4-len(data)-len(inst)-len(addr)+4+len(data)+len(inst)+len(addr)-4) if False else b''
    # delta encoding length = everything after itself
    win+=varint(len(body))+body
    return bytes(win)

def encode(src,tgt):
    h=index(src);out=bytearray(b'\xd6\xc3\xc4\x00\x00')
    for t0 in range(0,len(tgt),WIN):
        t1=min(len(tgt),t0+WIN)
        out+=window(ops_for(src,tgt,h,t0,t1),tgt[t0:t1])
    return bytes(out)

if __name__=='__main__':
    s=open(sys.argv[1],'rb').read();t=open(sys.argv[2],'rb').read()
    p=encode(s,t);open(sys.argv[3],'wb').write(p);print('patch',len(p),'bytes')
