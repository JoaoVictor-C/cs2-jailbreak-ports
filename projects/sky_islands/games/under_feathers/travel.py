"""Local CS2 smoke test after flight. Drop and ride the hoist in both directions."""
from pathlib import Path
import sys,re,time
sys.path.insert(0,str(Path(__file__).resolve().parents[4]/'tools'))
from cs2_console import Game
game=Game()
def place(x,y,z):
    game.send('sv_cheats 1; noclip 1')
    game.hear(.3)
    game.send(f'setpos_exact {x} {y} {z}')
    game.hear(.3)
    game.send('noclip 0')
    game.hear(.6)
def position():
    game.send('getpos_exact')
    p=re.findall(r'setpos_exact (\S+) (\S+) ([^;\s]+)',game.hear(.5))
    assert p,'no position'
    x,y,z=map(float,p[-1])
    return x,y,z
def check(floor):
    x,y,z=position()
    print(round(x),round(y),round(z),'expected',floor,flush=True)
    assert abs(z-floor)<10
def ride(target):
    game.send('+use')
    game.hear(.25)
    game.send('-use')
    start=time.monotonic()
    while time.monotonic()-start<35:
        game.hear(1)
        x,y,z=position()
        print(round(time.monotonic()-start,1),round(x),round(y),round(z),flush=True)
        if abs(x-target)<3 and abs(z-(64 if target==6554 else -1232))<5 and time.monotonic()-start>15:
            game.hear(1)
            return
    raise RuntimeError("ride did not release")
place(6992,1669,104)
game.hear(3)
check(-1936)
place(6458,800,-1224)
check(-1232)
ride(6554)
check(64)
ride(6468)
check(-1232)
