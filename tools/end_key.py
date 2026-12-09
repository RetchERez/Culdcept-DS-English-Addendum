"""Name-entry keyboard End key (DAT 91, 32x16 OBJ at byte 3456): 終了 -> End.
usage: end_key.py in.bin out.bin"""
import sys
G={'E':["####","#...","#...","###.","#...","#...","####"],
   'n':[None,None,"###.","#..#","#..#","#..#","#..#"],
   'd':["...#","...#",".###","#..#","#..#","#..#",".###"]}
BASE,INK,SH,BG=3456,4,7,1
def main(src,dst):
    d=bytearray(open(src,'rb').read())
    def o(x,y): return BASE+((y//8)*4+x//8)*32+(y%8)*4+(x%8)//2,4*(x&1)
    def gp(x,y): a,s=o(x,y);return d[a]>>s&15
    def sp(x,y,v): a,s=o(x,y);d[a]=(d[a]&~(15<<s))|(v<<s)
    for y in range(3,12):
        for x in range(3,26):
            if gp(x,y) in (INK,SH): sp(x,y,BG)
    x0=8;ink=set()
    for c in 'End':
        for dy,row in enumerate(G[c]):
            if row:
                for dx,ch in enumerate(row):
                    if ch=='#': ink.add((x0+dx,4+dy))
        x0+=len(G[c][-1])+1
    for x,y in ink: sp(x,y,INK)
    for x,y in ink:
        if (x+1,y) not in ink and gp(x+1,y)==BG: sp(x+1,y,SH)
    open(dst,'wb').write(d)
    for y in range(16): print(''.join('%x'%gp(x,y) for x in range(32)))
if __name__=='__main__': main(*sys.argv[1:])
