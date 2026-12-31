"""Check both seals and chamber entrances with a solo player after the jails land."""
from stairs_test import Game
import re


def use(game,x,y):
    game.send("noclip 1")
    game.send(f"setpos_exact {x} {y} 5; setang_exact 0 0 0")
    game.hear(.22)
    game.send("noclip 0")
    game.hear(.42)
    game.send("+use")
    game.hear(.18)
    game.send("-use")
    game.hear(.28)


def passage(game,x,y,opened):
    # Let the moving panel clear its jamb. Walk through from a standing start.
    game.hear(1)
    game.send("noclip 1")
    game.send(f"setpos_exact {x-74} {y} 6; setang_exact 0 0 0")
    game.hear(.23)
    game.send("noclip 0")
    game.hear(.52)
    try:
        game.send("+forward")
        game.hear(.86)
    finally:
        game.send("-forward")
    game.send("getpos_exact")
    result=re.findall(r"setpos_exact (\S+) (\S+) ([^;\s]+)",game.hear(.35))
    a,b,z=map(float,result[-1])
    print(x, "open" if opened else "closed", round(a),round(b),round(z),flush=True)
    assert abs(z)<6 and abs(b-y)<10
    assert a>x+30 if opened else x-46<a<x


if __name__=="__main__":
    g=Game()
    g.send("sv_cheats 1")
    passage(g,2192,-765,False)
    for y in (-583,-638,-528):
        use(g,2102,y)
    passage(g,2192,-765,True)
    passage(g,2472,-580,False)
    use(g,2388,-775)
    passage(g,2472,-580,True)
    print("Both seals passed")
