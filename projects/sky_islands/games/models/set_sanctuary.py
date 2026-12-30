"""Sanctuary masonry. +X faces along the road, origin at grade between piers."""
from math import cos, sin, pi
from kit import model, star

STONE = "marble"


def pier(k, y, h, radius):
    """Octagonal base, tapered flutes, bell and abacus. Stay inside 1.5 radii."""
    r = radius
    def course(profile, material=STONE, sides=16):
        k.lathe([(width*r, z) for width, z in profile], material, sides,
                at=(0,y,0), a0=180/sides)

    course([(1.46,0),(1.46,6),(1.32,8),(1.32,13),(1.21,15)], sides=8)
    course([(1.21,15),(1.24,17),(1.17,20),(1.04,21)], "stone")
    k.fluted((0,y,21),r,h-48,grooves=12,deep=.135,top=.85)
    course([(.91,h-27),(.96,h-26),(.96,h-23)],"gold")
    course([(.95,h-23),(.99,h-18),(1.13,h-14),(1.39,h-10),(1.39,h-8)])
    course([(1.48,h-8),(1.48,h-2),(1.39,h)], sides=8)
    k.hull_cyl((0,y,0),1.4*r,16)
    k.hull_cyl((0,y,16),r,h-38,r2=.88*r)
    k.hull_cyl((0,y,h-22),r,22,r2=1.46*r)


def support(h,r):
    @model(f"d1_pier_{h}_{r}", "sanctuary", sharp=32)
    def make(k):
        pier(k,0,h,r)


for height, radius in [(168,15),(104,15),(168,18),(168,16),(264,16),(72,16),(146,19)]:
    support(height,radius)


def portal(name, span, spring, r, main=False):
    @model("d1_"+name, "sanctuary", budget=5500, sharp=32)
    def make(k):
        for side in (-1,1):
            pier(k,side*span,spring,r)
        # Radial joints and a recessed blue course between the two mouldings.
        inner, outer = span-r, span+r
        def section(angle, profile):
            return [(x,rad*cos(angle),spring+rad*sin(angle)) for x,rad in profile]

        def band(lo,hi,depth,material,a=0,b=pi,n=36):
            profile = [(-depth,lo),(depth,lo),(depth,hi),(-depth,hi)]
            k.loft([section(a+(b-a)*i/n,profile) for i in range(n+1)],material)

        band(inner,outer,r*.69,"stone")
        band(inner-3,inner+3,r*1.08,STONE)
        band(outer-7,outer-1,r*.93,"night")
        band(outer-1,outer+4,r*1.12,STONE)
        for i in range(17):
            a,b = i*pi/17,(i+1)*pi/17
            if i != 8:
                band(inner+3,outer-7,r*.89,STONE,a+.005,b-.005,3)
        # Each hull is a chord of the arch, leaving the opening hollow.
        for i in range(9):
            profile = [(-r,inner),(r,inner),(r,outer+3),(-r,outer+3)]
            k.hull(section(i*pi/9,profile)+section((i+1)*pi/9,profile))
        z = spring+span
        k.loft([[(x,y,z+dz) for x,y in [(-d,-w),(d,-w),(d,w),(-d,w)]]
                for dz,w,d in [(-r-13,14,r+4),(-r-7,20,r+6),(r+9,28,r+6),(r+13,26,r+4)]],STONE)
        for side in (-1,1):
            k.box((side*(r+6),0,z),(3,39,36),"night",bevel=1.3)
            if main or side == 1:
                # Compass relief on the outward face. Leave the inner plaque for the number.
                k.plate(star(16,4,4),3,"gold",at=(side*(r+7),0,z),turn=(0,90*side,0))
        if main:
            # A single rising sun over the two district thresholds.
            k.ring((0,0,z+r+55),46,5,"gold",n=40,turn=(0,90,0))
            k.plate(star(34,9,4),8,"gold",at=(-4,0,z+r+55),turn=(0,90,0))
            k.box((0,0,z+r+21),(5,6,20),"gold",bevel=1)


portal("dock",122,148,18)
portal("high_dock",108,148,18)
portal("west",105,252,24,True)
portal("north",150,236,26,True)


def coping(run,rise,width):
    @model(f"d1_rail_{run}_{rise}_{width}", "sanctuary")
    def make(k):
        # Ends are plumb even on the steepest flights. The solid stringer is in the map.
        w = width/2
        for profile,mat in [
            ([(-w,-1),(w,-1),(w,1),(w-1,2),(-w+1,2),(-w,1)],"night"),
            ([(-w+1,2),(w-1,2),(w,3),(w,5),(w-1.5,6),(-w+1.5,6),(-w,5),(-w,3)],STONE)]:
            k.loft([[(x,y,z+dz) for y,dz in profile] for x,z in [(0,0),(run,rise)]],mat)


for length, climb in [(210,160),(336,192),(224,128),(210,192),(288,192),(432,288),(168,96)]:
    coping(length,climb,10)
for length, climb in [(590,450),(660,354),(560,450),(675,450)]:
    coping(length,climb,20)
