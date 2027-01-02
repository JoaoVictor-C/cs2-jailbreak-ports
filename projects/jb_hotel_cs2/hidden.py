"""SECRETS: the ways of the prisoners, and the places where guns can lie. Loaded by building.py after under.py. The script is jb_hotel_cs2.js, the numbers are judged by balance.py.
LID  = something closed that has to be broken with a knife or a gun (locked: only the script opens it): dict(n=name, kind="hatch" | "panel" | "glass", p=polygon, z0, z1, at=where you look at)
LOOT = place for a gun: (name, x, y, z, tier). Tier 1 = small things, the guns have their own list (STASH)
PRESS = something to press with E: dict(n, kind="thing" | "cells" | "case" | "lift", at). SIGN = words that the script changes: (name, words, x, y, z, face, size)"""
LID, LOOT, PRESS, SIGN = [], [], [], []
def lid(n, kind, p, z0, z1, at_): LID.append(dict(n=n, kind=kind, p=p, z0=z0, z1=z1, at=[round(v, 1) for v in at_]))
# doors that open only for guards (behind a guard you can slip through). They slide into the wall. Without them every secret way would be worth nothing. (x0, y0, x1, y1, z, high)
GATE = []
def gate(n, x0, y0, x1, y1, z, h): along = x1 - x0 > y1 - y0; w = (x1 - x0) if along else (y1 - y0); GATE.append(dict(n=n, p=box(x0, y0, x1, y1), z0=z, z1=z + h, at=[(x0 + x1) / 2, (y0 + y1) / 2, z + h / 2], to=[w - 6 if along else 0, 0 if along else w - 6, 0]))
# João, 2027-01-01: "staff doors only for the armory", "too many vents". Before: 8 doors, 3 vents, a pipe, 4 hatches
exec(compile(open(os.path.join(D, "inn.py"), encoding="utf8").read(), "inn.py", "exec"))
# the stairs under the street bar are closed: a piece of floor that looks like the floor
def hatch(n, s0, d0, d1, color, f=AN): a = [p for p, lo, hi in OPEN if hi > -16 and lo < -20 and p.intersects(quad(f, s0 - 300, s0 - 2, d0 + 5, d1 - 5)) and p.area < 9000]; q = U(a).buffer(-.5, **MITRE); lid(n, "hatch", q, -5, 0, (*at(f, s0 - 60, (d0 + d1) / 2), -2)); LID[-1]["c"] = color
hatch("hatch_bar", 896, 706, 796, "casino")
lid("panel_shed", "panel", box(4104, 384, 4110, 526), 0, 208, (4107, 455, 60)); LID[-1]["c"] = "wood"
SOLID.append((box(4104, 526, 4110, 684), 0, 208, "wall"))        # nobody jumps over the rail into the stairwell, past the panel
exec(compile(open(os.path.join(D, "labyrinth.py"), encoding="utf8").read(), "labyrinth.py", "exec"))
lid("panel_garage", "panel", box(1606, 802, 1694, 808), U0, U0 + 140, (1650, 805, U0 + 60)); LID[-1]["c"] = "wall"; lid("panel_13", "panel", box(124, 1826, 130, 1914), U0, U0 + 140, (127, 1870, U0 + 60)); LID[-1]["c"] = "wall"
# where small things can lie
L_ = lambda n, s, d, z, t: LOOT.append((n, *at(AN, s, d), z, t))
L_("phones", 2136, 34, 0, 1); L_("barber", 834, 34, 0, 1); L_("tailor", 1012, 790, 0, 1)
LOOT += [("laundry", -796, 2456, 0, 1), ("kitchen", -1246, 1976, 0, 1), ("changing rooms", 660, 436, 0, 1), ("roof terrace", 172, 1060, Z, 1), ("upper gallery", -1420, 1490, 224, 1), ("stair hall", -24, -1306, 0, 1), ("garden passage", -96, 2496, 0, 1)]
def button(n, kind, x, y, z, f, words, c="shine"):
    """a button on a wall, f = the direction it looks to"""
    a = math.radians(f); u = (-math.sin(a), math.cos(a)); SOLID.append((P([(x + u[0] * s + math.cos(a) * d, y + u[1] * s + math.sin(a) * d) for s, d in ((-9, 0), (9, 0), (9, 5), (-9, 5))]), z - 9, z + 9, c)); PRESS.append(dict(n=n, kind=kind, at=[round(x + 5 * math.cos(a), 1), round(y + 5 * math.sin(a), 1), z])); TEXT.append((words, x + 1.5 * math.cos(a), y + 1.5 * math.sin(a), z + 26, f, 36))
button("cells", "cells", -1554, -1040, 246, 0, "WAKE-UP BELL")        # the only one: all doors of the inn
exec(compile(open(os.path.join(D, "staff.py"), encoding="utf8").read(), "staff.py", "exec"))
# THE GUNS FOR PRISONERS: few and weak, no spare ammo, and every one belongs to the hotel (João: "this map is completely different, we shouldn't just make it like revamp"). dict(n, w, clip = rounds in it, at = places). The scout lies in the hidden room (CACHE in labyrinth.py)
# 1. LOST LUGGAGE: the same suitcase stands in many rooms, one of them hides a pistol, every round another one
CASES = []
def case(room, t):
    """a suitcase on the floor at a wall of this room, at a free spot. t = where to begin to look, 0 to 1 around the room"""
    q = next(q for q in SPACE if q["n"] == room); z = q["z"]; r = q["p"].buffer(-15, **MITRE).exterior; stop = U([p.buffer(8) for p, lo, hi, _ in SOLID if lo < z + 60 and hi > z + 1] + [p.buffer(60) for p, lo, hi in OPEN if lo < z + 60 and hi > z - 20])
    for k in np.arange(0, 1, .01):
        a, c = (r.interpolate((t + k + o) % 1, normalized=True) for o in (0, .004)); w = math.atan2(c.y - a.y, c.x - a.x); p = shapely.affinity.rotate(box(a.x - 14, a.y - 5, a.x + 14, a.y + 5), w, origin=a, use_radians=True); m = q["p"].buffer(-44, **MITRE); foot = shapely.ops.nearest_points(m, a)[0]
        if q["p"].buffer(-3).contains(p) and not stop.intersects(p) and not stop.intersects(foot.buffer(18)): break
    else: raise ValueError("no place for a suitcase in " + room)
    i = len(CASES); f = math.degrees(math.atan2(foot.y - a.y, foot.x - a.x)); SOLID.append((p, z, z + 20, "wood")); CASES.append((round(foot.x, 1), round(foot.y, 1), z)); PRESS.append(dict(n=f"case_{i}", kind="case", at=[round(a.x, 1), round(a.y, 1), z + 16], stand=[round(foot.x, 1), round(foot.y, 1), z])); SIGN.append((f"case_{i}", "EMPTY", a.x + 7 * math.cos(math.radians(f)), a.y + 7 * math.sin(math.radians(f)), z + 30, f, 24))
for n_, t_ in (("FOYER", .8), ("TEA ROOM", .3), ("READING ROOM", .55), ("LUGGAGE ROOM", .1), ("VIP LOUNGE", .7), ("THEATRE FOYER", .2), ("LOGGIA BAR", .45), ("LAUNDRY", .6), ("UPPER GALLERY", .35), ("BALLROOM FOYER", .9), ("LONG GALLERY", .15)): case(n_, t_)
# 2. THE CASINO PRIZE: an AWP under glass, far from the door. Breaking the glass starts an alarm
PX, PY = -2940, 360; SOLID.append((box(PX - 50, PY - 22, PX + 50, PY + 22), -32, 4, "wood")); lid("prize", "glass", box(PX - 47, PY - 19, PX + 47, PY + 19), 4, 40, (PX, PY, 20)); LID[-1]["c"] = "glass"; TEXT.append(("THE GRAND PRIZE", PX + 51, PY, -10, 0, 26))
STASH = [dict(n="luggage", w="hkp2000", clip=13, at=CASES), dict(n="prize", w="awp", clip=3, at=[(PX, PY, 8)], stand=(PX + 76, PY, -32), lid="prize", yaw=0)]
# 3. THE DUMBWAITER: brings a gun from the kitchen up to the foyer of the ballroom, or down. Nobody fits in it
for n_, z in (("lift_down", 0), ("lift_up", 224)):
    SOLID += [(box(-1268, 1030, -1226, 1084), z, z + 34, "shaft"), (box(-1268, 1030, -1226, 1084), z + 68, z + 208, "shaft"), (box(-1268, 1030, -1226, 1034), z + 34, z + 68, "shaft"), (box(-1268, 1080, -1226, 1084), z + 34, z + 68, "shaft")]
    PRESS.append(dict(n=n_, kind="lift", at=[-1246, 1057, z + 40], stand=[-1180, 1057, z])); TEXT.append(("DUMBWAITER", -1225, 1057, z + 84, 0, 30))
# the order of the four things, on the wall of the speakeasy
TEXT.append(("THE HOUSE DRINKS IN THIS ORDER", -797, -1000, U0 + 142, 0, 40)); SIGN.append(("order", "SKULL, CLOCK, BOTTLE, CANDLE", -797, -1000, U0 + 112, 0, 50))
# how much lies around in one round. The script and balance.py read the same numbers
RULES = dict(small=5, first=20, cells=60, medicine=3, heal=5, guard=150, vent=150, slash=30, stab=60, lift=4, alarm=10)        # one small thing for every 5 prisoners. first = seconds until something can be taken, cells = the rooms open by themselves, medicine = healthshots in the infirmary, heal = health in a second on a bed there, guard = health of a guard, vent = health of a hatch, panel, well cover or glass, slash and stab = what a knife does to it, lift = seconds of the dumbwaiter, alarm = seconds
GUNS = dict(small=["flashbang", "smokegrenade", "healthshot"], gun=["hkp2000", "ssg08", "awp"]); GUNS["lift"] = [r["w"] for r in RACK if r["kind"] in ("rifle", "pistol") and r["w"] not in GUNS["gun"]]        # lift = everything that can lie in the dumbwaiter
MODEL = dict(flashbang="grenade/flashbang/weapon_flashbang", smokegrenade="grenade/smokegrenade/weapon_smokegrenade", healthshot="healthshot/weapon_healthshot", glock="glock18/weapon_pist_glock18", p250="p250/weapon_pist_p250", fiveseven="fiveseven/weapon_pist_fiveseven", deagle="deagle/weapon_pist_deagle", taser="taser/weapon_pist_taser", mac10="mac10/weapon_smg_mac10", sawedoff="sawedoff/weapon_shot_sawedoff", ak47="ak47/weapon_rif_ak47", ssg08="ssg08/weapon_snip_ssg08", m4a1="m4a4/weapon_rif_m4a4", m4a1_silencer="m4a1_silencer/weapon_rif_m4a1_silencer", aug="aug/weapon_rif_aug", famas="famas/weapon_rif_famas", awp="awp/weapon_snip_awp", mp9="mp9/weapon_smg_mp9", mp7="mp7/weapon_smg_mp7", ump45="ump45/weapon_smg_ump45", p90="p90/weapon_smg_p90", nova="nova/weapon_shot_nova", xm1014="xm1014/weapon_shot_xm1014", usp_silencer="usp_silencer/weapon_pist_usp_silencer", hegrenade="grenade/hegrenade/weapon_hegrenade", hkp2000="hkp2000/weapon_pist_hkp2000")
COPIES = dict(small=3, gun=1, lift=1)        # of every model so many lie in the map, hidden until the script needs them
