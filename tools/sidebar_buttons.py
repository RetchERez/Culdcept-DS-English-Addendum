"""Entry 85 blob 0 (64x696 4bpp linear, 0x10 header + 16 colours): card-list side buttons.
クリーチャー/アイテム/スペル/全カード/カタログ/終了 -> Creature/Item/Spell/All Cards/Catalog/Exit.
usage: sidebar_buttons.py in.bin out.bin [preview.png]"""
import sys,struct
from PIL import Image
G={
'C':[".###","#...","#...","#...","#...","#...",".###"],
'I':["###",".#.",".#.",".#.",".#.",".#.","###"],
'S':[".###","#...","#...",".##.","...#","...#","###."],
'A':[".##.","#..#","#..#","####","#..#","#..#","#..#"],
'E':["####","#...","#...","###.","#...","#...","####"],
'r':[None,None,"#.#","##.","#..","#..","#.."],
'e':[None,None,".##.","#..#","####","#...",".###"],
'a':[None,None,".##.","...#",".###","#..#",".###"],
't':[".#.",".#.","###",".#.",".#.",".#.","..#"],
'u':[None,None,"#..#","#..#","#..#","#..#",".###"],
'm':[None,None,"####.","#.#.#","#.#.#","#.#.#","#.#.#"],
'p':[None,None,"###.","#..#","#..#","#..#","###.","#...","#..."],
'l':["#","#","#","#","#","#","#"],
'd':["...#","...#",".###","#..#","#..#","#..#",".###"],
's':[None,None,".###","#...",".##.","...#","###."],
'o':[None,None,".##.","#..#","#..#","#..#",".##."],
'g':[None,None,".###","#..#","#..#","#..#",".###","...#",".##."],
'x':[None,None,"#..#","#..#",".##.","#..#","#..#"],
'i':["#",".","#","#","#","#","#"],
' ':["..","..","..","..","..","..",".."],
}
def gw(c): return max(len(r) for r in G[c] if r)
def tw(s): return sum(gw(c) for c in s)+len(s)-1
LABELS=['Creature']*6+['Item','Spell',None,'All Cards','Catalog','Exit']
INK,BG=15,1
def main(src,dst,prev=None):
    d=bytearray(open(src,'rb').read());W=64;H=struct.unpack_from('<H',d,6)[0]
    def gp(x,y): return d[0x30+y*32+x//2]>>(4*(x&1))&15
    def sp(x,y,v):
        o=0x30+y*32+x//2;s=4*(x&1);d[o]=(d[o]&~(15<<s))|(v<<s)
    tops=[6+58*k for k in range(12)]
    for top,lab in zip(tops,LABELS):
        if lab is None: continue
        y0=top+16
        for y in range(top+11,top+27):
            for x in range(4,42):
                if gp(x,y) in (INK,2) and not(x<6 or x>39): sp(x,y,BG)
        x=4+(38-tw(lab)+1)//2
        for c in lab:
            for dy,row in enumerate(G[c]):
                if row:
                    for dx,ch in enumerate(row):
                        if ch=='#': sp(x+dx,y0+dy,INK)
            x+=gw(c)+1
    open(dst,'wb').write(d)
    if prev:
        P=[];[P.append(((c&31)<<3,(c>>5&31)<<3,(c>>10&31)<<3)) for c in struct.unpack_from('<16H',d,0x10)]
        im=Image.new('RGB',(W,H));p=im.load()
        for y in range(H):
            for x in range(W):p[x,y]=P[gp(x,y)]
        im.crop((0,0,46,H)).resize((92,H*2),Image.NEAREST).save(prev)
if __name__=='__main__': main(*sys.argv[1:])
