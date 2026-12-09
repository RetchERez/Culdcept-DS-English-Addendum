"""English text for the Rules panel (DAT entry 108, bottom screen tilemap).
usage: rules_panel.py in.bin out.bin [preview.png]"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, tilescreen as T
from PIL import Image,ImageDraw,ImageFont
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def textmask(s,size,bold=False):
    f=ImageFont.truetype(FB if bold else F,size)
    l,t,r,b=f.getbbox(s);im=Image.new('1',(r-l+2,b-t+2),0);d=ImageDraw.Draw(im);d.fontmode='1'
    d.text((-l,-t),s,font=f,fill=1);return np.array(im,bool)

def put(img,region,lines,fill,ink,shadow,size=10,bold=False,align='center',keep_x0=None,lh=None):
    x0,y0,x1,y1=region
    sub=img[y0:y1,x0:x1]
    m=np.isin(sub,[ink,shadow])|(sub==fill)
    sub[m]=fill
    masks=[textmask(s,size,bold) for s in lines]
    lh=lh or max(mk.shape[0] for mk in masks)
    tot=lh*len(lines);y=y0+(y1-y0-tot)//2
    for mk in masks:
        h,w=mk.shape
        x=x0+(x1-x0-w)//2 if align=='center' else x0
        for dy in range(h):
            for dx in range(w):
                if mk[dy,dx]:
                    if shadow is not None and 0<=x+dx+1<img.shape[1] and img[y+dy,x+dx+1]==fill: img[y+dy,x+dx+1]=shadow
        for dy in range(h):
            for dx in range(w):
                if mk[dy,dx]: img[y+dy,x+dx]=ink
        y+=lh

def main(src,dst,prev=None):
    d=open(src,'rb').read();img,pal,ent=T.render(d);img=img.copy()
    put(img,(24,9,59,18),['Rules'],7,1,5,size=9)
    put(img,(22,29,235,39),['Limit per Card Type'],7,1,5,size=9)
    put(img,(22,71,235,81),['Copies of the Same Card'],7,1,5,size=9)
    put(img,(22,113,235,123),['Limits for Specific Cards'],7,1,5,size=9)
    put(img,(188,135,230,158),['Touch to','scroll'],5,2,6,size=9,align='left',lh=11)
    nd,n,o=T.encode(d,img);open(dst,'wb').write(nd)
    print('tiles',n,'(orig',o,')')
    if prev: T.to_rgb(img,pal).resize((768,576),Image.NEAREST).save(prev)
if __name__=='__main__': main(*sys.argv[1:])
