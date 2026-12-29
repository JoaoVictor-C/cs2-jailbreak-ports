"""Screens that every game after Colors shares: menu with tabs, help card, big words, hints. The texts come from the script (core.js). A game adds its own panels and css.
    layout(name, title, play, adv, mods, extra)   style(extra)"""
import re
ALLOWED = dict(Panel="id class hittest", Label="id class hittest text", Image="id class hittest src languages", Button="id class")        # from client.dll. Anything else (style=, hittest on a Button) and CS2 throws the WHOLE screen away: no menu, no buttons
def checked(xml):
    """stops the build when CS2 would not accept the screen: the compiler says nothing about it"""
    for tag, rest in re.findall(r'<(\w+)((?:\s+[\w-]+="[^"]*")*)\s*/?>', re.sub(r"<styles>.*?</styles>", "", xml, flags=re.S)):
        if tag == "root": continue
        bad = set(re.findall(r'([\w-]+)="', re.sub(r'"[^"]*"', '""', rest))) - set(ALLOWED.get(tag, "").split()); assert tag in ALLOWED and not bad, f"CS2 does not accept <{tag}{rest}>: {bad or 'type'}"
    return xml
def plain(xml): return re.sub(r'(<Label[^>]* text="[^"{]*[^\W\d_][^"{]*)"', '\\1\u00a0"', xml)        # the same as `plain` in core.js: CS2 does not translate it by accident
T = lambda i, c: f'<Label id="{i}" class="{c}" text="{{s:{i}}}" />'
W = lambda t, c="BtnText": f'<Label class="{c}" text="{t}" />'
def layout(name, title, play, adv, mods, extra="", tests=(), room=False):
    """play, adv, mods = how many lines. room = the game has a waiting room: a button locks it"""
    row = lambda i, n: f'<Panel class="Row">{T(n, "OptName")}<Button id="{i}_less" class="Turn">{W("-", "TurnText")}</Button>{T(i, "OptValue")}<Button id="{i}_more" class="Turn">{W("+", "TurnText")}</Button></Panel>'
    many = lambda n, k, f: "".join('<Panel class="Row">' + "".join(f(i) for i in range(a, min(n, a + k))) + "</Panel>" for a in range(0, n, k)); half = (adv + 1) // 2
    pages = dict(play="".join(row(f"p{i}", f"pn{i}") for i in range(play)) + T("about", "About"),
        adv='<Panel class="Row"><Panel class="Col">' + "".join(row(f"a{i}", f"an{i}") for i in range(half)) + '</Panel><Panel class="Col">' + "".join(row(f"a{i}", f"an{i}") for i in range(half, adv)) + f'</Panel></Panel><Panel class="Row"><Button id="defaults" class="Small">{W("DEFAULTS")}</Button></Panel>',
        mods=many(mods, 2, lambda i: f'<Button id="m{i}" class="Mod">{T(f"mt{i}", "ModText")}{T(f"mi{i}", "ModInfo")}</Button>'),
        test=W("Only while the map is being made.", "About") + many(len(tests), 5, lambda i: f'<Button id="t_{tests[i][0]}" class="Small">{W(tests[i][1])}</Button>'))
    lock = f'<Button id="lock" class="Go Lock">{T("locktext", "BtnText")}</Button>' if room else ""
    return f"""<root>
	<styles><include src="file://{{resources}}/styles/custom_game/{name}.css" /></styles>
	<Panel class="Root">
		{extra}
		<Panel id="big" class="Big Off" hittest="false">{T("bigtext", "BigText")}{T("bigsmall", "BigSmall")}</Panel>
		<Panel id="result" class="Result Off" hittest="false">{T("resulttext", "ResultText")}{T("why", "Why")}</Panel>
		<Panel id="hint" class="Hint Off" hittest="false">{T("hinttext", "HintText")}</Panel>
		<Panel id="edge" class="Edge Off" hittest="false" />
		<Panel id="card" class="Card Off" hittest="false"><Label class="Title" text="{title}" />{"".join(T(f"help{i}", "Help") for i in range(6))}<Label class="Help Switch" text="NOW PRESS E: see yourself from behind, or with your own eyes" />{T("way", "Help Switch")}</Panel>
		<Panel id="menu" class="Menu Off"><Panel class="Row Top"><Label class="Title" text="{title}" />{"".join(f'<Button id="tab_{i}" class="Tab">{W(t)}</Button>' for i, t in (("play", "PLAY"), ("adv", "ADVANCED"), ("mods", "MODIFIERS"), ("test", "TEST")))}</Panel>
			{"".join(f'<Panel id="page_{i}" class="Page{" Off" if i != "play" else ""}">{q}</Panel>' for i, q in pages.items())}
			<Panel class="Row Bottom"><Button id="start" class="Go">{W("START")}</Button><Button id="end" class="Go Stop">{W("STOP")}</Button>{lock}<Button id="close" class="Go Close">{W("CLOSE")}</Button></Panel>
		</Panel>
	</Panel>
</root>
"""
SOFT = "transition-property: opacity, transform; transition-duration: 0.18s; transition-timing-function: ease-out;"; BOX = "background-color: #0b0d16ee; border-radius: 10px; border: 2px solid #ffffff30;"
BASE = """.Root { width: 100%; height: 100%; }
Label { font-family: Stratum2, 'Arial Unicode MS'; color: white; }
.Row { flow-children: right; margin-top: 8px; }
.Big { horizontal-align: center; margin-top: 330px; padding: 4px 36px 12px 36px; border-radius: 12px; background-color: #0b0d16b8; flow-children: down; opacity: 1; transform: scale3d(1, 1, 1); SOFT }
.Big.Off { opacity: 0; transform: scale3d(1.8, 1.8, 1); }
.BigText { horizontal-align: center; font-size: 110px; font-weight: bold; }
.BigSmall { horizontal-align: center; font-size: 30px; }
.Result { horizontal-align: center; vertical-align: center; margin-top: 260px; padding: 4px 26px 10px 26px; border-radius: 12px; background-color: #0b0d16b8; flow-children: down; opacity: 1; transform: translateY(0px); SOFT }
.Result.Off { opacity: 0; transform: translateY(30px); }
.ResultText { horizontal-align: center; font-size: 54px; font-weight: bold; color: #4dff76; }
.Why { horizontal-align: center; font-size: 26px; }
.Bad .ResultText { color: #ff4055; }
.Hint { horizontal-align: center; vertical-align: bottom; margin-bottom: 170px; padding: 8px 20px; BOX opacity: 1; SOFT }
.Hint.Off { opacity: 0; }
.HintText { font-size: 23px; }
.Edge { width: 100%; height: 100%; border: 16px solid #ff2040c0; opacity: 1; transition-property: opacity; transition-duration: 0.3s; }
.Edge.Off { opacity: 0; }
.Card { horizontal-align: left; vertical-align: center; margin-left: 30px; width: 500px; padding: 20px 24px; flow-children: down; BOX opacity: 1; transform: translateX(0px); SOFT }
.Card.Off { opacity: 0; transform: translateX(-90px); }
.Card .Switch { color: #ffd65a; margin-top: 10px; }
.Title { font-size: 32px; font-weight: bold; color: #ffd72e; margin-right: 26px; vertical-align: center; }
.Help { font-size: 21px; width: 100%; margin-top: 6px; }
.Menu { horizontal-align: center; vertical-align: center; width: 1160px; height: 690px; padding: 24px 32px; BOX opacity: 1; }
.Menu.Off { visibility: collapse; }
.Top { margin-top: 0px; }
.Bottom { vertical-align: bottom; }
.Page { margin-top: 66px; flow-children: down; width: 100%; }
.Page.Off { visibility: collapse; }
.BtnText { horizontal-align: center; vertical-align: center; font-size: 23px; font-weight: bold; }
.Tab { width: 160px; height: 50px; margin-right: 10px; border-radius: 8px; background-color: #1b2036; }
.Tab:hover { background-color: #39436d; }
.Tab.Off { visibility: collapse; }
.Tab.On { background-color: #4a5bb5; }
.OptName { width: 300px; font-size: 27px; vertical-align: center; }
.OptValue { width: 220px; font-size: 25px; font-weight: bold; text-align: center; vertical-align: center; color: #ffd72e; }
.Col { width: 546px; flow-children: down; }
.Col .OptName { width: 230px; font-size: 21px; }
.Col .OptValue { width: 150px; font-size: 21px; }
.Turn { width: 58px; height: 50px; border-radius: 8px; background-color: #2a3150; }
.Turn:hover { background-color: #4a5690; }
.TurnText { horizontal-align: center; vertical-align: center; font-size: 32px; font-weight: bold; }
.About { font-size: 21px; color: #b9c0d8; margin-top: 16px; width: 100%; height: 60px; }
.Small { width: 200px; height: 46px; margin-right: 10px; border-radius: 8px; background-color: #2a3150; }
.Small:hover { background-color: #4a5690; }
.Mod { width: 530px; height: 104px; margin-right: 12px; padding: 10px 18px; flow-children: down; border-radius: 8px; background-color: #1b2036; border: 2px solid #39436d; }
.Mod.On { background-color: #14502a; border: 2px solid #38c765; }
.Mod:hover { border: 2px solid white; }
.ModText { font-size: 27px; font-weight: bold; }
.ModInfo { font-size: 20px; color: #b9c0d8; }
.Go { width: 210px; height: 60px; margin-right: 14px; border-radius: 8px; background-color: #1f9d46; }
.Go:hover { background-color: #2cc95b; }
.Go.Stop { background-color: #a82436; }
.Go.Stop:hover { background-color: #d9334a; }
.Go.Lock { background-color: #a8761c; }
.Go.Lock:hover { background-color: #d99a2b; }
.Go.Close { background-color: #2a3150; }
.Go.Close:hover { background-color: #4a5690; }
"""
def clean(css):
    """no text-shadow: CS2 draws the blur of animated text cut off and too low, a grey box under the letters (João, 2026-12-28). A dark plate behind the text does the same job"""
    css = re.sub(r"\s*text-shadow:[^;}]*;", "", css); return css + LOOK if ".Turn {" in css and LOOK not in css else css
# the settings menu in the style of the book on the desk (João, 2026-12-29). The same for every game, so it comes last and wins. Solid: the bright pages must not shine through. A line stays 58 high, climb and stadium have no room for more
LOOK = """.Menu { background-color: gradient(linear, 0% 0%, 0% 100%, from(#232c5cff), to(#0f1433ff)); border: 4px solid #d9a441; border-radius: 6px; }
.Menu .Title { font-size: 36px; letter-spacing: 2px; color: #ffdf94; }
.Menu .Tab { border-radius: 4px; background-color: #ffffff12; border: 1px solid #d9a44160; }
.Menu .Tab:hover { background-color: #ffffff2a; }
.Menu .Tab.On { background-color: gradient(linear, 0% 0%, 0% 100%, from(#ffdc8c), to(#d79a35)); border: 1px solid #fff0c0; }
.Menu .Tab.On .BtnText { color: #1c2350; }
#page_play .Row, .Col .Row { width: 100%; margin-top: 4px; padding-bottom: 3px; border-bottom: 1px solid #d9a44138; }
#page_play .OptName { width: fill-parent-flow(1); }
.Col .OptName, .Col .AdvName { width: fill-parent-flow(1); }
#page_play .OptValue { width: 380px; }
.Menu .OptName, .Menu .AdvName { color: #f3ead6; }
.Menu .OptValue { color: #ffdf94; }
.Menu .Turn { height: 50px; border-radius: 25px; background-color: gradient(linear, 0% 0%, 0% 100%, from(#ffdc8c), to(#c98a2b)); }
.Menu .Turn:hover { background-color: #fff0c0; }
.Menu .TurnText { color: #1c2350; }
.Menu .About, .Menu .ModInfo { color: #c9c4d6; }
.Menu .Small { border-radius: 4px; background-color: #ffffff12; border: 1px solid #d9a44180; }
.Menu .Small:hover { background-color: #ffffff2a; }
.Menu .Mod { border-radius: 4px; background-color: #ffffff0c; border: 2px solid #d9a44150; }
.Menu .Mod.On { background-color: #1c5a35; border: 2px solid #7fe39a; }
.Menu .Mod:hover { border: 2px solid #ffdf94; }
.Menu .Go { border-radius: 4px; }
.Menu .Go.Close { background-color: #ffffff1c; border: 1px solid #d9a44180; }
.Menu .Go.Close:hover { background-color: #ffffff38; }
"""
def style(extra=""): return (BASE + extra).replace("SOFT", SOFT).replace("BOX", BOX)
def survive(unit):
    """the line on top of the games of survive.js: lives, how many are left, one number. Returns (extra, css)"""
    return f'<Panel id="run" class="Run Off" hittest="false">{T("hearts", "Hearts")}<Panel class="Mid">{T("left", "Left")}{T("own", "Own")}</Panel><Panel class="PaceBox">{T("pace", "Pace")}<Label class="PaceText" text="{unit}" /></Panel></Panel>', """.Run { horizontal-align: center; margin-top: 96px; padding: 8px 20px; flow-children: right; BOX opacity: 1; transform: translateY(0px); SOFT }
.Run.Off { opacity: 0; transform: translateY(-70px); }
.Hearts { width: 150px; font-size: 32px; font-weight: bold; color: #ff6a7c; vertical-align: center; }
.Mid { width: 300px; flow-children: down; vertical-align: center; }
.Left { horizontal-align: center; font-size: 27px; font-weight: bold; }
.Own { horizontal-align: center; font-size: 21px; color: #b9c0d8; }
.PaceBox { width: 150px; flow-children: down; vertical-align: center; }
.Pace { horizontal-align: right; font-size: 32px; font-weight: bold; color: #ffd86a; }
.PaceText { horizontal-align: right; font-size: 14px; color: #b9c0d8; }
"""
