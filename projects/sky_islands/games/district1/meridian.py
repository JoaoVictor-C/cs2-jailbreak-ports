"""The south clock, garden observatory and sky. Coordinates are in Hammer units."""
import math
import random
from shapely.geometry import box
import art
import heaven as h
from common import M
from sanctuary import PAVE

BASALT = M("d1_basalt")
STONE = M("d1_travertine")
TRIM = M("d1_bronze")
CLOCK = (-4800,-5460,1680)


def strata(outline,top,deep,seed):
    # Short vertical breaks between ledges, with an off-centre keel.
    rng=random.Random(seed)
    cx,cy=[sum(p[i] for p in outline)/len(outline) for i in (0,1)]
    drift=rng.uniform(-.10,.10)*min(deep,720)
    edges=[rng.uniform(.87,1) for _ in outline]
    loops=[]
    for r,t in [(.99,.055),(.98,.16),(.80,.21),(.79,.35),(.69,.42),(.54,.71),(.27,.81),(.14,.94)]:
        pts=[]
        for (x,y),edge in zip(outline,edges):
            k=r*(1-(1-edge)*min(1,t*4))
            pts.append((cx+(x-cx)*k+drift*t,cy+(y-cy)*k,top-deep*t*rng.uniform(.968,1.032)))
        loops.append(pts)
    return loops,(cx+drift,cy,top-deep)


def island(g,outline,top,deep,seed):
    rings,tip=strata(outline,top,deep,seed)
    cap=[(*v,top) for v in outline]
    art.loft(g,(*tip[:2],top),[cap,*rings],tip,
             [STONE,STONE,BASALT,art.ROCK,BASALT,art.ROCK,BASALT,BASALT,art.ROCK,BASALT])


def moving(g,scene,kind,model,at,scale=1,yaw=0):
    import struct
    tag="meridian_"+str(len(scene))
    k=g.b.point(dict(classname="prop_dynamic",model=f"models/sky/mer_{model}.vmdl",
                     targetname=tag,solid=0,disableshadows=1,fademindist=-1,fademaxdist=0),
                at,(0,yaw,0))
    g.E[k]["a"]["scales"][1]=struct.pack("<3f",scale,scale,scale)
    scene.append([tag,kind,*at,yaw])


def waterfall(g,scene,x,y,z,seed):
    rng=random.Random(seed)
    # Separate ribbons break into slender threads before entering the cloud.
    for i in range(7):
        w=rng.uniform(7.2,8.8)
        offset=(i-3)*18
        lip=2.5 if i%3==0 else 0
        end=rng.randint(690,845)
        loops=[]
        for dx,dz,k in [(-28,0,1),(16,-4,1),(39,-35,.96),(64,-235,.74),(79,-end,.22)]:
            loops.append([(x+dx+u+lip,y+offset+v*w*k,z+dz+lip) for u,v in [(4,1),(-4,1),(-4,-1),(4,-1)]])
        art.loft(g,(x-28,y+offset,z+2),loops,(x+81,y+offset,z-end-24),
                 [art.WATER if i%3 else M("d1_foam")]*6)
    h.cloud(g,x+78,y,z-745,240,rng,balls=5)
    for i in range(3):
        moving(g,scene,"spray","down",(x+76,y+i*35-35,z-105),.62)
    # The mist uses the map's cloud material and drifts around the foot.
    for i in range(2):
        at=(x+60,y-60+120*i,z-685+i*55)
        start=len(g.b.kids)
        h.cloud(g,*at,105,rng,balls=3)
        parts=g.b.kids[start:]
        del g.b.kids[start:]
        tag="meridian_"+str(len(scene))
        g.brush(tag,parts,at=at,solid=False)
        scene.append([tag,"mist",*at,0])


def observatory(g,slab,rock):
    # Two chambers behind the garden retaining wall. Neither door shuts on an occupant.
    floor=box(2180,-922,2780,-456)
    slab(floor,-64,0,PAVE,BASALT)
    rock(list(floor.exterior.coords)[:-1],-65,620,164)
    def wall(x,y,X,Y,lo=0,hi=172,mat=STONE):
        g.block((x,y,lo),(X,Y,hi),mat)
    wall(2180,-922,2780,-900)
    wall(2180,-478,2780,-456)
    wall(2180,-900,2204,-820)
    wall(2180,-710,2204,-478)
    wall(2180,-820,2204,-710,126,172)
    wall(2460,-900,2484,-633)
    wall(2460,-527,2484,-478)
    wall(2460,-633,2484,-527,126,172)
    wall(2756,-900,2780,-478,0,44)
    wall(2756,-900,2780,-478,136,172)
    for y in (-892,-708,-516):
        wall(2756,y,2780,y+28,44,136)
    wall(2180,-927,2785,-451,172,191,TRIM)
    wall(2180,-922,2780,-456,191,207,STONE)
    # Recessed entrance. The same arch as the high cells is scaled to the garden.
    g.model("d1_high_dock",(2159,-765,0),0,.59,probed=False)
    g.text("XIII",(2143,-765,151),180,.19,"250 236 188 255","",48)
    for y in (-905,-474):
        g.model("d1_pier_168_15",(2152,y,0),0,1.02,probed=False)
    wall(2123,-931,2180,-448,171.5,182,STONE)
    wall(2119,-935,2180,-444,182,191,TRIM)
    for ya,yb in [(-905,-823),(-706,-474)]:
        wall(2166,ya,2180,yb,0,12,STONE)
        wall(2170,ya,2180,yb,115,120,TRIM)
    roof=box(2192,-908,2754,-470)
    slab(roof,207,216,art.GRASS,STONE)
    from sanctuary import grove
    grove(g,roof,216,157,41)
    for x,y,a,size in [(2270,-536,36,.86),(2630,-712,125,.66),(2690,-826,120,.95)]:
        g.model("mer_cypress",(x,y,216),a,size,probed=False)
    for y in (-876,-503):
        g.model("mer_lamp",(2132,y,171.5),180,.48,probed=False)
    # A dark frieze ties the chamber windows and interior lamps together.
    for x,X in [(2204,2460),(2484,2756)]:
        for y in (-900,-483):
            wall(x,y,X,y+5,133,144,TRIM)
            wall(x,y,X,y+5,0,13,TRIM)
    doors=[]
    for i,(x,y) in enumerate([(2192,-765),(2472,-580)]):
        tag="mer_seal_"+str(i)
        at=(x,y,63)
        g.brush(tag,[g.cube((x-10,y-52,0),(x+10,y+52,126),STONE)],at=at)
        doors.append([tag,*at])
    # Read the stones on the route from the west, then repeat the sequence at the wall.
    for x,y,z,n in [(668,-1262,-90,2),(935,-1255,-140,1),(1205,-1258,-130,3)]:
        for j in range(n):
            h.disc(g,(x,y+(j-(n-1)/2)*13),4,z+.1,z+1,h.SHINE,TRIM,12,physics="none")
    keys=[]
    for i,y in enumerate((-638,-583,-528)):
        wall(2174,y-20,2180,y+20,40,89,TRIM)
        for j in range(i+1):
            yy=y+11*(j-i/2)
            wall(2171,yy-2,2174,yy+2,54,76,h.SHINE)
        keys.append([2171,y,65])
    g.text("II   I   III",(1615,-1194,33),180,.18,"255 231 157 255","",56)
    wall(1616,-1240,1640,-1148,0,61,TRIM)
    # The inner lock asks for the hour missing from the broken face.
    for j,y in enumerate((-850,-775,-700)):
        wall(2454,y-24,2460,y+24,41,89,TRIM)
        g.text(("III","VI","IX")[j],(2453,y,66),180,.32,"252 228 161 255","",52)
        keys.append([2453,y,65])
    g.text("THE LOST HOUR",(2458,-774,114),180,.21,"255 241 209 255","",56)
    g.model("mer_dial",(2220,-595,95),0,.109,solid=False,probed=False)
    g.model("mer_seat",(2686,-642,0),0,probed=False)
    # Original wings span 591 units. Leave space below the ceiling and behind the plinth.
    h.disc(g,(2616,-833),54,.1,12,STONE,TRIM)
    g.model("hourglass",(2616,-833,12),90,.29,solid=False,probed=False)
    g.text("XIII",(2616,-898,108),90,.6,"255 240 184 255","",68)
    for x,y in [(2320,-687),(2600,-688)]:
        g.model("mer_lamp",(x,y,172),0,.46,probed=False)
        g.lamp((x,y,104),480,320,"255 210 143")
    return dict(doors=doors,keys=keys)


def build(g,slab,rock):
    scene=[]
    g.model("mer_dial",CLOCK,90,1.85,solid=False,probed=False)
    moving(g,scene,"orbit","orbit",CLOCK,1.85,90)
    moving(g,scene,"inner","orbit",CLOCK,1.24,90)
    moving(g,scene,"hand","hand",CLOCK,1.85,90)
    for i,at in enumerate([(-2630,-4060,350),(-6260,-3850,640),(3900,430,180)]):
        moving(g,scene,"drift","shelf",at,1.45+i*.49,42*i)
    for i in range(5):
        moving(g,scene,"swift","swift",(-4300+i*82,-670+i*46,950+i*22),.72+i*.06)
    for at in [(-4950,-270,500),(-5130,-334,570),(-1820,680,534),(1930,-950,338)]:
        moving(g,scene,"down","down",at,.87)
    # Hidden route and coastal garden.
    puzzle=observatory(g,slab,rock)
    waterfall(g,scene,2776,-708,-27,420)
    waterfall(g,scene,2110,1260,-6,421)
    for x,y,z,yaw in [(2772,-520,-30,0),(2772,-862,-30,0),(2190,908,8,0),
                      (2020,1640,11,68),(1820,-1414,-15,-80),(44,-1456,-24,-90)]:
        g.model("mer_roots",(x,y,z),yaw,probed=False)
        for j in (0,1):
            g.model("mer_shelf",(x+23+22*j,y-36+j*92,z-179-j*130),25+j*53,.23+.12*j,probed=False)
    # Raised, readable areas at the guard bridge and assembly courts.
    for x,y,z,r in [(-1760,-490,0,138),(-4800,1790,0,147),(-35,-963,0,153),(990,182,64,126)]:
        h.torus(g,(x,y,z+.2),r,1.45,(0,0,1),TRIM,48,6)
    for x,y,z in [(-2060,2690,192),(330,-450,192)]:
        h.torus(g,(x,y,z+.2),82,1.8,(0,0,1),TRIM,48,6)
    for x,y,z,angle in [(1980,-230,0,0),(1750,-480,0,18)]:
        g.model("mer_cypress",(x+90,y,z),angle,.92,probed=False)
    g.model("mer_olive",(2165,-1202,0),136,1.3,probed=False)
    g.model("mer_urn",(2098,-490,0),95,.72,probed=False)
    g.model("mer_seat",(2220,-1036,0),180,probed=False)
    for x in (-2010,-1740):
        for y in (275,775,1275):
            g.model("mer_lamp",(x,y,572),0,1.04,probed=False)
    for pos in [(-4340,440,135),(1940,-800,125),(-4800,1790,125),(-1840,670,326)]:
        g.lamp(pos,180,535,"255 219 171")
    for sound,file,reach,volume in [
        ("brook","anubis/anubis_waterfall_01",840,.27),
        ("finch","cbble/bird_snowfinch_02",1250,.29),
        ("swifts","anubis/anubis_bird_short_03",1680,.31),
        ("escapement","cbble/chain_gate_b_02",1800,.19)]:
        g.sound(sound,"ambient/"+file,reach,volume)
    return dict(scene=scene,puzzle=puzzle)
