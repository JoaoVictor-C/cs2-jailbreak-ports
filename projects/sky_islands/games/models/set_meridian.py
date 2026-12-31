"""District 1. The broken dial looks along +X. Moving parts pivot about the arbor."""
import math
from kit import model, star

def piece(name,budget=3000):
    return model("mer_"+name,"meridian",budget=budget)

def arc(k,r,width,depth,a,b,mat,x=0):
    loops=[]
    for i in range(1+max(3,math.ceil((b-a)/6))):
        t=math.radians(a+(b-a)*i/max(3,math.ceil((b-a)/6)))
        loops.append([(x+dx,q*math.cos(t),q*math.sin(t)) for dx,q in
                      [(-depth,r-width),(depth,r-width),(depth,r+width),(-depth,r+width)]])
    k.loft(loops,mat)

@piece("dial",6500)
def dial(k):
    for a,b in [(-68,28),(34,142),(157,237)]:
        arc(k,515,51,27,a,b,"night")
        arc(k,567,9,34,a-.3,b+.3,"marble")
        arc(k,462,7,30,a-.4,b+.4,"gold")
    for i in range(60):
        t=i*6
        if 28<t<34 or 142<t<157 or 237<t<292: continue
        big=i%5==0
        r=516 if big else 489
        k.box((29,r*math.cos(math.radians(t)),r*math.sin(math.radians(t))),
              (10,74 if big else 24,14 if big else 6),"gold" if big else "cloud",turn=(t,0,0))
    for a,b,r in [(239,246,529),(255,261,571),(275,288,523),(145,151,595)]:
        arc(k,r,28,21,a,b,"marble")
    for t in (0,90,180):
        a=math.radians(t)
        k.box((-18,239*math.cos(a),239*math.sin(a)),(27,454,21),"stone",turn=(t,0,0))
    k.cyl((-50,0,0),72,120,"gold",32,turn=(0,90,0))

@piece("orbit")
def orbit(k):
    k.ring((0,0,0),392,12,"marble",n=64,m=6,turn=(0,90,0))
    for y in (-392,392):
        k.ball((0,y,0),36,"gold",n=12,rows=6)
    for z in (-392,392):
        k.ball((0,0,z),24,"glow:ice",n=12,rows=6)

@piece("hand")
def hand(k):
    k.plate([(-90,0),(-65,-20),(235,-9),(285,-24),(338,0),(285,24),(235,9),(-65,20)],
            18,"gold",at=(91,0,0),turn=(0,-90,0))
    k.ball((83,0,0),34,"glow:warm",n=16,rows=8)

@piece("shelf")
def shelf(k):
    rng=k.R
    rim=[rng.uniform(.75,1.18) for i in range(13)]
    k.loft([[(r*u*math.cos(i*math.tau/13),r*u*.74*math.sin(i*math.tau/13),z+rng.uniform(-6,6))
             for i,u in enumerate(rim)] for r,z in [(16,-160),(66,-115),(70,-81),(117,-66),(135,-18),(109,0)]],"ash")
    k.lathe([(111,-15),(107,3),(76,11)],"moss",12,squash=.7)
    for x,y,h in [(-38,7,110),(22,-11,69)]:
        k.lathe([(12,0),(18,h*.3),(13,h*.75),(1,h)],"moss",8,at=(x,y,0))

@piece("swift")
def swift(k):
    k.ball((0,0,0),6,"ink",n=10,rows=6,size=(2.5,.78,.78))
    k.ball((10,0,1),4,"cream",n=8,rows=5)
    for s in (-1,1):
        k.loft([[(x+u,s*y,z+v) for u,v in [(-w,0),(0,-d),(w,0),(0,d)]]
                for x,y,z,w,d in [(0,2,1,8,2),(4,22,9,8,1.7),(-4,39,10,5,1),(-21,55,5,.6,.4)]],"ink")
        k.tube([(-10,0,0),(-25,8*s,1)],[3,.6],"ink",6)

@piece("down")
def down(k):
    k.feather((0,0,0),24,7,mat="cloud",fine=1)

@piece("roots")
def roots(k):
    for i in range(6):
        y=17*i-43+k.R.uniform(-1,1)
        h=k.R.uniform(106,280)
        path=[(-38,y,0),(3,y,-26),(14,y+8,-h*.45),(10,y-7,-h*.78),(21,y,-h)]
        k.tube(path,[6,5,3,1.7,.3],"bark",6)
        for j in range(1,4):
            k.ball(path[j],7,"moss",n=6,rows=4,size=(1,1.5,2.6))

@piece("olive")
def olive(k):
    k.tube([(0,0,-6),(5,1,36),(-4,2,73),(0,4,104)],[15,10,9,5],"bark",9)
    for i in range(8):
        a=i*2.4
        r=66 if i<5 else 33
        x,y,z=r*math.cos(a),r*math.sin(a),112+7*i
        k.tube([(-2,1,67),(x*.6,y*.6,z-30),(x,y,z)],[7,4,1],"bark",6)
        for j in range(3):
            k.ball((x+k.R.uniform(-19,19),y+k.R.uniform(-19,19),z+j*12),32,
                   "leaf" if j==2 else "moss",n=8,rows=5,size=(1.27,1,.71+j*.023),turn=(0,0,i*13+j*31))

@piece("cypress")
def cypress(k):
    k.cyl((0,0,-3),7,82,"bark",9)
    for i in range(9):
        t=i*2.4
        k.ball((9*math.cos(t),9*math.sin(t),63+i*19),27-i*1.85,
               "moss" if i%3 else "leaf",n=9,rows=6,size=(1,1,2.6))

@piece("seat")
def seat(k):
    for y in (-37,37):
        k.box((0,y,8),(21,13,16),"stone",2)
    k.box((0,0,18),(27,112,8),"marble",2)
    k.hull_box((0,0,11),(26,110,22))

@piece("urn")
def urn(k):
    k.lathe([(20,0),(20,5),(13,8),(14,14),(25,28),(28,42),(30,44),(30,48),(24,48),(23,42)],"marble",20)
    k.ring((0,0,40),28,1.6,"night",20,6)
    for i in range(11):
        a=i*2.4
        k.tube([(0,0,43),(13*math.cos(a),13*math.sin(a),65),(33*math.cos(a),33*math.sin(a),52+i)],
               [2,6,.3],"moss" if i%2 else "leaf",6)
    k.hull_cyl((0,0,0),20,46,r2=29)

@piece("lamp")
def lamp(k):
    k.cyl((0,0,-64),1.4,64,"ash",8)
    k.lathe([(1,-115),(12,-97),(12,-73),(3,-63)],"night",8)
    k.lathe([(8,-99),(14,-91),(13,-75),(9,-71)],"glow:warm",8)
    for z in (-95,-73):
        k.ring((0,0,z),12,2,"gold",12,6)

@piece("basin")
def basin(k):
    k.lathe([(65,0),(65,8),(46,14),(26,32),(24,59),(32,68),(77,85),(81,92),(75,96),(62,86),(9,86)],"marble",32)
    k.ring((0,0,78),58,4,"night",32,6)
    k.cyl((0,0,89),66,4,"ice",32)
    for i in range(8):
        a=i*math.pi/4
        k.tube([(r*math.cos(a),r*math.sin(a),z) for r,z in [(0,90),(24,124),(54,120),(86,90),(108,0)]],
               [3,2,1.6,2.6,4],"ice",6)
    k.hull_cyl((0,0,0),58,94,12,r2=79)

@piece("rail",4000)
def rail(k):
    for z,thick in [(4,4),(39,4)]:
        k.loft([[(r*math.cos(i*math.pi/60),r*math.sin(i*math.pi/60),z+dz)
                 for r,dz in [(139,-thick),(157,-thick),(157,thick),(139,thick)]]
                for i in range(-12,13)],"marble")
    for i in range(-5,6):
        a=i*.12
        k.lathe([(6,8),(5,12),(3,19),(6,27),(4,35)],"stone",8,at=(148*math.cos(a),148*math.sin(a),0))
    for i in (-1,0,1):
        a=i*math.pi/7.5
        k.hull_box((145*math.cos(a),145*math.sin(a),21),(18,61,42),turn=(0,0,i*24))
