"""Headless DeSmuME driver.
drive.py rom state_in|- state_out shot.png "cmds"
cmds: space-separated: wN (wait N frames), A/B/X/Y/L/R/START/SELECT/UP/DOWN/LEFT/RIGHT[:hold] (press), Tx,y (tap bottom screen)"""
import sys,os
from desmume.emulator import DeSmuME
from desmume.controls import keymask,Keys
K={'A':Keys.KEY_A,'B':Keys.KEY_B,'X':Keys.KEY_X,'Y':Keys.KEY_Y,'L':Keys.KEY_L,'R':Keys.KEY_R,'START':Keys.KEY_START,'SELECT':Keys.KEY_SELECT,'UP':Keys.KEY_UP,'DOWN':Keys.KEY_DOWN,'LEFT':Keys.KEY_LEFT,'RIGHT':Keys.KEY_RIGHT}
def run(rom,sin,sout,shot,cmds,e=None):
    if e is None:
        e=DeSmuME();e.open(rom)
        if os.environ.get('SAV'): e.backup.import_file(os.environ['SAV']);e.reset()
    if sin!='-': e.savestate.load_file(sin)
    unstick=os.environ.get('UNSTICK')   # test-only: clear the game's save-busy flag if DeSmuME never completes the card write
    cnt=[0]
    def step(n):
        for _ in range(n):
            e.cycle(with_joystick=False)
            if unstick:
                if e.memory.unsigned[0x21796d8]: cnt[0]+=1
                else: cnt[0]=0
                if cnt[0]>90: e.memory.write_byte(0x21796d8,0);cnt[0]=0
    for c in cmds.split():
        if c[0]=='w' and c[1:].isdigit(): step(int(c[1:]))
        elif c[0]=='T':
            x,y=map(int,c[1:].split(','));e.input.touch_set_pos(x,y);step(6);e.input.touch_release();step(10)
        else:
            k,_,hold=c.partition(':');hold=int(hold or 6)
            e.input.keypad_add_key(keymask(K[k]));step(hold);e.input.keypad_rm_key(keymask(K[k]));step(10)
    if sout!='-': e.savestate.save_file(sout)
    if shot!='-': e.screenshot().save(shot)
    return e
if __name__=='__main__': run(*sys.argv[1:6])
