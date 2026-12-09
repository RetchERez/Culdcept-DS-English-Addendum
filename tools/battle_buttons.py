"""Battle Command-bar buttons (DAT 317, compressed 232x116 4bpp sheet at 0x415c):
領地 情報 終了 終了 中断 / 地図 設定 戻る ヘルプ  ->  Land Info End End Suspend / Map Setup Back Help.
The labels are redrawn in the sheet's own style (1px dark core, light outline) on the
button's stone texture. Writes build/dat/0317.bin (raw; build_rom compresses it).
usage: battle_buttons.py work_dir [preview.png]"""
import sys,os,struct;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import culdcomp,culddat,lzss3
SUB=0x415c;W,H=232,116;CW,CH=46,58
LABELS=['Land','Info','End','End','Suspend','Map','Setup','Back','Help']
CORE,HALO=14,15
F={  # 11 rows: 0-8 cap/ascender, 9-10 descender ('.' rows omitted at the bottom)
'L':["#...","#...","#...","#...","#...","#...","#...","#...","####"],
'I':["###",".#.",".#.",".#.",".#.",".#.",".#.",".#.","###"],
'E':["####","#...","#...","#...","###.","#...","#...","#...","####"],
'S':[".###","#...","#...","#...",".##.","...#","...#","...#","###."],
'M':["#...#","##.##","#.#.#","#.#.#","#...#","#...#","#...#","#...#","#...#"],
'B':["###.","#..#","#..#","#..#","###.","#..#","#..#","#..#","###."],
'H':["#..#","#..#","#..#","#..#","####","#..#","#..#","#..#","#..#"],
'a':["....","....","....",".##.","...#",".###","#..#","#..#",".###"],
'n':["....","....","....","###.","#..#","#..#","#..#","#..#","#..#"],
'd':["...#","...#","...#",".###","#..#","#..#","#..#","#..#",".###"],
'o':["....","....","....",".##.","#..#","#..#","#..#","#..#",".##."],
'f':["..##",".#..",".#..","###.",".#..",".#..",".#..",".#..",".#.."],
'u':["....","....","....","#..#","#..#","#..#","#..#","#..#",".###"],
's':["....","....","....",".###","#...",".##.","...#","...#","###."],
'p':["....","....","....","###.","#..#","#..#","#..#","#..#","###.","#...","#..."],
'e':["....","....","....",".##.","#..#","####","#...","#..#",".##."],
't':["....",".#..",".#..","###.",".#..",".#..",".#..",".#..","..##"],
'c':["....","....","....",".##.","#..#","#...","#...","#..#",".##."],
'k':["#...","#...","#...","#..#","#.#.","##..","##..","#.#.","#..#"],
'l':["#","#","#","#","#","#","#","#","#"],
}
def load(w):
    D=culdcomp.Decomp(open(f'{w}/dec/arm9_jp.bin','rb').read(),open(f'{w}/dec/itcm.bin','rb').read())
    A=open(f'{w}/x_eng/CULDCEPT.DAT','rb').read();o,s=culddat.entries(A)[317]
    e=culdcomp.decompress_entry(D,A[o:o+s]);sheet=culdcomp.decompress_entry(D,e[SUB:])
    assert len(sheet)==0x30+W*H//2 and struct.unpack_from('<HH',sheet,4)==(W,H)
    return D,e,sheet
def ink(label):
    pts=set();x=0
    for c in label:
        g=F[c]
        for y,row in enumerate(g):
            for dx,ch in enumerate(row):
                if ch=='#': pts.add((x+dx,y))
        x+=len(g[0])+1
    return pts,x-1
def draw(sheet):
    px=[];[px.extend((b&15,b>>4)) for b in sheet[0x30:]]
    G=lambda x,y:px[y*W+x]
    def S(x,y,v): px[y*W+x]=v
    X0,X1,Y0,Y1=5,41,9,23          # label box inside each cell (cell-relative)
    cells=[(46*(i%5),58*(i//5)) for i in range(9)]
    # stone fill: for each box pixel, the commonest non-text value at that spot over all cells
    textv={14,15,1}
    fill={}
    for dy in range(Y0,Y1+1):
        for dx in range(X0,X1+1):
            vs=[G(cx+dx,cy+dy) for cx,cy in cells if G(cx+dx,cy+dy) not in textv]
            fill[dx,dy]=max(set(vs),key=vs.count) if vs else 4
    for i,(cx,cy) in enumerate(cells):
        y0=Y0+(1 if i==8 else 0)    # keep the SELECT badge's bottom row
        for dy in range(y0,Y1+1):
            for dx in range(X0,X1+1): S(cx+dx,cy+dy,fill[dx,dy])
        pts,w=ink(LABELS[i]);assert w+2<=X1-X0+1,LABELS[i]
        ox=cx+X0+(X1-X0+1-w)//2;oy=cy+11
        halo={(x+a,y+b) for x,y in pts for a in(-1,0,1) for b in(-1,0,1)}-pts
        for x,y in halo: S(ox+x,oy+y,HALO)
        for x,y in pts: S(ox+x,oy+y,CORE)
    out=bytearray(sheet[:0x30])
    for k in range(0,len(px),2): out.append(px[k]|px[k+1]<<4)
    return bytes(out),px
def build(w):
    D,e,sheet=load(w);new,px=draw(sheet)
    z=lzss3.entry(new);assert lzss3.decompress(z)==new
    assert culdcomp.decompress_entry(D,z)==new
    return e[:SUB]+z,px,sheet   # the sheet is the last thing in entry 317
def preview(px,sheet,path):
    from PIL import Image
    rgb=[]
    for i in range(16):
        c=struct.unpack_from('<H',sheet,0x10+2*i)[0];rgb+=[(c&31)*8,(c>>5&31)*8,(c>>10&31)*8]
    im=Image.new('P',(W,H));im.putpalette(rgb+[0]*(768-48));im.putdata(px)
    im.convert('RGB').resize((W*3,H*3),Image.NEAREST).save(path)
if __name__=='__main__':
    w=sys.argv[1];new,px,sheet=build(w)
    os.makedirs(f'{w}/build/dat',exist_ok=True);open(f'{w}/build/dat/0317.bin','wb').write(new)
    print('battle buttons: entry 317 %d bytes'%len(new))
    if len(sys.argv)>2: preview(px,sheet,sys.argv[2])
