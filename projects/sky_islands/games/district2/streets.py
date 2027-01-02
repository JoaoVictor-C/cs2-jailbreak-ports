from shapely.geometry import Polygon, Point, LineString, box as rect
from shapely.ops import unary_union as union
import math

def line(points,width):
    return LineString(points).buffer(width/2,cap_style=2,join_style=3)

# Carve the lower city out of a continuous upper crust.
boundary=Polygon([(-3500,-960),(-3170,-1710),(-2020,-2350),(-720,-2790),
    (820,-2720),(2140,-2060),(3280,-1020),(3420,1660),(2620,1890),
    (1160,2940),(-625,2950),(-2030,2300),(-3410,1490)])
square=Polygon([(-969,-385),(-545,-824),(500,-844),(981,-410),
    (946,540),(394,978),(-481,874),(-976,410)])
yards={'casino':rect(-3220,-688,-1180,1170),'gartic':rect(-650,1130,1100,2660),
       'maze':rect(1060,-730,3160,1500),'roulette':Point(-40,-1780).buffer(824,quad_segs=8)}
streets=[
    [(-1400,-255),(-857,-266),(-310,-86)],[(222,543),(60,968),(176,1330)],
    [(540,-170),(920,-230),(1360,-310)],[(64,-470),(132,-902),(-28,-1190)]]
alleys=[[(-2320,1000),(-2050,1560),(-1370,1790),(-440,1670)],
    [(940,2060),(1430,1920),(1910,1330)],[(2160,-580),(1850,-1190),(610,-1690)],
    [(-640,-1930),(-1400,-1820),(-2370,-1170),(-2460,-535)]]
# Stairs for the guards, cut into the crust at the two southern corners of the square.
# foot on the wall of the square, direction uphill, door behind the wall, first step
class Climb:
    width,door,first,steps,run=112,34,64,14,22
    def __init__(self,name,foot,heading):
        self.name,self.foot,self.heading=name,foot,heading
        self.ux,self.uy=math.cos(math.radians(heading)),math.sin(math.radians(heading))
        self.end=self.first+self.steps*self.run
        self.cut=self.part(-12,self.end)
    def at(self,d,side=0):
        """d = uphill from the wall, side = to the left"""
        return (self.foot[0]+self.ux*d-self.uy*side,self.foot[1]+self.uy*d+self.ux*side)
    def part(self,a,b,l=-56,r=56):
        return Polygon([self.at(a,l),self.at(b,l),self.at(b,r),self.at(a,r)])
climbs=[Climb('deep_door_w',(-802,-558),224),Climb('deep_door_e',(559,-790),307)]
# Broad landings at street bends keep groups clear of signup zones.
stops=[(-70,-205),(-1740,1590),(1470,-1230),(-1920,-1430)]
courts=[rect(x-330,y-235,x+330,y+235) for x,y in stops]
lane=union([rect(-1610,-1740,-1360,-1330),rect(-1496,1680,-1384,2060),square,*yards.values(),*courts,*[line(p,440) for p in streets],
            *[line(p,296) for p in alleys],rect(460,400,1220,1000),*[c.cut for c in climbs]])
assert lane.geom_type=='Polygon' and boundary.contains(lane)
upper=boundary.difference(lane)

slots=[rect(-1540,-1700,-1400,-1370),rect(-1350,-640,-1210,-310)]

# Boardwalks run between the exposed rooftops. Trace the rail after joining
# spans, then cut it back at the abutments.
spans=[
 [(-1860,1250),(-1860,1006)],[(730,1080),(730,1320),(720,1431)],
 [(965,376),(1286,380)], [(-820,-1280),(-525,-1102),(-140,-1040),(300,-1094),(820,-1280)],
 [(-1120,-590),(-1000,-80),(-920,630)],[(591,-655),(774,-359),(780,270),(933,470)],
 [(-850,1100),(-380,1100),(70,1040),(720,1040),(1280,1040)],
 [(-690,-780),(-230,-920),(520,-920),(780,-490)],
 # the only bridge to the outer drift
 [(830,-1342),(1010,-1787)]]
walk=union([line(p,136) for p in spans]).intersection(lane)
