"""Under Feathers. Standalone encounter and circulation test, local square at z=0."""
from yards import *
from common import *
from streets import *
from functools import partial
import art, heaven as h, stone, math, random
import numpy as np
from PIL import Image

g=Game('district2')
jobs={n:launch(n) for n in sites}
slab=partial(stone.slab,g)
rng=random.Random(41)
flags,brick,sand,wood,chalk,copper,tile,light,shade=[M('deep_'+k) for k in
    'flags brick sand wood chalk copper tile amber shade'.split()]
def materials():
    y,x=np.mgrid[:512,:512]
    grain=art.noise(512,913,.83)
    cloud=art.noise(512,914,1.9)
    for key,base,w,d in [('flags',(151,125,102),128,64),('brick',(144,83,61),64,32),
        ('sand',(204,165,118),128,64),('wood',(95,59,44),256,32),
        ('chalk',(211,216,208),0,0),('copper',(61,112,112),0,0),
        ('tile',(66,87,93),64,32),('shade',(40,37,39),0,0)]:
        joint=0
        if w:
            u=(x+(y//d%2)*w//2)%w
            joint=np.exp(-np.minimum(np.minimum(u,w-u),np.minimum(y%d,d-y%d))/1.45)
        a=32*(cloud-.5)+28*(grain-.5)-joint*39
        if key=='wood': a+=np.sin(y*2+cloud*22)*9
        pic=np.clip(np.array(base)+a[...,None],1,254).astype('uint8')
        lit('deep_'+key,None,picture=Image.fromarray(pic),normal=art.bumps(a/190,.85),rough=.83)
    glow('deep_amber',(1,.43,.11))
    lit('dark',(32,36,43),line=1)
    glow('white')
    glow('c_glass',(.8,.92,1),alpha=.12)
    art.materials()
    h.materials()
materials()
def block(x,y,z,X,Y,Z,m):
    assert X>x and Y>y and Z>z
    g.block((x,y,z),(X,Y,Z),m)
def stairs(a,b,w,z,Z):
    n=round(abs(Z-z)/16)
    assert abs(Z-z)==n*16 and math.dist(a,b)/n>=20
    for i in range(n):
        p,q=[tuple(x+(y-x)*t/n for x,y in zip(a,b)) for t in (i,i+1)]
        top=z+(Z-z)*(i+1)/n
        slab(line([p,q],w),top-38,top,wood)
def lamp(x,y,z):
    block(x-7,y-7,z,x+7,y+7,z+24,light)
    for t in (-4,24): block(x-10,y-10,z+t,x+10,y+10,z+t+4,copper)
    g.lamp((x,y,z+12),130,320,'255 149 68')

slab(upper,-110,212,chalk,brick)
slab(upper,212,224,chalk,sand)
slab(boundary.difference(boundary.buffer(-20,join_style=2)),224,268,sand)
# Cut continuous concentric treads where a game sits above or below street level.
remaining=lane
for n,(at,cut,*_) in sites.items():
    x,y,z=at
    yard=yards[n]
    pit=rect(x+cut[0],y+cut[1],x+cut[2],y+cut[3]) if n!='roulette' else Point(x,y).buffer(475,32)
    assert yard.contains(pit)
    slab(yard.difference(pit).difference(union(slots)),z-38,z,flags)
    remaining=remaining.difference(yard)
    for j in range(1,abs(z)//16):
        tread=yard.buffer(30*j,join_style=2).intersection(remaining)
        top=z-math.copysign(j*16,z)
        slab(tread,top-42,top,sand)
        remaining=remaining.difference(tread)
    fit.place(g,n,config(n),jobs[n])
# Hidden cellar from Low Alley to Bath Street. Both flights rise into actual floor cuts.

for slot in slots:
    assert lane.contains(slot)
slab(remaining.difference(union(slots)),-40,0,flags)
# Casino court is cut separately in the cellar pass below.


# Crypt. Landings are kept below the chalk foundations and the field fences.
stairs((-1470,-1700),(-1470,-1370),140,0,-240)
stairs((-1280,-310),(-1280,-640),140,0,-240)
tunnel=line([(-1470,-1370),(-1470,-1140),(-1280,-848),(-1280,-640)],140)
slab(tunnel,-272,-240,tile)
slab(tunnel.buffer(14,join_style=2).difference(tunnel).difference(union(slots)),-272,-116,brick)
slab(tunnel,-116,-108,wood)
for x,y in [(-1518,-1210),(-1234,-790)]: lamp(x,y,-179)
# Retaining walls have a dressed toe and carved wooden braces. Blank bays
# alternate with shuttered rooms. All details stay against the trench wall.
def panel(a,b,u,v,l,r,lo,hi,mat):
    dx,dy=b[0]-a[0],b[1]-a[1]
    L=math.hypot(dx,dy)
    def at(s,t): return (a[0]+(dx*s-dy*t)/L,a[1]+(dy*s+dx*t)/L)
    h.poly(g,[at(u,l),at(v,l),at(v,r),at(u,r)],lo,hi,mat,physics='none')
from shapely.geometry.polygon import orient
for mass in getattr(upper,'geoms',[upper]):
    for ring in [orient(mass).exterior,*orient(mass).interiors]:
        for a,b in zip(ring.coords,ring.coords[1:]):
            L=math.dist(a,b)
            if L<154: continue
            # Plain masonry beside the guard stairs, a window would stand in the steps.
            mid=Point((a[0]+b[0])/2,(a[1]+b[1])/2)
            if any(c.cut.distance(mid)<2 for c in climbs): continue
            panel(a,b,0,L,-9,3,182,201,wood)
            panel(a,b,0,L,-6,2,52,64,sand)
            count=max(1,int(L/221))
            for i in range(count):
                u=L*(i+.5)/count
                panel(a,b,u-71,u-57,-12,1,4,186,wood)
                if rng.random()<.24: continue
                panel(a,b,u-32,u+38,-5,2,84,163,shade)
                panel(a,b,u-39,u+45,-10,1,77,88,sand)
                if rng.random()<.34:
                    panel(a,b,u-25,u+31,-6,-5,93,155,light)
                for k in range(-23,34,17):
                    panel(a,b,u+k,u+k+4,-9,-4,86,164,wood)
                panel(a,b,u-34,u+40,-10,-3,120,125,wood)
# Access to the balconies and the high walk across the Silo.
exits=union([Point(p).buffer(90) for span in spans for p in (span[0],span[-1])])
slab(walk,202,224,wood)
rail=walk.difference(walk.buffer(-9,join_style=2)).difference(upper.buffer(26)).difference(exits)
slab(rail,224,256,wood)
slab(rail,256,260,copper)
# Connect the casino's north balcony and the dig bridge across the last gap.
# The third route, the attic, rises beside the theatre's western wall.
stairs((-1440,1734),(-1440,2060),112,0,224)
# Guard stairs. A barred door slides into the wall, only guards open it (district2.js).
doors=[]
for c in climbs:
    stairs(c.at(c.first),c.at(c.end),c.width,0,224)
    slab(c.part(c.door-12,c.door+12,-64,64),128,176,wood)
    slab(c.part(c.door-15,c.door+15,-64,64),176,182,copper)
    x,y=c.at(c.door-15)
    g.text('GUARDS',(x,y,152),(c.heading+180)%360,.33,'255 211 136 255')
    solid=lambda q,lo,hi,mat,physics: h.poly(g,list(q.exterior.coords)[:4],lo,hi,mat,physics=physics)
    old=len(g.b.kids)
    for i in range(9):
        side=-51+i*12.75
        solid(c.part(c.door-3,c.door+3,side-2.5,side+2.5),1,126,copper,'none')
    for z in (8,66,118): solid(c.part(c.door-5,c.door+5,-55,55),z,z+6,copper,'none')
    solid(c.part(c.door-3,c.door+3,-55,55),1,126,'materials/tools/toolsplayerclip.vmat','convex_single')
    parts=g.b.kids[old:]
    del g.b.kids[old:]
    at=(*c.at(c.door),63)
    g.brush(c.name,parts,at=at)
    doors.append(dict(name=c.name,at=at,to=(*c.at(c.door,c.width),63),way=(c.ux,c.uy)))
    # Curbs keep the walk on top from ending in the stairwell.
    curb=union([c.part(24,c.end-20,s*56,s*65) for s in (-1,1)]).difference(walk.buffer(40)).intersection(upper)
    slab(curb,224,256,wood)
    slab(curb,256,260,copper)
# Founder: cut limestone robe, hood, oxidised mask and suspended beacon.
cx,cy=-50,407
def turn(x,y,z,rings,mat,ratio=1,solid=False):
    h.lathe(g,(x,y,z),rings,mat,24,'default' if solid else 'none',squash=(1,ratio))
turn(cx,cy,0,[(158,108),(192,75),(192,18),(206,0)],tile,1,True)
turn(cx,cy,108,[(122,762),(164,730),(180,650),(118,466),(159,155),(152,0)],sand,.86,True)
for i in range(20):
    t=i*math.pi/10
    turn(cx+137*math.cos(t),cy+115*math.sin(t),112+i%2*3,[(3,482),(21,40),(21,0)],brick if i%4==0 else sand)
turn(cx,cy,851,[(22,331),(106,295),(146,207),(150,100),(129,0)],copper,.91)
turn(cx,cy-95,855,[(39,221),(90,189),(84,84),(47,29),(19,22)],sand,.79)
for dx in [-1,1]:
    turn(cx+dx*137,cy,584,[(29,252),(63,205),(60,80),(46,0)],tile)
    block(cx+dx*40-17,cy-159,983,cx+dx*40+17,cy-151,994,shade)
turn(cx,cy-158,941,[(10,63),(17,0)],brick,.85)
for z,r in [(818,175),(111,166),(559,126)]:
    h.torus(g,(cx,cy,z),r,9,(0,0,1),copper,40,6)
# Luminous sun compass silhouetted above the rooftops.
h.torus(g,(cx,cy+62,1030),246,17,(0,1,0),copper,52,8)
h.torus(g,(cx,cy+62,1030),218,4,(0,1,0),light,52,6)
for i in range(17):
    t=math.pi*i/16
    x=cx+246*math.cos(t)
    z=1030+246*math.sin(t)
    block(x-7,cy+50,z-8,x+7,cy+74,z+9,light)
# Three runs around the robe. Level platforms provide full turning clearance.
stairs((-346,106),(-346,586),128,0,240)
block(-410,586,212,-282,714,240,wood)
stairs((-282,650),(166,650),128,240,464)
block(166,586,436,294,714,464,wood)
stairs((230,586),(230,106),128,464,704)
block(155,-108,676,381,106,704,wood)
for x,y,z in [(-375,680,212),(267,677,436),(350,60,676)]:
    block(x-11,y-11,0,x+11,y+11,z,wood)
# The broken plank lets prisoners jump onto the drift beside the theatre.
slab(line([(-348,645),(-567,773)],65),224,241,wood)
# Safe hoist from the shoulder to a test landing at sanctuary elevation.
shaft=rect(207,-59,329,59)
slab(rect(164,-105,382,110).difference(shaft),1980,2000,sand)
for Z in (704,2000):
    for a in (-91,88):block(170,a,Z+122,368,a+9,Z+138,wood)
    for x in (170,365):
        for y in (-92,91):block(x-9,y-9,Z,x+9,y+9,Z+146,wood)
block(154,-104,2146,380,106,2161,copper)
block(382,-105,1980,636,620,2000,sand)
well=rect(380,620,1150,1160).difference(Point(792,869).buffer(176,24))
slab(well,1960,2000,chalk)
h.arc(g,176,204,0,360,2000,2012,copper,c=(792,869))
for x in (170,365):
    for y in (-92,91):block(x-6,y-6,704,x+6,y+6,1980,copper)
for z in (704,2000):
    g.text("E   /   HOIST",(267,87,z+72),270,.29,"255 216 145 255")
# Broken vanes form a climbing path. Each rise is 48, with room overhead.
rx,ry=1154,-1145
turn(rx,ry,0,[(12,2070),(50,220),(76,0)],wood)
for i in range(38):
    angle=math.radians(i*32+142)
    x,y=rx+186*math.cos(angle),ry+186*math.sin(angle)
    h.disc(g,(x,y),53,208+48*i,224+48*i,chalk,copper,12)
    slab(line([(rx,ry),(x,y)],24),196+i*48,208+i*48,wood)
slab(line([(x,y),(509,-30)],126).difference(rect(382,-105,636,620)).difference(Point(x,y).buffer(53,3)),1978,2000,sand)


# Broken bath rotundas and exposed bell houses, founded on intact drift.
for x,y,r,H in [(-3130,1450,162,274),(-2850,1700,122,198),(-3060,-1110,144,242),
                  (1270,2410,119,244),(2820,-1190,156,325),(-1060,2200,145,182),
                  (2690,1710,116,136),(-960,-2110,93,124)]:
    if not upper.contains(Point(x,y).buffer(r)): continue
    turn(x,y,224,[(r,H),(r*.95,H-15),(r*.95,0)],brick,1,True)
    for i in range(10):
        angle=i*math.pi/5
        ax,ay=x+math.cos(angle)*r*.94,y+math.sin(angle)*r*.94
        turn(ax,ay,224,[(9,H),(9,0)],sand)
    turn(x,y,224+H,[(10,r*.87),(r*.41,r*.76),(r*.76,r*.52),(r,r*.17),(r+8,0)],copper)
    turn(x,y,224+H,[(4,r+34),(14,r*.88),(21,r*.8)],wood)
# High roof lines mark the alleys, leaving gaps for team sight lines.
for x,y,w,d,z in [(-1170,800,320,320,178),(-2630,-1290,244,260,256),
    (1430,-1720,294,228,188),(1700,-1840,190,168,212),
    (1930,-1430,185,175,133),(-880,2240,272,214,297),
    (1610,2350,280,206,148),(-2800,1400,164,184,196),
    (-2100,-2020,234,160,205),(-940,-1070,218,264,178),
    (-1340,1200,260,180,154),(2360,-966,256,214,311)]:
    if not upper.contains(rect(x-w/2,y-d/2,x+w/2,y+d/2)):continue
    z+=224
    block(x-w/2,y-d/2,224,x+w/2,y+d/2,z,brick)
    for side in (-1,1):
        for dx in (-w*.27,0,w*.27):
            block(x+dx-17,y+side*d/2-3,z-104,x+dx+17,y+side*d/2+3,z-34,shade)
            block(x+dx-13,y+side*d/2-4,z-96,x+dx+13,y+side*d/2+4,z-42,light)
    for i in range(6):
        dy=(d/2+12)*(6-i)/6
        block(x-w/2-9,y-dy,z+14*i,x+w/2+9,y+dy,z+14*i+14,tile)
# Theatre proscenium. The columns stand outside the ink tools.
for x in (-325,745):
    block(x-26,2315,48,x+26,2370,563,wood)
    for z in (52,480,530):block(x-32,2310,z,x+32,2375,z+16,copper)
block(-360,2314,563,780,2370,596,wood)
# Signs face approaching groups from the edge of the street.
for word,x,y,z,yaw in [('BATHS',-1240,-46,0,0),('THEATRE',-78,1186,48,270),
                       ('THE DIG',1150,16,-16,180),('THE SILO',-215,-1096,-64,90)]:
    s=1 if yaw in (0,90) else -1
    for i in (-100,100):
        a,b=(x,y+i) if yaw%180==0 else (x+i,y)
        block(a-6,b-6,z,a+6,b+6,z+152,wood)
    dx,dy=(10,106) if yaw%180==0 else (106,10)
    block(x-dx-2,y-dy-2,z+111,x+dx+2,y+dy+2,z+154,tile)
    g.text(word,(x+(s*14 if dx==10 else 0),y+(s*14 if dy==10 else 0),z+133),
           yaw,.28,'255 211 136 255')
for x,y in [(-565,-330),(526,-465),(-590,329),(543,293),(-1180,1610),
            (860,-1660),(-1800,-990),(1460,2110),(-1920,1340)]:
    if not lane.contains(Point(x,y).buffer(60)) or any(c.intersects(Point(x,y).buffer(36)) for c in courts): continue
    block(x-9,y-9,0,x+9,y+9,118,wood)
    lamp(x,y,119)
# Winch housing, sunken sanctuary and a clear return ledge.
for x,y in [(605,50),(605,510),(1090,1082),(476,1084)]:
    g.model("d1_pier_168_15",(x,y,2000),0,1,probed=False)
# Leaded scoreboards sit on dedicated timber frames.
for x,y,z,bottom in [(-2220,1028,330,224),(210,2390,608,48),(2110,1260,314,-16)]:
    for dx in (-284,284):
        block(x+dx-11,y+4,bottom,x+dx+11,y+23,z-12,wood)
        block(x+dx-16,y,bottom,x+dx+16,y+28,bottom+29,copper)
    block(x-320,y-6,z-26,x+320,y+32,z-12,wood)
# Broken colonnade over the baths. Keep every pillar outside the betting floor.
for x in (-3170,-1320):
    for y in (-520,45,382,720,912):
        turn(x,y,0,[(36,359),(44,342),(25,316),(25,39),(42,19),(42,0)],sand,1,True)
    block(x-44,-562,359,x+44,956,387,brick)
    block(x-48,-567,387,x+48,960,399,copper)
# A deep band of vegetation at the exposed roof line.
for x,y in [(-2890,1255),(-973,1515),(1232,1875),(2380,1630),(2200,-941),
            (-2810,-822),(1090,-1750),(-2490,1320),(-690,2310),(-2875,-934)]:
    if not upper.contains(Point(x,y).buffer(50)): continue
    g.model('mer_cypress' if x%3 else 'mer_olive',(x,y,224),x%360,1.2,probed=False)
    for dx in (-34,35):art.plant(g,'fern',(x+dx,y,224),rng,(1.3,1.6))
for x,y in [(-450,-520),(420,-490),(-500,128),(466,166)]:
    if not any(q.contains(Point(x,y)) for q in courts):
        g.model("mer_urn",(x,y,0),0,.75,probed=False)
for x,y,z in [(-60,-140,302),(-2440,320,400),(2040,60,324),(90,1460,377),
              (-65,-1530,200),(-1500,-1480,258),(1530,-1230,249),(330,300,700)]:
    g.lamp((x,y,z),420,845,'255 187 117')
art.sky(g,(0,0),tint="211 210 195",haze="182 184 177")
g.b.probe((-3780,-3020,-380),(3690,3230,2410),192)
g.b.cubemap((430,-80,104),(-3750,-3010,-350),(3650,3210,2420),1)
T=[(-280+80*i,-395+76*j,4,90) for i in range(6) for j in range(5)]
CT=[(-1090+i*66,750+j*69,228,310) for i in range(3) for j in range(4)]
for i,(x,y,z,_) in enumerate(CT):
    if not upper.contains(Point(x,y).buffer(27)):
        CT[i]=(-1110+i%4*60,814+i//4*60,228,310)
        assert upper.contains(Point(CT[i][:2]).buffer(25)),CT[i]
put('maps/scripts/district2_names.json',json.dumps(sorted({name(g.E,g.E[i]) for i in g.b.kids if g.E[i]['t']=='CMapEntity'}-{''})))
g.finish(dict(starts=T,doors=doors),T,CT,moon=dict(brightness='1.42',color='255 212 164',skyintensity='.94'),sun=(41,136))
