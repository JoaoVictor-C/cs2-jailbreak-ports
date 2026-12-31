"""Open processional stair from the crossing to the south lip of the square."""
from common import M, box, normal
from heaven import poly

# Upper endpoint, lower endpoint, number of risers. Each landing is 280 square.
runs = [
    ((4780,540,64),(4780,-340,-576),40),
    ((4920,-480,-576),(5900,-480,-1280),44),
    ((6040,-340,-1280),(6040,357,-1936),41),
]

def build(b):
    sand,chalk,copper,ink,amber=[M('deep_'+key) for key in ('sand','chalk','copper','shade','amber')]
    for (x,y,z),(X,Y,Z),n in runs:
        assert z-Z==16*n and ((X==x) != (Y==y))
        dx,dy=(X-x)/(n-1),(Y-y)/(n-1)
        assert max(abs(dx),abs(dy))>=17
        for i in range(n-1):
            a,c=sorted((x+i*dx,x+(i+1)*dx))
            d,e=sorted((y+i*dy,y+(i+1)*dy))
            top=z-16*(i+1)
            w,h=(126,0) if dx==0 else (0,126)
            b.block((a-w,d-h,top-28),(c+w,e+h,top),sand)

        # Shear a closed box for each parapet, so there are no stepped
        # gaps in the coping and no trim across any of the walking surfaces.
        for side in (-133,133):
            for lo,hi,mat in [(-44,32,chalk),(32,35,copper)]:
                if dx:
                    corners=((x,y+side-7,lo),(X,y+side+7,hi))
                else:
                    corners=((x+side-7,min(y,Y),lo),(x+side+7,max(y,Y),hi))
                faces=[]
                for axis,pts,_ in box(*corners):
                    if sum(axis)<0: pts.reverse()
                    points=[(a,c,h+z+(Z-z)*((a-x)/(X-x) if dx else (c-y)/(Y-y))) for a,c,h in pts]
                    faces.append((normal(points),points,0))
                b.b.link(b.b.mesh(faces,[mat],'convex_single'))

    # Only the two exposed sides of each bend get railings.
    for x,z,outer in [(4640,-576,4640),(5900,-1280,6166)]:
        b.block((x,-620,z-44),(x+280,-340,z),sand)
        for lo,hi,mat in [(0,32,chalk),(32,35,copper)]:
            b.block((x,-620,z+lo),(x+280,-606,z+hi),mat)
            b.block((outer,-606,z+lo),(outer+14,-340,z+hi),mat)
        m=outer+7
        b.block((m-10,-615,z+35),(m+10,-595,z+85),copper)
        b.block((m-8,-613,z+85),(m+8,-597,z+119),amber)
        b.block((m-11,-616,z+119),(m+11,-594,z+124),copper)
        b.lamp((m,-582,z+99),250,415,'255 193 121')

    # Gate boards read from both ends. Posts sit on the parapets.
    for x,y,z,base,face,title in [(4780,548,64,99,90,'CITY STAIRS'),(6040,336,-1920,-1905,90,'SANCTUARY')]:
        for s in (-133,133):
            b.block((x+s-6,y-6,base),(x+s+6,y+6,z+176),copper)
        b.block((x-141,y-8,z+146),(x+141,y+8,z+190),ink)
        b.block((x-145,y-10,z+190),(x+145,y+10,z+194),copper)
        b.text(title,(x,y+10,z+168),face,.43,'255 229 163 255')
    # Flush plaque on the chapel wall between the two existing openings.
    b.block((1754,484,133),(1762,616,174),ink)
    b.block((1753,483,174),(1763,617,177),copper)
    b.text('THE DEEP  >',(1752,550,153),180,.254,'255 229 163 255')
    # Inlaid copper pointers follow the south wall outside the laser arena.
    # Each pair of lozenges sits above the flags with no player collision.
    for x,y,dx,dy in [(1620,564,0,-1),(1710,250,1,0),(2370,250,1,0),
                       (3040,348,0,1),(3040,647,0,1)]:
        for side in (-1,1):
            def pt(u,v):return x+dx*u-dy*v*side,y+dy*u+dx*v*side
            vertices=[pt(26,0),pt(0,23),pt(-11,23),pt(15,0)]
            if side==-1:vertices.reverse()
            poly(b,vertices,63.5,64.6,copper,physics='none')
    b.b.probe((4520,-710,-1920),(6320,476,160),160)
