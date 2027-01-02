"""ARMORY and INFIRMARY, first floor of the annex. Loaded by hidden.py. Measures along AN: s = along the corridor, d = away from the pool side.
RACK = a weapon on the wall: everybody who is inside takes as many as they want, they never run out (João).
HEAL = a bed that heals who stands or sits on it, CABINET = healthshots, few in a round, one for everybody."""
RACK, HEAL = [], []; F1 = 224
# ---------------------------------------------------------------- armory: no window, one door that only guards open, bulletproof glass to the office
space("ARMORY", quad(AN, 320, 820, 508, 808), F1, F1 + AIR, "staff"); OPEN.append((quad(AN, 818, 838, 610, 690), F1, F1 + 112)); pane(quad(AN, 818, 838, 710, 790), F1 + 40, F1 + 120); a_ = math.radians(AN[2])
GATE.append(dict(n="gate_armory", words="ARMORY", p=quad(AN, 825, 831, 610, 690), z0=F1, z1=F1 + 112, at=[round(v, 1) for v in (*at(AN, 828, 650), F1 + 56)], to=[round(74 * -math.sin(a_), 1), round(74 * math.cos(a_), 1), 0]))        # slides to the corridor side, away from the glass
FAKE += [(quad(AN, s, s + 80, 824, 826), F1 + 40, F1 + 150) for s in (360, 500, 640)]
def rack(w, words, kind, s, d, z, yaw, face, off):
    """off = how far the name hangs in front of the board"""
    x, y = at(AN, s, d); RACK.append(dict(n=f"rack_{w}", w=w, kind=kind, at=[round(x, 1), round(y, 1), F1 + z], yaw=yaw)); tx, ty = at(AN, s + off[0], d + off[1]); TEXT.append((words, tx, ty, F1 + z - 26, face, 20))
for i, (w, n) in enumerate((("m4a1", "M4A4"), ("m4a1_silencer", "M4A1-S"), ("aug", "AUG"), ("famas", "FAMAS"), ("ssg08", "SCOUT"), ("awp", "AWP"))): rack(w, n, "rifle", 370 + 78 * i, 798, 78, AN[2], AN[2] + 90, (0, 5.5))
for i, (w, n) in enumerate((("mp9", "MP9"), ("mp7", "MP7"), ("ump45", "UMP-45"), ("p90", "P90"), ("nova", "NOVA"), ("xm1014", "XM1014"))): rack(w, n, "rifle", 370 + 78 * i, 518, 78, AN[2], AN[2] - 90, (0, -5.5))
for i, (w, n) in enumerate((("usp_silencer", "USP-S"), ("deagle", "DEAGLE"), ("fiveseven", "FIVE-SEVEN"), ("taser", "ZEUS"))): rack(w, n, "pistol" if w != "taser" else "item", 330, 610 + 48 * i, 78, AN[2] + 90, AN[2], (-5.5, 0))
SOLID += [(quad(AN, 334, 796, 804, 808), F1 + 40, F1 + 116, "wood"), (quad(AN, 334, 796, 508, 512), F1 + 40, F1 + 116, "wood"), (quad(AN, 320, 324, 584, 780), F1 + 40, F1 + 116, "wood")]
# the table in the middle: grenades and armor
SOLID += [(quad(AN, 480, 680, 632, 684), F1, F1 + 38, "rail")]
for i, (w, n, k) in enumerate((("flashbang", "FLASH", "item"), ("smokegrenade", "SMOKE", "item"), ("hegrenade", "HE", "item"), ("armor", "ARMOR", "armor"))): rack(w, n, k, 505 + 50 * i, 658, 44, 0, AN[2] - 90, (0, 26.5)); TEXT[-1] = (n, *at(AN, 505 + 50 * i, 684.6), F1 + 24, AN[2] - 90, 20)
SOLID.append((quad(AN, 643, 667, 646, 670), F1 + 38, F1 + 54, "closed"))        # the vest, a box until it has a model
# the office: desk, and the button for the cells (hidden.py)
SOLID += [(quad(AN, 1160, 1290, 556, 592), F1, F1 + 30, "wood"), (quad(AN, 1210, 1240, 540, 548), F1, F1 + 18, "bed")]
# ---------------------------------------------------------------- infirmary: four beds behind curtains, desk, medicine. A vent ends above it: rebels can get healed too, in the middle of the staff
for s in (1106, 1216, 1516, 1626): SOLID.append((quad(AN, s, s + 46, 26, 128), F1, F1 + 18, "bed")); SOLID.append((quad(AN, s, s + 46, 26, 48), F1 + 18, F1 + 24, "column")); HEAL.append([round(v, 1) for v in (*at(AN, s + 23, 80), F1 + 18)]); TEXT.append(("+", *at(AN, s + 23, 17), F1 + 96, AN[2] + 90 - 180, 90))
SOLID += [(quad(AN, s - 2, s + 2, 18, 140), F1 + 10, F1 + 100, "water") for s in (1184, 1594)] + [(quad(AN, 1345, 1431, 60, 92), F1, F1 + 30, "wood"), (quad(AN, 1376, 1400, 34, 52), F1, F1 + 18, "bed"), (quad(AN, 1682, 1700, 170, 300), F1, F1 + 36, "column"), (quad(AN, 1076, 1094, 170, 232), F1, F1 + 88, "column")]
CABINET = [round(v, 1) for v in (*at(AN, 1095, 201), F1 + 56)]; SIGN.append(("medicine", "MEDICINE 3", *at(AN, 1095, 201), F1 + 102, AN[2], 30))
# staff beds, what is left of them
SOLID += [(quad(AN, s, s + 46, 30, 130), F1, F1 + 20, "bed") for s in (1770, 1930)]
