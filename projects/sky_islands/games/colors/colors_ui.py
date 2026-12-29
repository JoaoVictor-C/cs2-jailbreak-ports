"""The screens of Colors (custom_hud_layout). Movement on the screen is done by css transitions: the script only switches classes.
The menu knows no names: g0.. (commands), a0.. (advanced), m0.. (modifiers) get their text from the script. More of them = change the numbers here."""
COLORS = [("RED", (255, 34, 34)), ("YELLOW", (255, 226, 24)), ("BLUE", (30, 84, 255)), ("GREEN", (30, 215, 60)), ("WHITE", (245, 245, 245)), ("PURPLE", (140, 30, 235)), ("ORANGE", (255, 124, 10)), ("CYAN", (20, 225, 240)), ("PINK", (255, 90, 190))]
KINDS, ADVANCED, MODS, TILES = 33, 15, 6, 12
BAR = 60        # steps of the time bar, the same number is in colors.js
TABS = [("play", "PLAY"), ("games", "COMMANDS"), ("adv", "ADVANCED"), ("mods", "MODIFIERS"), ("test", "TEST")]
def layout():
    T = lambda i, c: f'<Label id="{i}" class="{c}" text="{{s:{i}}}" />'; W = lambda t, c="BtnText": f'<Label class="{c}" text="{t}" />'
    chip = lambda i: f'<Panel id="chip{i}" class="Chip Off">{T(f"word{i}", "Word")}</Panel>'
    row = lambda i, name, c="Row": f'<Panel class="{c}">{name}<Button id="{i}_less" class="Turn">{W("-", "TurnText")}</Button>{T(i, "OptValue")}<Button id="{i}_more" class="Turn">{W("+", "TurnText")}</Button></Panel>'
    many = lambda ids, n, f: "".join('<Panel class="Row">' + "".join(f(i) for i in ids[k:k + n]) + "</Panel>" for k in range(0, len(ids), n))
    play = "".join(row(i, W(n, "OptName")) for i, n in (("level", "Level"), ("mode", "Mode"), ("damage", "Damage"), ("stop", "Stop when left"), ("auto", "Gets harder"))) + T("about", "About")
    games = many(range(KINDS), 5, lambda i: f'<Button id="g{i}" class="Kind">{T(f"gt{i}", "KindText")}</Button>') + '<Panel class="Row">' + "".join(f'<Button id="{i}" class="Small">{W(t)}</Button>' for i, t in (("all", "ALL"), ("none", "NONE"), ("simple", "ONLY SIMPLE"), ("crazy", "ONLY CRAZY"))) + "</Panel>"
    adv = '<Panel class="Row"><Panel class="Col">' + "".join(row(f"a{i}", T(f"an{i}", "AdvName")) for i in range(ADVANCED // 2)) + '</Panel><Panel class="Col">' + "".join(row(f"a{i}", T(f"an{i}", "AdvName")) for i in range(ADVANCED // 2, ADVANCED)) + f'</Panel></Panel><Panel class="Row"><Button id="defaults" class="Small">{W("DEFAULTS")}</Button></Panel>'
    mods = W("PREVIEW: these may still change", "About Short") + many(range(MODS), 2, lambda i: f'<Button id="m{i}" class="Mod">{T(f"mt{i}", "ModText")}{T(f"mi{i}", "ModInfo")}</Button>')
    test = W("Only while the map is being made. To test one command: COMMANDS, NONE, then click it.", "About") + '<Panel class="Row">' + "".join(f'<Button id="t_{i}" class="Small">{W(t)}</Button>' for i, t in (("bots", "8 BOTS"), ("kick", "KICK BOTS"), ("floor", "GO TO FLOOR"), ("hole", "OPEN FLOOR"), ("win", "I WIN"))) + "</Panel>"
    pages = dict(play=play, games=games, adv=adv, mods=mods, test=test)
    keys = many(range(TILES), 6, lambda i: f'<Button id="k{i}" class="Key Off">{T(f"kt{i}", "KeyText")}</Button>')
    return f"""<root>
	<styles><include src="file://{{resources}}/styles/custom_game/colors.css" /></styles>
	<Panel class="Root">
		<Panel id="timer" class="Timer Off" hittest="false"><Panel class="Badge">{T("secs", "Secs")}</Panel><Panel class="Track"><Panel id="bar" class="Bar" /></Panel></Panel>
		<Panel id="order" class="Order Off" hittest="false"><Panel class="Chips">{chip(0)}{chip(1)}</Panel></Panel>
		<Panel id="quiz" class="Quiz Off" hittest="false">{T("question", "Question")}{many(range(4), 2, lambda i: f'<Panel class="Answer q{i}"><Label class="Letter" text="{"ABCD"[i]}" />{T(f"ans{i}", "AnswerText")}</Panel>')}</Panel>
		<Panel id="pad" class="Pad Off">{T("padtitle", "PadTitle")}{keys}</Panel>
		<Panel id="mine" class="Mine Off" hittest="false">{T("minetext", "MineText")}</Panel>
		<Panel id="big" class="Big Off" hittest="false">{T("bigtext", "BigText")}{T("bigsmall", "BigSmall")}</Panel>
		<Panel id="result" class="Result Off" hittest="false">{T("resulttext", "ResultText")}{T("why", "Why")}</Panel>
		<Panel id="state" class="State Off" hittest="false">{T("alive", "Alive")}{T("info", "Info")}</Panel>
		<Panel id="hint" class="Hint Off" hittest="false">{T("hinttext", "HintText")}</Panel>
		<Panel id="edge" class="Edge Off" hittest="false" />
		<Panel id="card" class="Card Off" hittest="false"><Label class="Title" text="COLORS" />{"".join(T(f"help{i}", "Help") for i in range(6))}<Label class="Help Switch" text="NOW PRESS E: see yourself from behind, or with your own eyes" />{T("way", "Help Switch")}</Panel>
		<Panel id="menu" class="Menu Off"><Panel class="Row Top"><Label class="Title" text="COLORS" />{"".join(f'<Button id="tab_{i}" class="Tab">{W(t)}</Button>' for i, t in TABS)}</Panel>
			{"".join(f'<Panel id="page_{i}" class="Page{" Off" if i != "play" else ""}">{pages[i]}</Panel>' for i, _ in TABS)}
			<Panel class="Row Bottom"><Button id="start" class="Go">{W("START")}</Button><Button id="end" class="Go Stop">{W("STOP")}</Button><Button id="close" class="Go Close">{W("CLOSE")}</Button></Panel>
		</Panel>
	</Panel>
</root>
"""
def style():
    hx = lambda c: "#%02x%02x%02x" % c; dark = {0, 2, 5}      # white letters on these, black on the others
    chips = "".join(f".Chip.c{i} {{ background-color: {hx(c)}; }}\n.Chip.c{i} Label {{ color: {'white' if i in dark else 'black'}; }}\n" for i, (_, c) in enumerate(COLORS))
    times = "".join(f".Bar.w{n} {{ width: {634 * n / BAR:.0f}px; }}\n" for n in range(BAR, -1, -1))
    soft = "transition-property: opacity, transform; transition-duration: 0.18s; transition-timing-function: ease-out;"; box = "background-color: #0b0d16ee; border-radius: 10px; border: 2px solid #ffffff30;"
    return f""".Root {{ width: 100%; height: 100%; }}
Label {{ font-family: Stratum2, 'Arial Unicode MS'; color: white; }}
.Row {{ flow-children: right; margin-top: 8px; }}
.Timer {{ horizontal-align: center; margin-top: 98px; flow-children: right; opacity: 1; transform: translateY(0px); {soft} }}
.Timer.Off {{ opacity: 0; transform: translateY(-40px); }}
.Badge {{ width: 92px; height: 48px; border-radius: 24px; background-color: #0b0d16; border: 3px solid #38ff6b; transition-property: border-color, background-color; transition-duration: 0.25s; }}
.Secs {{ horizontal-align: center; vertical-align: center; font-size: 30px; font-weight: bold; }}
.Track {{ vertical-align: center; width: 640px; height: 24px; margin-left: 10px; border-radius: 12px; background-color: #0b0d16e0; border: 3px solid #ffffff50; }}
.Bar {{ width: 634px; height: 18px; border-radius: 9px; background-color: #38ff6b; transition-property: width, background-color; transition-duration: 0.5s; transition-timing-function: linear; }}
.Timer.Hurry .Badge {{ border: 3px solid #ff3355; background-color: #8c1028; }}
.Timer.Hurry .Track {{ border: 3px solid #ff3355; }}
.Timer.Hurry .Bar {{ background-color: #ff3355; }}
{times}.Order {{ horizontal-align: center; margin-top: 162px; opacity: 1; transform: translateY(0px); {soft} }}
.Order.Off {{ opacity: 0; transform: translateY(-50px); }}
.Chips {{ horizontal-align: center; flow-children: right; }}
.Chip {{ margin: 0px 8px; padding: 8px 32px; border-radius: 12px; background-color: #10131fee; border: 3px solid white; }}
.Chip.Off {{ visibility: collapse; }}
.Word {{ font-size: 54px; font-weight: bold; }}
{chips}.Quiz {{ horizontal-align: center; margin-top: 250px; width: 900px; padding: 14px 20px; flow-children: down; {box} opacity: 1; {soft} }}
.Quiz.Off {{ opacity: 0; }}
.Question {{ horizontal-align: center; text-align: center; font-size: 34px; font-weight: bold; width: 100%; margin-bottom: 8px; }}
.Answer {{ width: 418px; margin: 0px 6px; padding: 6px 14px; flow-children: right; border-radius: 8px; }}
.q0 {{ background-color: #c31f2b; }}
.q1 {{ background-color: #2350d8; }}
.q2 {{ background-color: #a88a00; }}
.q3 {{ background-color: #17803a; }}
.Letter {{ font-size: 30px; font-weight: bold; margin-right: 14px; vertical-align: center; }}
.AnswerText {{ font-size: 27px; vertical-align: center; }}
.Pad {{ horizontal-align: center; vertical-align: center; margin-top: 60px; padding: 16px 24px 22px 24px; flow-children: down; {box} }}
.Pad.Off {{ visibility: collapse; }}
.Pad .Row {{ horizontal-align: center; }}
.PadTitle {{ horizontal-align: center; font-size: 34px; font-weight: bold; color: #ffd72e; }}
.Key {{ width: 120px; height: 90px; margin: 4px 7px; border-radius: 12px; background-color: #2f48c8; border: 3px solid #8fa2ff; }}
.Key:hover {{ background-color: #5a74ff; border: 3px solid white; }}
.Key.Used {{ opacity: 0.15; }}
.Key.Off {{ visibility: collapse; }}
.KeyText {{ horizontal-align: center; vertical-align: center; font-size: 46px; font-weight: bold; }}
.Mine {{ horizontal-align: center; margin-top: 256px; padding: 6px 22px; {box} opacity: 1; {soft} }}
.Mine.Off {{ opacity: 0; }}
.MineText {{ font-size: 32px; font-weight: bold; color: #ffd72e; }}
.Big {{ horizontal-align: center; margin-top: 330px; padding: 4px 36px 12px 36px; border-radius: 12px; background-color: #0b0d16b8; flow-children: down; opacity: 1; transform: scale3d(1, 1, 1); {soft} }}
.Big.Off {{ opacity: 0; transform: scale3d(1.8, 1.8, 1); }}
.BigText {{ horizontal-align: center; font-size: 110px; font-weight: bold; }}
.BigSmall {{ horizontal-align: center; font-size: 30px; }}
.Result {{ horizontal-align: center; vertical-align: center; margin-top: 260px; padding: 4px 26px 10px 26px; border-radius: 12px; background-color: #0b0d16b8; flow-children: down; opacity: 1; transform: translateY(0px); {soft} }}
.Result.Off {{ opacity: 0; transform: translateY(30px); }}
.ResultText {{ horizontal-align: center; font-size: 54px; font-weight: bold; color: #4dff76; }}
.Why {{ horizontal-align: center; font-size: 26px; }}
.Bad .ResultText {{ color: #ff4055; }}
.State {{ horizontal-align: right; vertical-align: center; margin-right: 30px; padding: 12px 22px; flow-children: down; {box} opacity: 1; transform: translateX(0px); {soft} }}
.State.Off {{ opacity: 0; transform: translateX(80px); }}
.Alive {{ font-size: 32px; font-weight: bold; horizontal-align: right; }}
.Info {{ font-size: 19px; color: #b9c0d8; horizontal-align: right; }}
.Hint {{ horizontal-align: center; vertical-align: bottom; margin-bottom: 170px; padding: 8px 20px; {box} opacity: 1; {soft} }}
.Hint.Off {{ opacity: 0; }}
.HintText {{ font-size: 23px; }}
.Edge {{ width: 100%; height: 100%; border: 16px solid #ff2040c0; opacity: 1; transition-property: opacity; transition-duration: 0.3s; }}
.Edge.Off {{ opacity: 0; }}
.Card {{ horizontal-align: left; vertical-align: center; margin-left: 30px; width: 500px; padding: 20px 24px; flow-children: down; {box} opacity: 1; transform: translateX(0px); {soft} }}
.Card.Off {{ opacity: 0; transform: translateX(-90px); }}
.Card .Switch {{ color: #ffd65a; margin-top: 10px; }}
.Title {{ font-size: 32px; font-weight: bold; color: #ffd72e; margin-right: 26px; vertical-align: center; }}
.Help {{ font-size: 21px; width: 100%; margin-top: 6px; }}
.Menu {{ horizontal-align: center; vertical-align: center; width: 1120px; height: 730px; padding: 24px 32px; {box} opacity: 1; }}
.Menu.Off {{ visibility: collapse; }}
.Top {{ margin-top: 0px; }}
.Bottom {{ vertical-align: bottom; }}
.Page {{ margin-top: 66px; flow-children: down; width: 100%; }}
.Page.Off {{ visibility: collapse; }}
.BtnText {{ horizontal-align: center; vertical-align: center; font-size: 23px; font-weight: bold; }}
.Tab {{ width: 160px; height: 50px; margin-right: 10px; border-radius: 8px; background-color: #1b2036; }}
.Tab:hover {{ background-color: #39436d; }}
.Tab.Off {{ visibility: collapse; }}
.Tab.On {{ background-color: #4a5bb5; }}
.OptName {{ width: 280px; font-size: 27px; vertical-align: center; }}
.AdvName {{ width: 210px; font-size: 21px; vertical-align: center; }}
.OptValue {{ width: 190px; font-size: 25px; font-weight: bold; text-align: center; vertical-align: center; color: #ffd72e; }}
.Col {{ width: 526px; flow-children: down; }}
.Col .OptValue {{ width: 150px; font-size: 21px; }}
.Turn {{ width: 58px; height: 50px; border-radius: 8px; background-color: #2a3150; }}
.Turn:hover {{ background-color: #4a5690; }}
.TurnText {{ horizontal-align: center; vertical-align: center; font-size: 32px; font-weight: bold; }}
.About {{ font-size: 21px; color: #b9c0d8; margin-top: 16px; width: 100%; height: 60px; }}
.About.Short {{ height: 30px; margin-top: 4px; }}
.Kind {{ width: 200px; height: 58px; margin-right: 10px; border-radius: 8px; background-color: #3a1620; border: 2px solid #803040; }}
.Kind.On {{ background-color: #14502a; border: 2px solid #38c765; }}
.Kind:hover {{ border: 2px solid white; }}
.KindText {{ horizontal-align: center; vertical-align: center; font-size: 19px; font-weight: bold; }}
.Small {{ width: 200px; height: 46px; margin-right: 10px; border-radius: 8px; background-color: #2a3150; }}
.Small:hover {{ background-color: #4a5690; }}
.Mod {{ width: 516px; height: 104px; margin-right: 12px; padding: 10px 18px; flow-children: down; border-radius: 8px; background-color: #1b2036; border: 2px solid #39436d; }}
.Mod.On {{ background-color: #14502a; border: 2px solid #38c765; }}
.Mod:hover {{ border: 2px solid white; }}
.ModText {{ font-size: 27px; font-weight: bold; }}
.ModInfo {{ font-size: 20px; color: #b9c0d8; }}
.Go {{ width: 210px; height: 60px; margin-right: 14px; border-radius: 8px; background-color: #1f9d46; }}
.Go:hover {{ background-color: #2cc95b; }}
.Go.Stop {{ background-color: #a82436; }}
.Go.Stop:hover {{ background-color: #d9334a; }}
.Go.Close {{ background-color: #2a3150; }}
.Go.Close:hover {{ background-color: #4a5690; }}
"""
