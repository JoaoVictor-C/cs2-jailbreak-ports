"""Who wins when prisoners rebel?   python rebels.py      Plays thousands of rounds with the ways measured by balance.py (run that first) and the weapon numbers of CS2.
A MODEL, not the truth: everything in GUESS is guessed. It is good for comparing ("two pistols more, what changes?"), and the real numbers come from rounds with players."""
import json, math, os, random, sys
import building as b
W = {"glock": (30, .94, .25, 20), "p250": (38, 1.28, .25, 13), "fiveseven": (32, 1.823, .25, 20), "deagle": (53, 1.864, .4, 7), "taser": (500, 2, 1, 1), "mac10": (29, 1.15, .075, 30), "sawedoff": (32 * 4, 1.5, .85, 7), "ak47": (36, 1.55, .1, 30), "ssg08": (88, 1.7, 1.25, 10), "usp_silencer": (35, 1.01, .25, 12), "hkp2000": (35, 1.01, .25, 13), "awp": (115, 1.95, 1.455, 5), "m4": (33, 1.4, .09, 30), "knife": (34, 1.7, .5, 9999)}        # damage, armor ratio, seconds between shots (pistols: as fast as a finger), magazine. From scripts/weapons.vdata; sawed-off: half of its 8 pellets; knife: guessed
GUESS = dict(guard_hits=.22, rebel_hits=.20, head=.15, dare=.2, seen=.012, alarm=.65, start=.7, late=12, join=.3, knife_reach=5., surprise=1.2, pick_up=.5, solve=.3)
WAYS = json.load(open(os.path.join(os.environ.get("TEMP", "."), "hotel_ways.json")))
RULE = dict(health=100); CLIP = {s["w"]: s["clip"] for s in b.STASH}
def damage(w, hits, armor): d, r, c, _ = W[w]; return (d * (r / 2 if armor else 1)) * (1 + 3 * GUESS["head"] if w not in ("taser", "knife") else 1)
def fight(armed, knives, guards, R, G):
    """armed = weapons of the rebels, guards come one after the other. Returns (guards dead, rebels dead)"""
    T = [[100, w, math.ceil(CLIP.get(w, W[w][3]))] for w in armed] + [[100, "knife", 9999] for _ in range(knives)]; C = [[RULE["health"], 0. if i == 0 else R.uniform(1, G["late"])] for i in range(guards)]; t = 0.; dt = .1; dead = lost = 0
    while T and C and t < 90:
        here = [c for c in C if c[1] <= t]
        if not here: t = min(c[1] for c in C); continue
        for x in T:
            w = x[1]
            if x[2] <= 0: x[1] = w = "knife"; x[2] = 9999
            if w == "knife" and t < G["knife_reach"]: continue
            if R.random() < dt / W[w][2]:
                x[2] -= 1
                if R.random() < (G["rebel_hits"] if w not in ("knife", "taser") else .3):
                    c = R.choice(here); c[0] -= damage(w, 1, True)
                    if c[0] <= 0 and c in C:
                        C.remove(c); here = [q for q in here if q is not c]; dead += 1; k = [q for q in T if q[1] == "knife"]
                        if k and R.random() < G["pick_up"]: q = R.choice(k); q[1] = "m4"; q[2] = 30
                        if not here: break
        if t > G["surprise"]:
            for c in here:
                if c in C and T and R.random() < dt / .25 * .8 and R.random() < G["guard_hits"]:        # bursts, and time to turn and reload
                    x = R.choice(T); x[0] -= damage("m4", 1, False)
                    if x[0] <= 0: T.remove(x); lost += 1
        t += dt
    return dead, lost, not C
def round_(n, rules, R, G):
    """a few brave ones go for the guns they know. Loud or long ways are noticed more often"""
    RULE["health"] = rules["guard"]; g = max(1, math.ceil(n / 3)) if n > 3 else 1; armed = []; gone = 0; left = {k: v for k, v in WAYS.items() if k != "button" and k not in rules.get("without", ())}
    for _ in range(sum(R.random() < G["dare"] for _ in range(n))):
        k = R.choice(["luggage", "luggage", "prize", "hidden room"]); p = WAYS[k]
        if k == "hidden room" and R.random() > G["solve"]: continue
        if R.random() < 1 - math.exp(-G["seen"] * p["t"] * g ** .5) or k == "prize" and R.random() < G["alarm"]: gone += R.random() < .5; continue
        if k in left: armed.append(left.pop(k)["w"])
    if not armed or R.random() > G["start"]: return 0, 0, False, 0
    follow = sum(R.random() < G["join"] for _ in range(max(0, n - gone - len(armed)))); d, l, won = fight(armed, follow, g, R, G); return d / g, l, won, 1
def table(rules, N=1500, G=GUESS, sizes=(6, 9, 12, 18, 24, 30)):
    out = []
    for n in sizes: R = random.Random(n); q = [round_(n, rules, R, G) for _ in range(N)]; out.append((n, sum(x[3] for x in q) / N, sum(x[2] for x in q) / N, sum(x[0] for x in q) / N))
    return out
if __name__ == "__main__":
    import time; t0 = time.time(); print("rules of the map:", b.RULES)
    for n, tries, won, d in table(b.RULES): print(f"{n:3d} prisoners, {max(1, math.ceil(n / 3)) if n > 3 else 1:2d} guards: armed rebellion in {tries:4.0%} of the rounds, rebels win {won:4.0%} of all rounds ({won / max(tries, .001):4.0%} of the rebellions), {d:4.0%} of the guards die")
    show = lambda r, G=GUESS, N=1200, z=(6, 12, 24, 30): "  ".join(f"{w:4.0%}" for _, _, w, _ in table(r, N, G, z)); print("\nrebels win (6, 12, 24, 30 prisoners) when something changes:")
    for t, r in (("as it is", {}), ("guards have 100 health", dict(guard=100)), ("no AWP", dict(without=("prize",))), ("no luggage", dict(without=("luggage",))), ("no scout", dict(without=("hidden room",)))): print(f"  {t:24s}", show({**b.RULES, **r}))
    print("\nhow much do my guesses matter? (12 and 24 prisoners)")
    for k, lo, hi in (("guard_hits", .16, .30), ("rebel_hits", .14, .28), ("dare", .1, .4), ("join", .1, .6), ("late", 5, 20), ("seen", .006, .03), ("alarm", .4, .9)): print(f"  {k:11s}", "  ".join(f"{v}: " + show(b.RULES, {**GUESS, k: v}, 700, (12, 24)) for v in (lo, hi)))
    print("%.0f s" % (time.time() - t0))
