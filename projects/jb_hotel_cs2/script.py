"""Only the script, 2 seconds, CS2 may stay open: python projects/jb_hotel_cs2/script.py   then  mp_restartgame 1  in the game.
Takes the places from the last build and RULES from hidden.py. When something in the map moved: build.sh."""
import json, os, re
D = os.path.dirname(os.path.abspath(__file__)); F = "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_sky_games/maps/scripts/jb_hotel_cs2.js"
M = json.loads(re.search(r"^const MAP = (\{.*\});$", open(F, encoding="utf8").read(), re.M)[1]); M["rules"] = eval(re.search(r"^RULES = (dict\(.*?\))", open(D + "/hidden.py", encoding="utf8").read(), re.M)[1])
s = open(D + "/jb_hotel_cs2.js", encoding="utf8").read(); assert s.count("/*MAPDATA*/{}") == 1; open(F, "w", encoding="utf8", newline="\n").write(s.replace("/*MAPDATA*/{}", json.dumps(M, separators=(",", ":")))); print("script written")
