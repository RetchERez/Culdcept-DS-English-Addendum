"""List/extract NDS filesystem: ndsfs.py rom.nds [outdir]"""
import sys,struct,os
def u32(d,o): return struct.unpack_from('<I',d,o)[0]
def parse(d):
    h={k:u32(d,o) for k,o in dict(arm9_off=0x20,arm9_ram=0x28,arm9_size=0x2c,arm7_off=0x30,arm7_size=0x3c,fnt_off=0x40,fnt_size=0x44,fat_off=0x48,fat_size=0x4c,ov9_off=0x50,ov9_size=0x54,ov7_off=0x58,ov7_size=0x5c,icon=0x68,used=0x80).items()}
    fat=[(u32(d,h['fat_off']+8*i),u32(d,h['fat_off']+8*i+4)) for i in range(h['fat_size']//8)]
    names={}
    fnt=h['fnt_off']
    def walk(did,path):
        e=fnt+8*(did&0xfff);sub=fnt+u32(d,e);fid=struct.unpack_from('<H',d,e+4)[0]
        while True:
            t=d[sub];sub+=1
            if t==0:break
            n=d[sub:sub+(t&0x7f)].decode('ascii','replace');sub+=t&0x7f
            if t&0x80:
                c=struct.unpack_from('<H',d,sub)[0];sub+=2;walk(c,path+n+'/')
            else: names[fid]=path+n;fid+=1
    walk(0xf000,'')
    return h,fat,names
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read();h,fat,names=parse(d)
    print({k:hex(v) for k,v in h.items()})
    for i,(s,e) in enumerate(fat): print(i,hex(s),hex(e),e-s,names.get(i,'(overlay)'))
    if len(sys.argv)>2:
        o=sys.argv[2];os.makedirs(o,exist_ok=True)
        open(o+'/arm9.bin','wb').write(d[h['arm9_off']:h['arm9_off']+h['arm9_size']])
        open(o+'/arm7.bin','wb').write(d[h['arm7_off']:h['arm7_off']+h['arm7_size']])
        open(o+'/y9.bin','wb').write(d[h['ov9_off']:h['ov9_off']+h['ov9_size']])
        for i,(s,e) in enumerate(fat):
            n=names.get(i,'overlay/overlay_%04d.bin'%i);os.makedirs(os.path.dirname(o+'/'+n) or o,exist_ok=True)
            open(o+'/'+n,'wb').write(d[s:e])
