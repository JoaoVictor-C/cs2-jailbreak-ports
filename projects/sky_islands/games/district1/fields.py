"""Where the games are in District 1 (four) and in the arena in the north (three) and what belongs to them. Every number of a game is counted from its middle (at)."""
import fit
HIGH = 192        # the bridge of the guards
AT = dict(colors=(-350, 250, 0), lasers=(1330, 980, 64), rope=(1000, -950, 0), dodge=(-450, -1850, -160), stadium=(-4700, 3420, -160), slither=(-7480, 3500, 96), longjump=(-2020, 3330, -96))        # the last three: design/arena.py
GAMES = {}
def field(n, q): GAMES[n] = q
ring_ = [(x, -600, 4) for x in range(-420, 421, 60) if abs(x) not in (180, 240)] + [(-600, y, 4) for y in range(-420, 421, 60) if abs(y) not in (180, 240)]
field("colors", dict(at=AT["colors"], area=[-900, -890, -430, 868, 750, 800], street=ring_, desks=[(-560, -520, 0, 45), (572, -590, HIGH, 128)], edit=fit.colors))
field("lasers", dict(at=AT["lasers"], area=[-600, -650, -200, 640, 700, 600], street=[(x, -478, 4) for x in range(-300, 331, 70)] + [(x, 470, 4) for x in range(-300, 331, 70)], zone=(-410, -410, 410, 410, 0), desks=[(-510, -190, 0, 0), (-305, -482, HIGH - 64, 90)], board=(0, 556, 0, 270), edit=fit.lasers))
field("rope", dict(at=AT["rope"], area=[-940, -345, -330, 800, 300, 600], street=[(-500, -166, 4), (-560, -166, 4), (-620, -166, 4)] + [(x, y, 4) for x in (-900, -850, -800) for y in (-60, 0, 60)] + [(x, y, 4) for x in (510, 570) for y in (-210, -160, 160)], zone=(-480, -72, 480, 72, 0), desks=[(-560, 170, 0, 0)], board=(0, 380, 0, 270), feet=150, clouds=lambda x, y: False))
field("dodge", dict(at=AT["dodge"], area=[-640, -900, -900, 520, 555, 700], street=[(-330, 500, 164), (-270, 490, 164), (-210, 475, 164), (-390, 510, 164), (170, 425, 164), (230, 404, 164), (170, 472, 164), (230, 455, 164)], zone=(-260, -200, 260, 200, 0), desks=[(-170, 520, 160, 270), (120, 505, 160 + HIGH, 270)], board=(0, -540, 0, 90), feet=150, island=True, clouds=lambda x, y: y < 300, edit=fit.dodge))
# the arena of the angels
field("stadium", dict(at=AT["stadium"], area=[-1700, -1130, -120, 1700, 1230, 1000], street=[(x, -712, 4) for x in range(-770, 771, 70) if abs(x - 210) > 60], zone=(-1100, -640, 1100, 640, 0), desks=[(0, -762, 352, 90), (210, -742, 0, 90)], edit=fit.stadium, make=fit.stadium_files))
field("slither", dict(at=AT["slither"], area=[-1000, -1010, -90, 1000, 1010, 900], street=[(x, -838, 4) for x in range(-240, 241, 60)], desks=[], edit=fit.slither))
field("longjump", dict(at=AT["longjump"], area=[-960, -970, -900, 960, 1000, 800], street=[(x, -640, 4) for x in range(-470, 471, 70)] + [(x, -720, 4) for x in range(230, 511, 70)], zone=(-720, -528, 720, 528, 0), desks=[(-40, -562, 288, 90), (-560, -590, 0, 90)], board=(0, 790, 0, 270), island=True, edit=fit.longjump, make=lambda names: None))
