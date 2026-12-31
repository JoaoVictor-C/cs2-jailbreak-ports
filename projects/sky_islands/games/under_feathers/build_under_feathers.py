"""Join the two built districts without changing either playable map."""
from pathlib import Path
from types import SimpleNamespace
import sys, json, re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import Game, M, OUT, put
import world, vmap as vm, descent

maps=Path(OUT)/'maps'
offset=(6200,800,-1936)
def translate(row):
    return [a+b for a,b in zip(row,offset)]+row[3:]

def scripts():
    def read(n):
        return (maps/'scripts'/(n+'.js')).read_text(encoding='utf8')
    def replace(src,pattern,fn):
        result,count=re.subn(pattern,fn,src,flags=re.M)
        assert count==1,pattern
        return result
    for n in ('casino','gartic','maze','roulette'):
        game=replace(read('d2_'+n),r'^const O = (\[.*?\])',
                     lambda m:'const O = '+json.dumps(translate(json.loads(m[1]))))
        game=replace(game,r'HUB = (\[\[.*?\]\])',
                     lambda m:'HUB = '+json.dumps(list(map(translate,json.loads(m[1])))))
        put('maps/scripts/uf_'+n+'.js',game)
    city=read('district2')
    # District 1 owns player resets and server settings in the joined map.
    city=replace(city,r'    dead.clear\(\);[\s\S]*?Console.SetConvar\(k,v\);','')
    city=replace(city,r'            if \(!dead.has[\s\S]*?w.Reset\(\); \}', '')
    city=city.replace('w.Teleport({','moveCity(w,{')
    city=replace(city,r'^const ORIGIN = .*$','const ORIGIN = '+json.dumps(offset)+';')
    city=replace(city,r'const \{x,y,z\}=w.GetAbsOrigin\(\);','''const p=w.GetAbsOrigin();
        if (!insideCity(p)) continue;
        const x=p.x-dx,y=p.y-dy,z=p.z-dz;''')
    shared='''\nconst [dx,dy,dz]='''+json.dumps(offset)+''';
function insideCity(p) {
    return Math.abs(p.x-dx)<3800 && Math.abs(p.y-dy)<3200;
}
'''
    put('maps/scripts/uf_city.js',city+shared+'''
function moveCity(w,options) {
    const p=options.position;
    w.Teleport({...options, position:{x:p.x+dx,y:p.y+dy,z:p.z+dz}});
}
''')
    top=replace(read('district1'),r'if \(w.GetAbsOrigin\(\).z < MAP.low\)',
                'if (w.GetAbsOrigin().z < MAP.low && !insideCity(w.GetAbsOrigin()))')
    # Keep the moving garden clear of the causeway throughout its orbit.
    def move_garden(match):
        data=json.loads(match[1])
        garden=next(row for row in data['meridian']['scene'] if row[0]=='meridian_5')
        assert garden[1]=='drift'
        garden[2:5]=[4040,-450,270]
        return 'const MAP = '+json.dumps(data,separators=(',',':'))+';'
    top=replace(top,r'^const MAP = (.*);$',move_garden)
    put('maps/scripts/uf_sanctuary.js',top+shared)

def crossing():
    b=Game('crossing')
    b.b.kids.clear()
    stone,cap,metal=[M('deep_'+n) for n in ('sand','chalk','copper')]
    def block(x,y,z,X,Y,Z,m=stone):
        b.block((x,y,z),(X,Y,Z),m)
    # Saddle over the existing chapel curb. Full width, no jump.
    for x,X,z in [(3090,3126,76),(3126,3162,88),(3162,3250,100),(3250,3286,88),(3286,3322,76)]:
        block(x,660,63,X,940,z,cap)
    block(3220,660,32,3322,940,64)
    for x,X,y,Y in [(3322,4490,660,940),(4490,5070,540,1060),(5070,6050,660,940),
                     (6050,6364,660,1180),(6364,6582,910,1180)]:
        block(x,y,32,X,Y,64)
        for a in (y,Y-14):
            if x in (4490,6050,6364) and a==y: continue
            block(x,a,64,X,a+14,96,cap)
            block(x,a,96,X,a+14,99,metal)
    def rail(x,y,X,Y):
        block(x,y,64,X,Y,96,cap)
        block(x,y,96,X,Y,99,metal)
    for x in (4490,5056):
        for y in (554,926): rail(x,y,x+14,y+120)
        for y in (562,1038):
            block(x-9,y-16,64,x+23,y+16,298,cap)
        block(x-12,538,298,x+26,1062,320,metal)
    rail(4490,540,4654,554)
    rail(4906,540,5070,554)
    descent.build(b)
    rail(6050,660,6364,674)
    rail(6050,926,6064,1166)
    # A continuous rim around the well. The south approach stays open
    # beside the climb and the west face stays open onto the bridge.
    rail(6580,1420,6594,1946)
    rail(6580,1946,7350,1960)
    rail(7336,1434,7350,1946)
    rail(6836,1420,7350,1434)
    rail(6582,1180,6596,1420)
    # Framed direction boards. Keep the walking envelope 200 units high.
    for x,face,word in [(4490,180,'THE DEEP'),(5070,0,'SANCTUARY')]:
        block(x-9,650,225,x+9,950,298,M('deep_shade'))
        block(x-10,650,221,x+10,950,225,metal)
        b.text(word,(x+(-11 if face else 11),800,260),face,.5,'255 231 168 255')
    b.text('STAIRS  >     /     WELL  AHEAD',(4479,800,237),180,.22,'255 229 163 255')
    # Small pools of light down the long spans, set in the railing.
    for x in (3610,4180,5400,5900):
        for y in (667,933):
            block(x-10,y-10,99,x+10,y+10,109,metal)
            block(x-7,y-7,109,x+7,y+7,129,M('deep_amber'))
            block(x-10,y-10,129,x+10,y+10,133,metal)
    b.b.probe((3150,480,-110),(6450,1250,465),160)
    return b

def join():
    scripts()
    m=vm.load(str(maps/'district1.vmap'))
    E=m['E']
    kids=vm.world(E)['a']['children'][1]
    g=SimpleNamespace(E=E,b=SimpleNamespace(kids=kids))
    names=set()
    for i in kids:
        e=E[i]
        if e['t']!='CMapEntity': continue
        name=vm.name(E,e)
        if name: names.add(name)
        if name=='meridian_5':
            e['a']['origin'][1]=vm.pvec(4040,-450,270)
        if name in ('sky_floor','sky_layer'):
            for j in [i]+e['a']['children'][1]:
                a=E[j]['a']
                if 'origin' in a:
                    x,y,z=vm.vec(a['origin'][1])
                    a['origin'][1]=vm.pvec(x,y,z-2350)
        script=vm.props(E,e).get('cs_script')
        if script and script[1].endswith('/district1.vjs'):
            script[1]='maps/scripts/uf_sanctuary.vjs'
    S=vm.load(str(maps/'district2.vmap'))['E']
    keep=[]
    count=0
    for i in vm.world(S)['a']['children'][1]:
        e=S[i]
        if e['t']=='CMapEntity':
            name=vm.name(S,e)
            if vm.cls(S,e) in world.WHOLE or name.startswith('sky_'): continue
            props=vm.props(S,e)
            if 'cs_script' in props:
                prop=props['cs_script']
                prop[1]=prop[1].replace('/district2.', '/uf_city.').replace('/d2_', '/uf_')
                count+=1
                if name in names: props['targetname'][1]='uf_'+name
            elif name == 'sky': props['targetname'][1]='uf_probe'
            else: assert name not in names,name
        keep.append(i)
    assert count==5
    world.copy_nodes(g,S,keep,offset)
    b=crossing()
    world.copy_nodes(g,b.E,b.b.kids,(0,0,0))
    vm.save_checked(m,str(maps/'under_feathers.vmap'))

if __name__=='__main__':
    join()
