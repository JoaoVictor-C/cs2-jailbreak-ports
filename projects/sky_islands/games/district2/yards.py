"""District 2 ports. Keep each classic's controls and field-local coordinates."""
from pathlib import Path
import sys, subprocess, json
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent),str(HERE.parent/'district1')]
import fit
from common import glow
PLAN = json.loads((HERE/'deep.json').read_text(encoding='utf8'))
# origin, floor cutout, activation bounds, signup zone, street, guard desk
sites = {
 'casino':((-2220,260,0),(-820,-640,820,760),1020,960,(-810,-620,810,380),-750,(300,698,224,270)),
 'gartic':((210,1910,48),(-620,-560,620,460),810,760,(-612,-554,612,392),-660,(0,-427,176,90)),
 'maze':((2110,380,-16),(-840,-840,840,840),1050,1080,(-820,-825,820,825),-942,(320,0,240,270)),
 'roulette':((-40,-1780,-64),(-480,-480,480,480),800,800,(-520,-520,520,520),-570,(0,720,288,270)),
}
# The working yards can grow to fit the existing controllers and props.
# Preserve the supplied level changes and minimum playable dimensions.
assert set(sites)=={game['name'].lower() for game in PLAN['games']}
for game in PLAN['games']:
    at,(left,bottom,right,top),*_ = sites[game['name'].lower()]
    assert at[2]==game['middle'][2]
    assert right-left>=game['size'][0] and top-bottom>=game['size'][1]

def adapt(n,src):
    # Remove the standalone islands' playerclip fences, leave Maze's inner walls intact.
    src='\n'.join(l for l in src.splitlines() if not l.startswith(('for lo, hi in (((-X, Y2','for lo, hi in (((-RIM,','for a in (30, 150):')))
    src=src.replace('g.model("angel_seraph", (x + 110, y, 0), 180, .8, solid=False); ', '')
    if n=='maze':
        src=src.replace(', ((-x1, -44), (-x1 + 8, 44))','')
    if n=='gartic':
        src=src.replace('((-560, gy0), (560, gy0 + 8))','((-560, gy0), (427, gy0 + 8))')
    if n=='maze':
        # Both opposing gates close together when a round starts.
        src=src.replace('((-E - w2, E), (E + w2, E + w2))','((-E - w2, E), (-C/2, E+w2)), ((C/2,E),(E+w2,E+w2))')
        src=src.replace('M("mz_gate"))]', 'M("mz_gate")), g.cube((-C/2,E,0),(C/2,E+w2,H),M("mz_gate"))]')
    return src.replace('from classic import *','''from classic import *
PAVE, MARBLE, GOLD = M("deep_flags"), M("deep_sand"), M("deep_copper")
h.MARBLE, h.GOLD = MARBLE, GOLD
def slab(g,lo,hi): g.block(lo,hi,PAVE)
def gold(g,lo,hi): g.block(lo,hi,GOLD)
''')
def make(ns):
    if 'mats' in ns: ns['mats']()
    else:
        glow("ro_field")
        glow("ro_tip",(1,.2,.2))
def config(n):
    at,cut,w,h,zone,y,guard=sites[n]
    return dict(at=at,area=[-w,-h,-190,w,h,950],zone=(*zone,0),
        street=[(x,y,4) for x in range(-350,351,70)],
        desks=[(-448,y,0,0),guard],board=(0,655,0,270),
        edit=lambda src:adapt(n,src),make=make)
def launch(n):
    return subprocess.Popen([sys.executable,__file__,n],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
if __name__=='__main__':
    n=sys.argv[1]
    fit.field(n,config(n))
