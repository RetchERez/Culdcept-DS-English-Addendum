"""Replace the Japanese labels on the Cepter info panel (DAT entry 115, bottom screen).
Labels: ポイント/称号/タイプ/対戦/最終 -> Points/Title/Type/Games/Last.
Entry 115 layout: u32 offsets (palette 0xC, tiles 0x2C, map 0x68C); tile k at 0x2C+32k.
VRAM tile t (as loaded by the game) == file tile t-0xDB.
usage: panel_labels.py dat_115_in.bin out.bin [preview.png]"""
import sys
from PIL import Image

G={
'P':["###.","#..#","#..#","###.","#...","#...","#..."],
'T':["#####","..#..","..#..","..#..","..#..","..#..","..#.."],
'G':[".###","#...","#...","#.##","#..#","#..#",".###"],
'L':["#...","#...","#...","#...","#...","#...","####"],
'o':[None,None,".##.","#..#","#..#","#..#",".##."],
'i':["#",".","#","#","#","#","#"],
'n':[None,None,"###.","#..#","#..#","#..#","#..#"],
't':[".#.",".#.","###",".#.",".#.",".#.","..#"],
's':[None,None,".###","#...",".##.","...#","###."],
'l':["#","#","#","#","#","#","#"],
'e':[None,None,".##.","#..#","####","#...",".###"],
'y':[None,None,"#..#","#..#","#..#","#..#",".###","...#","###."],
'p':[None,None,"###.","#..#","#..#","#..#","###.","#...","#..."],
'a':[None,None,".##.","...#",".###","#..#",".###"],
'm':[None,None,"####.","#.#.#","#.#.#","#.#.#","#.#.#"],
}
def glyph_w(c): return max(len(r) for r in G[c] if r)
def text_w(s): return sum(glyph_w(c) for c in s)+len(s)-1

# label rows (tile rows on screen) and texts; tile columns 14..17 are unique to the labels
LABELS=['Points','Title','Type','Games','Last']
TILEROWS=[(6,9),(11,13)]          # inclusive tile-row ranges holding the labels
COLS=(14,17)
BG,INK=6,1                         # palette indices: label green, black

def tiles_to_canvas(d,mp_rows):
    pass

def main(src,dst,prev=None):
    d=bytearray(open(src,'rb').read())
    import struct
    pal=[struct.unpack_from('<H',d,0xC+2*i)[0] for i in range(16)]
    # the panel map in VRAM uses consecutive tiles for these rows (see notes); reconstruct from fixed ids
    rows={6:[0xe5,0xe6,0xe7,0xe8],7:[0xec,0xed,0xee,0xef],8:[0xf0,0xf1,0xf2,0xf3],9:[0xf4,0xf5,0xf6,0xf7],
          11:[0xfc,0xfd,0xfe,0xff],12:[0x101,0x102,0x103,0x104],13:[0x105,0x106,0x107,0x108]}
    def tile_off(t): return 0x2C+32*(t-0xDB)
    W=32;canvas={}
    for r,ts in rows.items():
        for y in range(8):
            line=[]
            for t in ts:
                o=tile_off(t)
                for x in range(8):
                    b=d[o+y*4+x//2];line.append((b>>(4*(x&1)))&15)
            canvas[r*8+y]=line
    ys=sorted(canvas)
    # find label boxes: maximal runs of rows containing BG pixels
    boxes=[];cur=[]
    for y in ys:
        has=BG in canvas[y]
        if has and (not cur or y==cur[-1]+1): cur.append(y)
        elif has: boxes.append(cur);cur=[y]
        elif cur: boxes.append(cur);cur=[]
    if cur: boxes.append(cur)
    # split tall runs where a border row (no ink, index 7 dominant) separates labels
    out=[]
    for b in boxes:
        seg=[];
        for y in b:
            row=canvas[y]
            if row.count(BG)<4 and seg: out.append(seg);seg=[]
            elif row.count(BG)>=4: seg.append(y)
        if seg: out.append(seg)
    assert len(out)==5,('label boxes',[ (s[0],s[-1]) for s in out])
    for seg,txt in zip(out,LABELS):
        # inner columns: where BG appears in this label's rows
        xs=sorted({x for y in seg for x,v in enumerate(canvas[y]) if v==BG})
        x0,x1=xs[0],xs[-1]
        for y in seg:
            for x in range(x0,x1+1): canvas[y][x]=BG
        h=len(seg);top=seg[0]+max(0,(h-9)//2)
        tw=text_w(txt);x=x0+max(0,(x1-x0+1-tw)//2)
        for c in txt:
            for gy,rowbits in enumerate(G[c]):
                if not rowbits: continue
                for gx,ch in enumerate(rowbits):
                    if ch=='#':
                        yy=top+gy
                        if yy in canvas and x+gx<W: canvas[yy][x+gx]=INK
            x+=glyph_w(c)+1
    for r,ts in rows.items():
        for y in range(8):
            line=canvas[r*8+y]
            for k,t in enumerate(ts):
                o=tile_off(t)
                for x in range(0,8,2):
                    d[o+y*4+x//2]=line[k*8+x]|(line[k*8+x+1]<<4)
    open(dst,'wb').write(d)
    if prev:
        P=[((v&31)<<3,((v>>5)&31)<<3,((v>>10)&31)<<3) for v in pal]
        im=Image.new('RGB',(W,len(ys)),(255,0,255));p=im.load()
        for i,y in enumerate(ys):
            for x in range(W): p[x,i]=P[canvas[y][x]]
        im.resize((W*10,len(ys)*10),Image.NEAREST).save(prev)
    return [(s[0],s[-1]) for s in out]

if __name__=='__main__': print(main(*sys.argv[1:]))
