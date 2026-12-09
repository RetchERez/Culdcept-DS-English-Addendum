"""Entry 263 (gallery container) blobs 41-49: Japanese button plates -> English.
usage: gallery_buttons.py NESTDIR OUTDIR [PREVIEW]"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,culdimg,manualtype
from PIL import Image,ImageDraw,ImageFont,ImageFilter
B='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
LAB={41:[('Opening',17)],42:[('Story',17)],43:[('Ending',17)],44:[('Credits',17)],
     45:[('Fire',17),('Cards',12),('Complete',12)],46:[('Water',17),('Cards',12),('Complete',12)],
     47:[('Earth',17),('Cards',12),('Complete',12)],48:[('Wind',17),('Cards',12),('Complete',12)],
     49:[('All Cards',13),('Complete',17)]}
def clean_plate(ims):
    A=np.stack([np.array(i).astype(np.float32) for i in ims])
    lum=A.mean(3);H,W=lum.shape[1:]
    inner=np.zeros((H,W),bool);inner[10:H-10,10:W-10]=True
    ms=[]
    for L in lum:
        b=((L>150)&inner).astype(np.uint8)*255
        ms.append(np.array(Image.fromarray(b).filter(ImageFilter.MaxFilter(9)))>0)
    m=np.stack(ms);w=(~m).astype(np.float32)[...,None]
    c=w.sum(0);out=(A*w).sum(0)/np.maximum(c,1)
    hole=c[...,0]==0
    for y,x in zip(*np.nonzero(hole)):
        for dx in (24,-24,48,-48,36,-36,60,-60):
            xx=x+dx
            if 10<=xx<W-10 and not hole[y,xx]: out[y,x]=out[y,xx];break
    im=Image.fromarray(out.astype(np.uint8));med=np.array(im.filter(ImageFilter.MedianFilter(7))).astype(np.float32)
    dark=(out.mean(2)<med.mean(2)-22)&inner
    out[dark]=med[dark]
    return Image.fromarray(out.astype(np.uint8)),hole.sum()
def letter(plate,lines):
    im=plate.copy();dr=ImageDraw.Draw(im)
    fonts=[ImageFont.truetype(B,sz) for _,sz in lines]
    hs=[f.getbbox(t)[3]-f.getbbox(t)[1] for (t,_),f in zip(lines,fonts)]
    gap=6;tot=sum(hs)+gap*(len(lines)-1);y=48-tot//2-1
    for (t,_),f,h in zip(lines,fonts,hs):
        bb=f.getbbox(t);x=64-(bb[2]-bb[0])//2-bb[0];yy=y-bb[1]
        for dx,dy in ((1,1),(2,2),(1,2),(2,1)): dr.text((x+dx,yy+dy),t,font=f,fill=(16,14,8))
        dr.text((x,yy),t,font=f,fill=(252,252,244));y+=h+gap
    return im
def main(nd,od,prev=None):
    src={k:open(f'{nd}/0263_{k:02d}.bin','rb').read() for k in LAB}
    ims=[culdimg.render(src[k]) for k in LAB]
    plate,holes=clean_plate(ims);print('uncovered px',holes)
    os.makedirs(od,exist_ok=True);outs=[]
    for k in LAB:
        im=letter(plate,LAB[k]);outs.append(im)
        open(f'{od}/0263_{k:02d}.bin','wb').write(manualtype.encode_bottom(im,src[k]))
    if prev:
        S=Image.new('RGB',(132*5,100*2),(30,30,30))
        for i,im in enumerate(outs): S.paste(culdimg.render(open(f'{od}/0263_{list(LAB)[i]:02d}.bin','rb').read()),((i%5)*132,(i//5)*100))
        S.paste(plate,(4*132,100));S.resize((S.width*2,S.height*2),Image.NEAREST).save(prev)
if __name__=='__main__': main(*sys.argv[1:])
