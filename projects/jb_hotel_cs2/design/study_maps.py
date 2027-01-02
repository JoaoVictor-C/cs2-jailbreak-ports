"""Unpacks Workshop maps that SteamCMD downloaded, so that CS2 can load them without a subscription. ONLY to study the look: never copied, never in git. Remove them afterwards.
    C:/Joao/steamcmd/steamcmd.exe +login anonymous +workshop_download_item 730 ID +quit
    python projects/jb_hotel_cs2/design/study_maps.py ID NAME        > game/csgo_addons/study_NAME (a link to C:/Joao/study/NAME). In the game: map_workshop study_NAME MAP
    python projects/jb_hotel_cs2/design/study_maps.py remove NAME"""
import glob, os, shutil, struct, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../tools")); import vpk
A = "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/game/csgo_addons"; W = "C:/Joao/steamcmd/steamapps/workshop/content/730"
if sys.argv[1] == "remove": n = sys.argv[2]; os.rmdir(f"{A}/study_{n}"); shutil.rmtree(f"C:/Joao/study/{n}"); sys.exit(print("removed", n))
i, name = sys.argv[1:3]; f = (glob.glob(f"{W}/{i}/*_dir.vpk") or glob.glob(f"{W}/{i}/*.vpk"))[0]; out = f"C:/Joao/study/{name}"; root = os.path.realpath(out); H = {}; total = 0
with open(f, "rb") as h: _, ver, tree = struct.unpack("<III", h.read(12)); base = tree + (28 if ver == 2 else 12)
for n, t, pre, arc, off, size in vpk.read(f):
    p = os.path.realpath(os.path.join(out, n)); assert p.startswith(root + os.sep), n        # a file name must not lead out of the folder
    if arc not in H: H[arc] = open(f if arc == 0x7FFF else f.replace("_dir", f"_{arc:03d}"), "rb")
    H[arc].seek(off if arc == 0x7FFF else off - base); os.makedirs(os.path.dirname(p), exist_ok=True); total += len(pre) + size
    with open(p, "wb") as q: q.write(pre + H[arc].read(size))
if not os.path.exists(f"{A}/study_{name}"): subprocess.run(["cmd", "/c", "mklink", "/J", f"{A}/study_{name}".replace("/", "\\"), out.replace("/", "\\")], check=True, capture_output=True)
print(name, round(total / 1e6), "MB", [os.path.basename(m) for m in glob.glob(out + "/maps/*.vpk")])
