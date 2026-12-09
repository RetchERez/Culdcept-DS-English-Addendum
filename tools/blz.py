"""Nintendo BLZ (backward LZ) decompress for ARM9/overlays"""
import struct
def decompress(d, end=None):
    d=bytes(d) if end is None else bytes(d[:end])
    hdr_end_off,=struct.unpack_from('<I',d,len(d)-8)  # enc_len(24)|hdr_len(8)
    inc,=struct.unpack_from('<I',d,len(d)-4)
    hdr=hdr_end_off>>24; enc=hdr_end_off&0xffffff
    if inc==0 and enc==0: return d
    out=bytearray(d)+bytearray(inc)
    src=len(d)-hdr; dst=len(out); stop=len(d)-enc
    while src>stop:
        src-=1;flags=d[src]
        for _ in range(8):
            if src<=stop: break
            if flags&0x80:
                src-=2;v=d[src]|d[src+1]<<8
                n=(v>>12)+3;disp=(v&0xfff)+3
                for _ in range(n):
                    dst-=1;out[dst]=out[dst+disp]
            else:
                src-=1;dst-=1;out[dst]=d[src]
            flags=(flags<<1)&0xff
    return bytes(out)
