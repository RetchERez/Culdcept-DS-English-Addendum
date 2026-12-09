"""Entry 84 blob @0x4f6: Book-screen badges (two 32x16 OBJs, 4bpp tiled, 16-colour palette first).
ルール -> Rules.  usage: rules_badge.py in.bin out.bin [preview.png]"""
import sys
from PIL import Image
G={'R':["##.","#.#","#.#","##.","#.#","#.#","#.#"],
   'u':[None,None,"#.#","#.#","#.#","#.#",".##"],
   'l':["#"]*7,
   'e':[None,None,".#.","#.#","###","#..",".##"],
   's':[None,None,".##","#..",".#.","..#","##."]}
INK,BG=15,3
def main(src,dst,prev=None):
    d=bytearray(open(src,'rb').read())
    def o(x,y): t=(y//8)*4+x//8;return 32+t*32+(y%8)*4+(x%8)//2,4*(x&1)
    def gp(x,y): a,s=o(x,y);return d[a]>>s&15
    def sp(x,y,v): a,s=o(x,y);d[a]=(d[a]&~(15<<s))|(v<<s)
    for base in (0,16):
        for y in range(base+3,base+12):
            for x in range(1,19):
                if gp(x,y)==INK: sp(x,y,BG)
        x=2
        for c in 'Rules':
            for dy,row in enumerate(G[c]):
                if row:
                    for dx,ch in enumerate(row):
                        if ch=='#': sp(x+dx,base+4+dy,INK)
            x+=len(G[c][-1])+1
    open(dst,'wb').write(d)
    if prev:
        P=[((c&31)<<3,(c>>5&31)<<3,(c>>10&31)<<3) for c in __import__('struct').unpack_from('<16H',d,0)]
        im=Image.new('RGB',(32,32));p=im.load()
        for y in range(32):
            for x in range(32): p[x,y]=P[gp(x,y)]
        im.resize((256,256),Image.NEAREST).save(prev)
if __name__=='__main__': main(*sys.argv[1:])
