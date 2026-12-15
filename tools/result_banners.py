"""English lettering for the in-match announcement banners (CULDCEPT.DAT 539, 555, 557, 558).
Each entry is an animation scene whose last texture is a 160x55, 256-colour banner
(16-byte record: u32 offset from the record | 0x80000000 on the last, u16 w, u16 h, bpp, 0x0f, u16 colours, u16 type).
The Japanese lettering is inpainted out of the stone panel and English is drawn in its place,
using only the banner's own palette, so the entry size and layout do not change.
Entries 556 (Sudden Death start, 208x32) and 559 (rounds-left atlas, 240x64) are 8-bit alpha
textures with a 32-colour ramp: index 2 is the white core, 14..3 the glow fading outwards, 1 is empty
(the alpha bits follow the index). 559 is drawn as [word] digit [word]; the digits are kept (see final_round).
usage: result_banners.py work_dir [preview.png]"""
import sys,os,struct
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
F='/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
TEXT={539:'OUT OF MAGIC',555:'GOAL REACHED',557:'SUDDEN DEATH',558:'FINISH'}
BOX=(7,14,153,41)     # stone panel inside the gold frame
def find(d):
    p=d.find(b'RLOC');q=p+8
    while not(d[q+8]==8 and d[q+9]==0x0f and 0<struct.unpack_from('<H',d,q+4)[0]<=512): q+=4
    while not struct.unpack_from('<I',d,q)[0]&0x80000000: q+=16
    a,w,h=struct.unpack_from('<IHH',d,q);pc=struct.unpack_from('<H',d,q+10)[0]
    assert (w,h,pc)==(160,55,256),(w,h,pc)
    return q+(a&0x7fffffff)
def banner(d,text):
    o=find(d);pal=struct.unpack_from('<256H',d,o)
    P=np.array([((c&31)<<3,(c>>5&31)<<3,(c>>10&31)<<3) for c in pal],np.uint8)
    idx=np.frombuffer(d[o+512:o+512+8800],np.uint8).reshape(55,160).copy();rgb=P[idx]
    x0,y0,x1,y1=BOX;lum=rgb.astype(int).sum(2)
    inner=np.zeros((55,160),bool);inner[y0:y1,x0:x1]=True
    stone=np.median(lum[inner]);m=(inner&((lum>stone+110)|(lum<stone-70))).astype(np.uint8)
    m=cv2.dilate(m,np.ones((3,3),np.uint8),iterations=2)&inner.astype(np.uint8)
    bg=cv2.inpaint(rgb[:,:,::-1].copy(),m,3,cv2.INPAINT_TELEA)[:,:,::-1].astype(np.float32)
    rs=np.random.RandomState(len(text));bg[m>0]+=rs.normal(0,5,(int(m.sum()),1))
    # fit the text: largest size that leaves a margin in the panel
    for size in range(21,10,-1):
        f=ImageFont.truetype(F,size*4);l,t,r,b=f.getbbox(text)
        sp=4*2   # letter spacing at 4x
        wtot=sum(f.getlength(c) for c in text)+sp*(len(text)-1)
        if wtot/4<=x1-x0-10 and (b-t)/4<=y1-y0-9: break
    big=Image.new('L',(640,220),0);dr=ImageDraw.Draw(big)
    x=(x0+x1)*2-wtot/2;y=(y0+y1)*2-(t+b)/2
    for c in text: dr.text((x,y),c,font=f,fill=255);x+=f.getlength(c)+sp
    a=np.asarray(big.resize((160,55),Image.LANCZOS),np.float32)/255
    sh=np.zeros_like(a);sh[1:,1:]=a[:-1,:-1]
    sh=np.maximum(sh,cv2.GaussianBlur(a,(0,0),1.0)*0.9)
    yy=np.linspace(0,1,55)[:,None,None]
    ys=np.where(a.max(1)>0.3)[0];g=np.clip((np.arange(55)-ys[0])/max(1,ys[-1]-ys[0]),0,1)[:,None,None]
    ink=np.array([248,248,248],np.float32)*(1-g)+np.array([176,180,196],np.float32)*g
    out=bg*(1-0.8*sh[...,None])
    out=out*(1-a[...,None])+ink*a[...,None]
    out=np.where(inner[...,None],out,rgb.astype(np.float32))
    # nearest palette colour (only inside the panel)
    Pf=P.astype(np.float32);flat=out[inner];dist=((flat[:,None,:]-Pf[None])**2).sum(2);idx[inner]=dist.argmin(1)
    nd=bytearray(d);nd[o+512:o+512+8800]=idx.tobytes()
    return bytes(nd),Image.fromarray(P[idx])
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
RAMP=[14,13,12,11,10,9,8,7,6,3,4,5]
def glow_text(d,o,w,h,items):
    """items: (x0,x1,y0,y1,text) boxes of the core lettering; alpha per index is learned from the texture"""
    a=np.frombuffer(d[o+64:o+64+w*h],np.uint8).reshape(h,w).copy()
    amap={}
    for v in np.unique(a): amap.setdefault(int(v)&31,int(v)>>5)
    for i in range(32): amap.setdefault(i,0)
    core=np.zeros((h,w),np.uint8);clear=np.zeros((h,w),bool)
    sizes={}
    for x0,x1,y0,y1,text,*like in items:
        band=slice(0,32) if y1<32 else slice(32,64)      # one row of lettering per 32-pixel band
        clear[band, max(0,x0-9):min(w,x1+10)]=True
        if like:      # same type size as an earlier item, left-aligned at x0 on that item's baseline
            f=ImageFont.truetype(FB,sizes[like[0]]*4);l,t,r,b=f.getbbox(like[0]);l2,_,r2,_=f.getbbox(text)
            big=Image.new('L',(w*4,h*4),0)
            ImageDraw.Draw(big).text((x0*4-l2,(y0+y1+1)*2-(t+b)/2),text,font=f,fill=255)
            assert x0+(r2-l2)/4+9<=w
        else:
            for size in range(40,6,-1):
                f=ImageFont.truetype(FB,size*4);l,t,r,b=f.getbbox(text)
                if (r-l)/4<=x1-x0+1 and (b-t)/4<=y1-y0+1: break
            sizes[text]=size
            big=Image.new('L',(w*4,h*4),0)
            ImageDraw.Draw(big).text(((x0+x1+1)*2-(l+r)/2,(y0+y1+1)*2-(t+b)/2),text,font=f,fill=255)
        core|=(np.asarray(big.resize((w,h),Image.LANCZOS))>110).astype(np.uint8)
    dist=cv2.distanceTransform(1-core,cv2.DIST_L2,5)
    idx=np.ones((h,w),np.uint8)
    for k,v in enumerate(RAMP): idx[(dist>k*0.75)&(dist<=(k+1)*0.75)]=v
    idx[core>0]=2
    new=np.vectorize(lambda i:i|(amap[i]<<5))(idx).astype(np.uint8)
    a[clear]=new[clear]
    nd=bytearray(d);nd[o+64:o+64+w*h]=a.tobytes()
    pal=struct.unpack_from('<32H',d,o);P=np.array([((c&31)<<3,(c>>5&31)<<3,(c>>10&31)<<3) for c in pal],np.float32)
    al=(a>>5)[...,None]/7.0;im=(P[a&31]*al+np.array([20,30,70],np.float32)*(1-al)).astype(np.uint8)
    return bytes(nd),Image.fromarray(im)
GLOW={556:(0x418,208,32,[(8,193,5,26,'SUDDEN DEATH!')]),
      559:(0x15a8,240,64,[(8,56,8,24,'FINAL'),(70,112,8,24,'LAST'),(149,233,8,24,'ROUNDS'),(149,233,40,56,'ROUND','ROUNDS')])}
def final_round(d):
    """559: give the last-round banner its own word. The countdown is drawn as [LAST][digit][ROUNDS]
    (node S_Lastxround_0) and the last round as [FINAL][ROUNDS] (node S_Lastxround_5), both using the
    same right-hand piece. Here the digit cells move 28 px left (the unused "1" goes), which frees
    x 144..240 of the lower band for a second piece, and node _5's right quad is pointed at it.
    Mesh records are (vertex index, u*4, v*16) u16 triples after a 0xfffc strip marker."""
    d=bytearray(d);o=0x15a8+64;W,H,SH=240,64,28
    a=np.frombuffer(bytes(d[o:o+W*H]),np.uint8).reshape(H,W).copy();empty=a[40,0]
    row=a[32:64].copy();a[32:64]=empty;a[32:64,30-SH:162-SH]=row[:,30:162];d[o:o+W*H]=a.tobytes()
    def recs(p,n): return [(p+6*k,)+struct.unpack_from('<3H',d,p+6*k) for k in range(n)]
    names=[m for m in range(0,0x15a8) if d[m:m+13]==b'S_Lastxround_']
    node={chr(d[m+13]):m for m in names}
    for k,u0 in zip('1234',(0x78,0xf4,0x176,0x1f3)):          # digit cells 5,4,3,2
        p=d.index(b'\x01\x40\xfc\xff',node[k])+4;r=recs(p,4)
        assert [x[2] for x in r]==[u0,u0+0x90,u0,u0+0x90],(k,r)
        for q,i,u,v in r: struct.pack_into('<H',d,q+2,u-SH*4)
    p=d.index(b'\x02\x40\xfc\xff',node['5'])+4;r=recs(p,4);assert [x[2] for x in r]==[0,0xfe,0,0xfe]
    p+=24;assert d[p:p+2]==b'\xfc\xff';r=recs(p+2,4)
    assert [x[1:] for x in r]==[(3,0x240,0),(5,0x3c0,0),(2,0x240,0x200),(4,0x3c0,0x200)],r
    for q,i,u,v in r: struct.pack_into('<H',d,q+4,v+0x200)    # lower band
    # FINAL ROUND is one letter shorter than the quad pair: recentre node _5 (16 units per pixel)
    f=ImageFont.truetype(FB,40);shift=round((f.getlength('ROUNDS')-f.getlength('ROUND'))/f.getlength('ROUNDS')*85/2)*16
    v=d.index(b'\x29\x04\x25\x00\x00\x00\x06\x00',node['5'])+8
    xs=[struct.unpack_from('<h',d,v+12*k)[0] for k in range(6)];assert xs==[-1280,-1280,-256,-256,1280,1280],xs
    for k,x in enumerate(xs): struct.pack_into('<h',d,v+12*k,x+shift)
    return bytes(d)
def main(w,prev=None):
    ims=[]
    for n,t in TEXT.items():
        d=open(f'{w}/dat_eng/{n:04d}.bin','rb').read();nd,im=banner(d,t);assert len(nd)==len(d)
        open(f'{w}/build/dat/{n:04d}.bin','wb').write(nd);ims.append(im)
    for n,(o,tw,th,items) in GLOW.items():
        d=open(f'{w}/dat_eng/{n:04d}.bin','rb').read()
        if n==559: d=final_round(d)
        nd,im=glow_text(d,o,tw,th,items);assert len(nd)==len(d)
        open(f'{w}/build/dat/{n:04d}.bin','wb').write(nd);ims.append(im)
    print('result banners:',', '.join('%d "%s"'%kv for kv in TEXT.items()))
    if prev:
        C=Image.new('RGB',(240,sum(i.height for i in ims)));y=0
        for im in ims: C.paste(im,(0,y));y+=im.height
        C.resize((C.width*3,C.height*3),Image.NEAREST).save(prev)
if __name__=='__main__': main(*sys.argv[1:])
