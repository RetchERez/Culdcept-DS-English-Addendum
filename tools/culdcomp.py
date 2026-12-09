"""Run Culdcept DS's own decompressors from ARM9 under unicorn.
Needs dec/arm9_jp.bin (BLZ-decompressed ARM9) and dec/itcm.bin."""
import struct
from unicorn import *
from unicorn.arm_const import *
TABLE=0x2130550  # function pointer table (indexed by type, see probe)
class Decomp:
    def __init__(s,arm9,itcm):
        u=Uc(UC_ARCH_ARM,UC_MODE_ARM);s.u=u
        u.mem_map(0x1ff8000,0x8000);u.mem_write(0x1ff8000,itcm)
        u.mem_map(0x2000000,0x400000);u.mem_write(0x2000000,arm9)
        u.mem_map(0x3000000,0x1000000)  # scratch: src/dst
        u.mem_map(0x27e0000,0x20000)    # DTCM/stack
        s.arm9=arm9
    def run(s,func,data,outmax=0x800000,r2=None):
        u=s.u;SRC=0x3000000;DST=0x3800000;RET=0x27e0000
        u.mem_write(SRC,bytes(data)+b'\0'*16)
        u.mem_write(RET,b'\xfe\xff\xff\xea')  # b .
        u.reg_write(UC_ARM_REG_R0,SRC+1);u.reg_write(UC_ARM_REG_R1,DST)
        if r2 is not None:u.reg_write(UC_ARM_REG_R2,r2)
        u.reg_write(UC_ARM_REG_SP,0x27fff00);u.reg_write(UC_ARM_REG_LR,RET)
        u.emu_start(func,RET,timeout=20_000_000)
        n=u.reg_read(UC_ARM_REG_R0)
        return bytes(u.mem_read(DST,min(n,outmax))),n
    def table(s,i): return struct.unpack_from('<I',s.arm9,TABLE-0x2000000+4*i)[0]

DISPATCH=0x2089800  # decompress(r0=entry ptr incl. type byte, r1=dst) -> size
def decompress_entry(D,data):
    u=D.u;SRC=0x3000000;DST=0x3800000;RET=0x27e0000
    t=data[0]
    if t not in (0,3,4,5,7,8,9,12): return None
    u.mem_write(SRC,bytes(data)+b'\0'*16);u.mem_write(RET,b'\xfe\xff\xff\xea')
    u.reg_write(UC_ARM_REG_R0,SRC);u.reg_write(UC_ARM_REG_R1,DST)
    u.reg_write(UC_ARM_REG_SP,0x27fff00);u.reg_write(UC_ARM_REG_LR,RET)
    u.emu_start(DISPATCH,RET,timeout=60_000_000)
    n=u.reg_read(UC_ARM_REG_R0)
    return bytes(u.mem_read(DST,n))
