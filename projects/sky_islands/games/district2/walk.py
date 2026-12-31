"""Local solo CS2 only. Exercise both directions without jumping."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'district1'))
from stairs_test import Game,walk
from streets import climbs
routes={
 'bath_walk':((-1860,1210,224),(-1860,955,224)),
 'dig_walk':((1020,380,224),(1410,380,224)),
 'stage_walk':((730,1150,224),(723,1480,224)),
 'north':((2110,1330,-16),(2110,976,-16)),
 'casino':((-635,-262,0),(-1360,-262,0)),
 'theatre':((80,752,0),(132,1320,48)),
 'dig':((555,-221,0),(1210,-279,-16)),
 'silo':((125,-650,0),(73,-1220,-64)),
 'founder1':((-346,42,0),(-346,650,240)),
 'founder2':((-346,650,240),(230,650,464)),
 'founder3':((230,650,464),(230,35,704)),
 'attic':((-1440,1670,0),(-1440,2110,224)),
 'outer_bridge':((845,-1380,224),(995,-1750,224)),
 'cryptS':((-1470,-1740,0),(-1470,-1300,-240)),
 'cryptN':((-1280,-268,0),(-1280,-703,-240)),
 'crypt':((-1470,-1140,-240),(-1280,-848,-240)),
}
# Test as a prisoner without a human guard on the server, then the doors open for everybody.
for c in climbs:
    routes[c.name]=((*c.at(-60),0),(*c.at(c.end+50),224))
if __name__=='__main__':
    game=Game()
    game.send("sv_cheats 1")
    failed=[]
    args=sys.argv[1:]
    if '--joined' in args:
        args.remove('--joined')
        routes={name:[(x+6200,y+800,z-1936) for x,y,z in pair] for name,pair in routes.items()}
        routes.update(court=((1620,760,64),(1620,250,64)),
                      south=((1620,250,64),(3040,250,64)),
                      east=((3040,250,64),(3040,800,64)),
                      guard=((5920,-120,-1712),(6320,-120,-1712)),
                      descent1=((4780,740,64),(4780,-480,-576)),
                      descent2=((4780,-480,-576),(6040,-480,-1280)),
                      descent3=((6040,-480,-1280),(6040,540,-1936)),
                      chapel=((3000,800,64),(3480,800,64)),
                      bridge=((3480,800,64),(6230,800,64)),
                      bypass=((6300,1050,64),(6720,1050,64)),
                      well=((6710,1080,64),(6710,1650,64)))
    for name in args or routes:
        a,b=routes[name]
        for src,dst in ((a,b),(b,a)):
            ok,pos=walk(game,src,dst)
            print(name,"OK" if ok else "FAIL",pos,flush=True)
            if not ok:failed.append(name)
    sys.exit(bool(failed))
