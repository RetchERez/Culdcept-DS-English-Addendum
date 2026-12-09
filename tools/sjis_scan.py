"""Find Shift-JIS strings (with game control codes) containing Japanese: sjis_scan.py file [minjp]"""
import sys
def scan(d,minjp=2,lo=0,hi=None):
    hi=len(d) if hi is None else hi
    res=[];i=lo
    while i<hi:
        j=i;jp=0;s=[]
        while j<hi and d[j]!=0:
            c=d[j]
            if c<0x80: s.append(chr(c) if c>=0x20 or c==0x0a else '{%02X}'%c);j+=1;continue
            if (0x81<=c<=0x9f or 0xe0<=c<=0xef) and j+1<hi:
                try: ch=d[j:j+2].decode('cp932')
                except: break
                if '぀'<=ch<='ヿ' or '一'<=ch<='鿿': jp+=1
                s.append(ch);j+=2;continue
            break
        if j<hi and d[j]==0 and jp>=minjp:
            res.append((i,''.join(s)));i=j+1
        else: i=j+1 if j>i else i+1
    return res
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read()
    for o,s in scan(d,int(sys.argv[2]) if len(sys.argv)>2 else 2): print(hex(o)+'\t'+s.replace('\n','⏎'))
