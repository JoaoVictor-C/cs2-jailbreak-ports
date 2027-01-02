"""Shared parts for the test map of ONE game (joao-victor or felipe). Each game is made around its own middle (0, 0, 0) and fits the island box of 1600 x 1600.
    from common import *;  g = Game("colors"); g.block(lo, hi, MAT); g.brush(name, [mesh]); ... g.finish(DATA)"""
import json, math, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..")); sys.path.insert(0, os.path.join(ROOT, "tools"))
from meshgen import *
CS2 = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive"; ADDON = "jail_sky_games"
OUT = os.environ.get("GAMES_OUT") or os.path.join(CS2, "content", "csgo_addons", ADDON); GAME = os.path.join(CS2, "game", "csgo_addons", ADDON); TEMPLATE = os.path.join(CS2, "content", "csgo_addons", "addon_template")
M = lambda n: f"materials/sky_games/{n}.vmat"
OMNI = dict(classname="light_omni2", brightness_units=1, brightness_legacy=1, enabled=1, colormode=0, bouncelight=1, bouncescale="1.0", shape=0, size_params="8.0 24.0 0.15", outer_angle="180.0", inner_angle="180.0", rendertocubemaps=1, brightnessscale="1.0", showlight=0, fog=0, fogshadows=-1, fogstrength=-5)

def put(path, data):
    p = os.path.join(OUT, path); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf8", newline="\n") as f: f.write(data)
def lit(name, base, line=.75, every=256, surface="concrete", picture=None, normal=None, rough=.6):
    """plain wall with a line every 64 units"""
    import numpy as np; from PIL import Image
    d = os.path.join(OUT, "materials", "sky_games"); os.makedirs(d, exist_ok=True); y, x = np.mgrid[:512, :512]; k = np.where((x % every < 4) | (y % every < 4), line, 1.)
    (picture or Image.fromarray(np.clip(k[..., None] * np.array(base), 0, 255).astype("u1"))).save(os.path.join(d, name + "_color.png"))
    if normal: normal.save(os.path.join(d, name + "_normal.png"))
    nm = f'\t"TextureLayer1Normal"\t\t"materials/sky_games/{name}_normal.png"\n' if normal else ""
    put(M(name), f'"Layer0"\n{{\n\t"Shader"\t\t"csgo_lightmappedgeneric.vfx"\n\t"TextureLayer1Roughness"\t\t"[{rough:.6f} {rough:.6f} {rough:.6f} 0.000000]"\n{nm}\t"TextureLayer1AmbientOcclusion"\t\t"materials/default/default_ao.tga"\n\t"F_LAYERS"\t\t"0"\n\t"g_vLayer1Tint"\t\t"[1.000000 1.000000 1.000000]"\n\t"F_TEXTURETRANSFORMS"\t\t"0"\n\t"TextureLayer1Color"\t\t"materials/sky_games/{name}_color.png"\n\t"SystemAttributes"\n\t{{\n\t\t"PhysicsSurfaceProperties"\t\t"{surface}"\n\t}}\n}}\n')
def glow(name, color=(1, 1, 1), alpha=None, picture=None, mask=None):
    """shines by itself, the script colors it with SetColor. picture = PIL image instead of one color"""
    if picture is not None: d = os.path.join(OUT, "materials", "sky_games"); os.makedirs(d, exist_ok=True); picture.save(os.path.join(d, name + "_color.png")); c = f"materials/sky_games/{name}_color.png"
    else: c = "[%.6f %.6f %.6f 1.000000]" % tuple(color)
    if mask is not None: d = os.path.join(OUT, "materials", "sky_games"); os.makedirs(d, exist_ok=True); mask.save(os.path.join(d, name + "_trans.png"))        # mask = where it can be seen (white) and where not (black)
    see = f"materials/sky_games/{name}_trans.png" if mask is not None else "[%.6f %.6f %.6f 0.000000]" % ((alpha or 1,) * 3)
    a = f'\t"F_BLEND_MODE"\t\t"1"\n\t"F_RENDER_BACKFACES"\t\t"1"\n\t"TextureTranslucency"\t\t"{see}"\n' if alpha or mask else '\t"F_BLEND_MODE"\t\t"0"\n'
    put(M(name), f'"Layer0"\n{{\n\t"Shader"\t\t"csgo_unlitgeneric.vfx"\n\t"F_UNLIT"\t\t"1"\n\t"TextureColor"\t\t"{c}"\n{a}}}\n')

def song_mp3(wav, game, kbit=192):
    """a song as sounds/GAME/song/NAME.mp3 (2 minutes: 23 -> 3 MB). The encoder of Windows makes it: CS2's compiler has none. An mp3 can not loop in CS2, the script starts it again (music() in climb.js). Loops on a beat stay wav"""
    out = os.path.join(OUT, "sounds", game, "song", os.path.splitext(os.path.basename(wav))[0] + ".mp3"); os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(wav): return
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(ROOT, "tools", "to_mp3.ps1"), wav, out, str(kbit)], check=True)

def own_models():
    """size, triangles and collision of every own model, written by models/build_models.sh"""
    global OWN
    if OWN is None: OWN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "models.json"), encoding="utf8"))        # not HERE: the hotel has its own folder and uses the same models
    return OWN
OWN = None

def sound_events(say, sounds):
    """writes the sounds of one game into the file of the addon, the sounds of the other games stay"""
    curve = lambda far: f"\t\tdistance_volume_mapping_curve = \n\t\t[\n\t\t\t[0.0, 1.0, 0.0, 0.0, 2.0, 3.0],\n\t\t\t[{far}.0, 0.0, 0.0, 0.0, 2.0, 3.0],\n\t\t]\n"
    old = os.path.join(OUT, "soundevents", "soundevents_addon.vsndevts"); old = open(old, encoding="utf8").read() if os.path.exists(old) else ""; keep = "".join(q[0] for q in re.finditer(r'^\t"(\w+)\.\w+" = *\n\t\{\n.*?^\t\}\n', old, re.M | re.S) if q[1] != say)       # the sounds of the other games stay
    put(f"soundevents/soundevents_addon.vsndevts", "<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:generic:version{7412167c-06e9-4698-aff2-e63eb59037e7} -->\n{\n" + keep + "".join(f'\t"{say}.{s}" = \n\t{{\n\t\ttype = "csgo_mega"\n\t\tvolume = {v}\n\t\tpitch = {p}\n{curve(far)}\t\tvsnd_files_track_01 = \n\t\t[\n' + "".join(f'\t\t\t"sounds/{f}.vsnd",\n' for f in files) + "\t\t]\n\t}\n" for s, (files, far, v, p) in sounds.items()) + "}\n")
class Game:
    def __init__(self, name, sky="materials/skybox/sky_rain_night_01.vmat"):
        self.name = name; self.sky = sky; self.skylight = ".6"; self.models = []; self.b = Builder(os.path.join(TEMPLATE, "maps", "xxx_mapname_xxx.vmap")); self.E = self.b.E; self.sounds = {}; self.say = "Games" if name == "colors" else name.capitalize()       # first part of the sound names: all games share one sound file
        self.b.keep({"info_map_parameters", "env_sky", "light_environment", "post_processing_volume", "info_player_start", "team_select", "end_of_match", "info_player_terrorist", "info_player_counterterrorist"})
    def cube(self, lo, hi, mat): return self.b.mesh(box(lo, hi), [mat], "convex_single")
    def cubes(self, many, mat): return self.b.mesh([f for lo, hi in many for f in box(lo, hi)], [mat], "none")        # only to look at
    def block(self, lo, hi, mat): return self.b.link(self.cube(lo, hi, mat))
    def brush(self, name, meshes, on=True, solid=True, color="255 255 255", at=None):
        k = self.b.link(self.b.brush_entity(dict(classname="func_brush", targetname=name, Solidity=0 if solid else 1, spawnflags=2, StartDisabled=int(not on), rendercolor=color, renderamt=255, lightmapstatic=0, disableshadows=1), meshes))
        if at: set_origin(self.E[k], *at)
        return k
    def train(self, name, meshes, at, ends, color="255 255 255", speed=400):
        """a platform that carries people (a func_brush moved by the script does not). It drives between the path_tracks NAME_a and NAME_b, the script gives StartForward, StartBackward, SetSpeedReal, Stop"""
        k = self.b.link(self.b.brush_entity(dict(classname="func_tracktrain", targetname=name, target=name + "_a", spawnflags=531, startspeed=speed, speed=0, velocitytype=0, orientationtype=0, wheels=50, height=0, bank=0, dmg=0, rendercolor=color, renderamt=255, lightmapstatic=0, disableshadows=1), meshes)); set_origin(self.E[k], *at)
        for part, pos in zip("ab", ends): self.b.point(dict(classname="path_track", targetname=f"{name}_{part}", speed=0, spawnflags=0, orientationtype=0, **({"target": name + "_b"} if part == "a" else {})), pos)
        return k
    def text(self, message, pos, face, px=.4, color="255 255 255 255", name="", size=60):
        """face = the direction the text looks to, in degrees"""
        q = max(1, min(4, 144 / size)); k = self.b.text(message, pos, (0, (face + 90) % 360, 90), round(px / q, 5), color); e = self.E[k]; setp(self.E, e, "targetname", name); setp(self.E, e, "font_size", round(size * q)); return k        # bigger letters, smaller pixels: same size in the world, sharp edges. Not over 160: at 200 a W is missing, at 256 most letters are (measured in CS2)
    def prop(self, model, pos, yaw=0, size=1.0, tilt=(0, 0), color="255 255 255", probed=False):
        """a model only to look at, baked light. probed = light of the probes instead of the lightmap: smaller map, for plants near the players (needs a probe volume around it)"""
        import struct; k = self.b.point(dict(classname="prop_static", model=model, solid=0, rendercolor=color, **(dict(bakelighting=0, baketoworld=1) if probed else {})), pos, (tilt[0], yaw, tilt[1])); self.E[k]["a"]["scales"][1] = struct.pack("<3f", size, size, size); return k
    def model(self, name, pos, yaw=0, size=1.0, solid=None, color="255 255 255", probed=True, tilt=(0, 0), sink=0):
        """one of our own models (models/set_*.py, models/models.json). yaw = the way its front looks. solid None = when the model has collision. The place is checked: the foot of the model stands at pos, sink = so much deeper"""
        q = own_models()[name]; k = self.prop(f"models/sky/{name}.vmdl", (pos[0], pos[1], pos[2] - sink), yaw, size, tilt, color, probed); setp(self.E, self.E[k], "solid", 6 if (q["hulls"] and solid is None) or solid else 0); self.models.append((name, tuple(pos), yaw, size)); return k
    def turning(self, name, model, pos, axis="z", speed=20, yaw=0, size=1.0, color="255 255 255", back=False, pitch=0):
        """one of our own models that turns by itself, smooth and without the script (func_rotating with an invisible cube, the model hangs on it). speed = degrees per second. pitch and yaw lean the axis: only with axis x it still turns around its own middle line. Never solid"""
        cube = self.cubes([(tuple(v - 2 for v in pos), tuple(v + 2 for v in pos))], "materials/tools/toolsnodraw.vmat")
        k = self.b.link(self.b.brush_entity(dict(classname="func_rotating", targetname=name, maxspeed=speed, fanfriction=0, spawnflags=1 + 64 + dict(z=0, x=4, y=8)[axis] + (2 if back else 0), dmg=0, solidbsp=0, volume=0, rendercolor="255 255 255", renderamt=255, disableshadows=1), [cube])); set_origin(self.E[k], *pos); set_angles(self.E[k], pitch, yaw, 0)
        import struct; k = self.b.point(dict(classname="prop_dynamic", targetname=name + "_model", parentname=name, model=f"models/sky/{model}.vmdl", solid=0, disableshadows=0, StartDisabled=0, skin=0, fademindist=-1, fademaxdist=0, fadescale=1, rendercolor=color, renderamt=255), pos, (pitch, yaw, 0)); self.E[k]["a"]["scales"][1] = struct.pack("<3f", size, size, size); self.models.append((model, tuple(pos), yaw, size)); return k
    def seraph(self, name, pos, yaw=0, size=1.0):
        """the seraph with its three wheels that turn around the eye"""
        k = self.model("angel_seraph", pos, yaw, size); eye = (pos[0], pos[1], pos[2] + 138 * size)
        for part, pitch, side, speed, back in (("a", -18, 24, 24, False), ("b", -18, -24, 18, True), ("c", -52, 0, 12, False)): self.turning(f"{name}_{part}", "seraph_" + part, eye, "x", speed, yaw + side, size, back=back, pitch=pitch)
        return k
    def lamp(self, pos, lumens, reach=900, color="255 255 255", name="", live=False):
        """live = the script can change color and brightness while playing. Otherwise baked"""
        return self.b.point({**OMNI, "targetname": name, "directlight": 2 if live else 1, "bouncelight": 0 if live else 1, "castshadows": 0 if live else 2, "color": color, "brightness_lumens": lumens, "range": reach}, pos)
    def fx(self, name, file, pos=(0, 0, 100)): return self.b.point(dict(classname="info_particle_system", targetname=name, effect_name=file, start_active=0), pos)
    def sound(self, name, files, far=2600, volume=.7, pitch=1.0): self.sounds[name] = (files if isinstance(files, (list, tuple)) else [files], far, volume, pitch); self.b.point(dict(classname="point_soundevent", targetname="snd_" + name, soundName=self.say + "." + name, startOnSpawn=0, toLocalPlayer=0, stopOnNew=1), (0, 0, 80))
    def hud(self, name, xml, css):
        import ui; put(f"panorama/layout/custom_game/{name}.xml", ui.plain(ui.checked(xml))); put(f"panorama/styles/custom_game/{name}.css", ui.clean(css))
        self.b.point(dict(classname="custom_hud_layout", targetname=name + "_hud", layout=f"panorama/layout/custom_game/{name}.vxml", observable=1), (0, 0, 300))
    def finish(self, data, t, ct, moon=dict(brightness=".35", color="150 175 255", skyintensity=".35"), sun=(48, 215)):
        """t, ct = lists of (x, y, z, yaw)"""
        read = lambda n: open(os.path.join(HERE, self.name, n), encoding="utf8").read(); js = re.sub(r"/\*INCLUDE (\S+)\*/", lambda q: read(q[1]), read(self.name + ".js")); assert js.count("/*MAPDATA*/{}") == 1; put(f"maps/scripts/{self.name}.js", js.replace("/*MAPDATA*/{}", json.dumps(data, separators=(",", ":"))))
        if "--script" in sys.argv: print("only the script written, no build needed"); return
        E, b = self.E, self.b; n = dict(info_player_terrorist=list(t), info_player_counterterrorist=list(ct))
        b.point(dict(classname="point_script", targetname="game_script", cs_script=f"maps/scripts/{self.name}.vjs"), (0, 0, 200)); drop = set()
        for i in list(b.kids):
            e = E[i]; c = cls(E, e) if e["t"] == "CMapEntity" else ""
            if c in n:
                if n[c]: x, y, z, yaw = n[c].pop(0); set_origin(e, x, y, z); set_angles(e, 0, yaw, 0)
                else: drop.add(i)
            elif c in ("info_player_start", "team_select", "end_of_match"): set_origin(e, *(t[0][:3] if c == "info_player_start" else (-700, -700, 320))); set_angles(e, 0 if c == "info_player_start" else 15, 45, 0)
            elif c == "env_sky": setp(E, e, "skyname", self.sky); setp(E, e, "brightnessscale", self.skylight)
            elif c == "light_environment":
                set_angles(e, sun[0], sun[1], 0)
                for a, v in {**dict(directlight="3", castshadows="1", clientSideEntity="0"), **moon}.items(): setp(E, e, a, v)
        if drop: b.kids[:] = [i for i in b.kids if i not in drop]
        sound_events(self.say, self.sounds)
        shutil.copytree(os.path.join(TEMPLATE, "postprocess"), os.path.join(OUT, "postprocess"), dirs_exist_ok=True)
        if not os.environ.get("GAMES_OUT"):
            os.makedirs(GAME, exist_ok=True); info = os.path.join(GAME, "addoninfo.txt")
            if not os.path.exists(info): open(info, "w", newline="\r\n").write('"AddonInfo"\n{\n}')
        print("entities", sum(E[i]["t"] == "CMapEntity" for i in b.kids)); print("bytes", b.finish(os.path.join(OUT, "maps", self.name + ".vmap")))
