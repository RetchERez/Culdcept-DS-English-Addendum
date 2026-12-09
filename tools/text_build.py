"""Build translated CULDCEPT.DAT text entries 758 (gallery), 318 (rules), 319 (Wi-Fi)."""
import struct,re
def codes(s):
    s=s.replace('\\n','\n')
    return re.sub(r'\{([0-9A-Fa-f]{2})\}',lambda m:chr(int(m.group(1),16)),s).encode('cp932')
def build_758(orig,txt):
    blocks={};cur=None
    for line in open(txt,encoding='utf-8').read().split('\n'):
        if line.startswith('#'): continue
        if line.startswith('== '): cur=int(line[3:]);blocks[cur]=[];continue
        if cur is not None: blocks[cur].append(line)
    n=struct.unpack_from('<H',orig,0)[0]//4
    flags=[struct.unpack_from('<h',orig,4*k+2)[0] for k in range(n)]
    out=bytearray(4*n);body=bytearray()
    for k in range(n):
        lines=blocks[k]
        while lines and lines[-1]=='': lines.pop()
        s=codes('\n'.join(lines))
        struct.pack_into('<Hh',out,4*k,4*n+len(body),flags[k]);body+=s+b'\0'
    res=bytes(out+body);assert len(res)<0x10000;return res
def wrap16(text,center,width=16):
    """The game breaks description panels every 16 characters, mid-word. Word-wrap here and pad
    each line to 16 with spaces (centred for the Rules panel, which centres each line)."""
    if '\\n' in text or '{' in text: return text
    words=text.split(' ');lines=[];cur=''
    for w in words:
        t=(cur+' '+w) if cur else w
        if len(t)<=width: cur=t
        else: lines.append(cur);cur=w
    lines.append(cur)
    assert all(len(l)<=width for l in lines),text
    out=''
    for i,l in enumerate(lines):
        if i==len(lines)-1: out+=l
        elif center:
            pad=width-len(l);out+=' '*(pad//2)+l+' '*(pad-pad//2)
        else: out+=l.ljust(width)
    return out
def wrap_rules(text,width=16,ks=None):
    """Rules description panel (318). Measured in-game: the panel breaks every 16 bytes; the first
    line is centred on its width without trailing spaces, but each continuation line is drawn at
    x = 146 - len/2 (7 px glyphs), i.e. not centred. k leading spaces move the text by 6.5k px, so
    centring a continuation line of n characters needs k = (44 - 3n) / 6.5 spaces."""
    if '\\n' in text or '{' in text: return text
    words=text.split(' ');lines=[];cur=''
    for w in words:
        t=(cur+' '+w) if cur else w
        if len(t)<=width: cur=t
        else: lines.append(cur);cur=w
    lines.append(cur)
    out=''
    for i,l in enumerate(lines):
        if ks is not None: l=' '*min(ks[i],width-len(l))+l
        elif i>0: l=' '*max(0,round((44-3*len(l))/6.5))+l
        assert len(l)<=width,(text,l)
        out+=l if i==len(lines)-1 else l.ljust(width)
    return out
def build_318(orig,tsv,rec=0x1f8):
    d=bytearray(orig)
    for l in open(tsv,encoding='utf-8'):
        if l.startswith('#') or not l.strip(): continue
        p=l.rstrip('\n').split('\t');r,name,desc=p[:3];b=int(r)*rec
        ks=[int(x) for x in p[3].split(',')] if len(p)>3 and p[3] else None
        nb=codes(name);db=codes(wrap_rules(desc,ks=ks))
        assert len(nb)<=16 and len(db)<=62,(r,len(nb),len(db))
        d[b:b+0x11]=nb+b'\0'*(0x11-len(nb));d[b+0x11:b+0x50]=db+b'\0'*(0x3f-len(db))
    return bytes(d)
def build_inplace(orig,tsv):
    d=bytearray(orig)
    for l in open(tsv,encoding='utf-8'):
        if l.startswith('#') or not l.strip(): continue
        off,en=l.rstrip('\n').split('\t');o=int(off,16)
        end=d.index(b'\0',o);cap=end
        while cap<len(d) and d[cap]==0: cap+=1
        eb=codes(en);assert len(eb)<cap-o,(off,len(eb),cap-o)
        d[o:cap]=eb+b'\0'*(cap-o-len(eb))
    return bytes(d)

def blank_crest_subtitles(orig):
    """Crests screen: the string right after each crest name is drawn as a small subtitle.
    The JP game had the English name there; the original patch swapped the fields, leaving the
    Japanese name on screen. Zero those 50 strings in place (nothing else references them)."""
    import re
    d=bytearray(orig);n=0
    for m in re.finditer(rb'Crest of [ -~]+\0((?:[\x81-\x9f\xe0-\xef][\x40-\xfc])+)\0',bytes(d)):
        a,b=m.span(1);d[a:b]=bytes(b-a);n+=1
    assert n in (0,50),n
    return bytes(d)

def build_316_books(orig,tsv,D,decomp,stored):
    """Deck records: BE u16 offset table at 0x1AC48 (33 entries, relative to table); each record is a
    compressed 162-byte blob: name[13] @0, description[49] @0x0D, card list after.
    Translated records are appended (stored) at the end and the table is repointed."""
    T=0x1ac48;d=bytearray(blank_crest_subtitles(orig))
    for l in open(tsv,encoding='utf-8'):
        if l.startswith('#') or not l.strip(): continue
        parts=l.rstrip('\n').split('\t');k=int(parts[0])
        o=T+(d[T+2*k]<<8|d[T+2*k+1]);rec=bytearray(decomp(D,bytes(d[o:o+512])))
        nb=parts[1].encode('cp932');assert len(nb)<=12,(k,parts[1])
        rec[0:0x0d]=nb+b'\0'*(0x0d-len(nb))
        if len(parts)>2 and parts[2]:
            ks=[int(x) for x in parts[3].split(',')] if len(parts)>3 and parts[3] else None
            db=(wrap_rules(parts[2],ks=ks) if ks else wrap16(parts[2],False)).encode('cp932');assert len(db)<=48
            rec[0x0d:0x3e]=db+b'\0'*(0x31-len(db))
        new=stored(bytes(rec));pos=len(d);rel=pos-T;assert rel<0x10000
        d+=new;d[T+2*k]=rel>>8;d[T+2*k+1]=rel&0xff
    return bytes(d)
