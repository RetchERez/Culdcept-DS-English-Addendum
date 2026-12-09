"""Build the ending-movie subtitle add-on.
usage: ending_subs.py work_dir   (needs work_dir/dec/ov1.bin = decompressed overlay 1)
Writes work_dir/build/subs/{ov1.bin, arm9.tsv, y9.tsv} which build_rom.py applies:
 - overlay 1 grows: old content + its 64-byte bss as zeros + subtitle code/data (bss size -> 0)
 - three bl hooks in the ARM9 movie player"""
import sys,os,struct,subprocess
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__))
OV1=0x218bcc0; OV1_SIZE=0xe7e0; OV1_BSS=0x40; LIMIT=0x219cce0   # overlay 3 base
BASE=OV1+OV1_SIZE+OV1_BSS
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; SIZE=11; FH=14; LINE_H=15
FRAME_OFS=int(os.environ.get('SUB_FRAME_OFS','6'))  # measured in-game: lines appeared 6 movie frames early
def font():
    f=ImageFont.truetype(FONT,SIZE);asc,_=f.getmetrics()
    W,ADV,LSB,OFF,bits=[],[],[],[],bytearray()
    for ch in range(32,127):
        c=chr(ch);adv=round(f.getlength(c))
        im=Image.new('L',(24,FH),0);ImageDraw.Draw(im).text((4,0),c,font=f,fill=255)
        bb=im.getbbox()
        if not bb: W.append(0);ADV.append(adv);LSB.append(0);OFF.append(len(bits));continue
        x0,x1=bb[0],bb[2];w=x1-x0
        vals=[min(3,(im.getpixel((x,y))+42)//85) for y in range(FH) for x in range(x0,x1)]
        OFF.append(len(bits));W.append(w);ADV.append(adv);LSB.append(x0-4)
        for i in range(0,len(vals),4):
            b=0
            for j,v in enumerate(vals[i:i+4]): b|=v<<(2*j)
            bits.append(b)
    return f,W,ADV,LSB,OFF,bits
def subs(path,f):
    rows=[]
    for l in open(path,encoding='utf-8'):
        if l.startswith('#') or not l.strip(): continue
        a,b,t=l.rstrip('\n').split('\t');t=t.replace('\\n','\n')
        for line in t.split('\n'):
            w=sum(round(f.getlength(c)) for c in line);assert w<=248,(line,w)
        rows.append((int(a),int(b),t))
    return rows
def main(w):
    f,W,ADV,LSB,OFF,bits=font()
    rows=subs(os.path.join(HERE,'..','translation','ending_subs.tsv'),f)
    txt=bytearray();tab=[]
    for a,b,t in rows: tab.append((a,b,len(txt)));txt+=t.encode('ascii')+b'\0'
    arr=lambda n,t,v:'static const %s %s[]={%s};\n'%(t,n,','.join(map(str,v)))
    h=('#define FONT_H %d\n#define LINE_H %d\n#define TXT_TOP 8\n#define TXT_BOT 17\n#define FRAME_OFS %d\n#define SUB_N %d\n'%(FH,LINE_H,FRAME_OFS,len(tab))
       +arr('FONT_W','u8',W)+arr('FONT_ADV','u8',ADV)+'static const signed char FONT_LSB[]={%s};\n'%','.join(map(str,LSB))
       +arr('FONT_OFF','u16',OFF)+arr('FONT_BITS','u8',bits)
       +'static const u16 SUBS[][3]={%s};\n'%','.join('{%d,%d,%d}'%r for r in tab)
       +'static const char SUB_TXT[]={%s};\n'%','.join(map(str,txt)))
    out=os.path.join(w,'build','subs');os.makedirs(out,exist_ok=True)
    open(os.path.join(out,'subdata.h'),'w').write(h)
    ld=os.path.join(out,'subs.ld')
    open(ld,'w').write('SECTIONS { . = 0x%x; .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } _end = .; /DISCARD/ : { *(.ARM.*) *(.comment) } }\n'%BASE)
    o=os.path.join(out,'subs.o');elf=os.path.join(out,'subs.elf');bn=os.path.join(out,'subs.bin')
    subprocess.run(['clang','--target=armv5te-none-eabi','-marm','-O2','-ffreestanding','-fno-builtin','-nostdlib','-fno-pic',
                    '-I',out,'-c',os.path.join(HERE,'subs','subs.c'),'-o',o],check=True)
    subprocess.run(['ld.lld','-T',ld,'-o',elf,o,'--no-pie'],check=True)
    subprocess.run(['llvm-objcopy','-O','binary','--only-section=.text','--only-section=.rodata','--only-section=.data',elf,bn],check=True)
    syms={}
    for l in subprocess.run(['llvm-nm',elf],capture_output=True,text=True,check=True).stdout.split('\n'):
        p=l.split()
        if len(p)==3: syms[p[2]]=int(p[0],16)
    blob=open(bn,'rb').read();end=syms['_end'];blob+=b'\0'*(end-BASE-len(blob))
    assert end<=LIMIT,('too big',hex(end))
    ov=open(os.path.join(w,'dec','ov1.bin'),'rb').read();assert len(ov)==OV1_SIZE
    new=ov+b'\0'*OV1_BSS+blob
    open(os.path.join(out,'ov1.bin'),'wb').write(new)
    def bl(src,dst): return struct.pack('<I',0xeb000000|(((dst-src-8)>>2)&0xffffff)).hex()
    hooks=[(0x20027a4,0x218be28,'sub_enter'),(0x2002d14,0x2091578,'sub_frame'),(0x2002d9c,0x218bdd8,'sub_exit')]
    with open(os.path.join(out,'arm9.tsv'),'w') as fp:
        for src,orig,name in hooks: fp.write('%x\t%s\t%s\t%s\n'%(src,bl(src,orig),bl(src,syms[name]),name))
    open(os.path.join(out,'y9.tsv'),'w').write('1\t%x\t0\n'%len(new))
    print('subtitles: %d lines, add-on %d bytes at 0x%x-0x%x (limit 0x%x)'%(len(tab),len(blob),BASE,end,LIMIT))
if __name__=='__main__': main(sys.argv[1])
