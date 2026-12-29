"""The screen of the chess game, in the way of chess.com: names and clocks over and under the board, list of moves on the right. The middle is empty: there you see the real board (3D), or the flat one (2D).
On the 3D board the middle of the screen counts (aimBoard in chess.js), so it fits every screen and fov."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import ui
CAM = dict(eye=(0, -290, 690), pitch=71)      # white's place, black has the same turned around
SQ, TOP, NM = 112, 92, 11        # size of a flat square, where the board begins, lines in the list
CAM4 = dict(eye=(0, -585, 425), pitch=5)      # in front of the standing frame
T, W = ui.T, ui.W
B = lambda i, t, c="CB": f'<Button id="{i}" class="{c}">{W(t, "CT")}</Button>'
def layout(play, adv, mods, tests):
    bar = lambda w: f'<Panel id="bar{w}" class="PBar PBar{w}"><Panel id="face{w}" class="Face"><Panel id="faceimg{w}" class="FaceImg" /></Panel><Panel class="PNames"><Panel class="PRow">{T(f"name{w}", "PName")}{T(f"info{w}", "PInfo")}</Panel><Panel class="PRow">{"".join(f"""<Panel id="cap{w}_{i}" class="Cap" />""" for i in range(15))}{T(f"plus{w}", "Plus")}</Panel></Panel><Panel id="clockbox{w}" class="Clock">{T(f"clock{w}", "ClockText")}</Panel></Panel>'
    flat = "".join('<Panel class="FRow">' + "".join(f'<Button id="q{r * 8 + c}" class="Q {"Dark" if (r + c) % 2 else "Light"}"><Panel class="D" hittest="false" /></Button>' for c in range(8)) + "</Panel>" for r in range(8))
    men = "".join(f'<Panel id="flatmx{i}" class="MX Gone" hittest="false"><Panel id="flatmy{i}" class="MY" hittest="false"><Panel id="flatmi{i}" class="MI" hittest="false" /></Panel></Panel>' for i in range(64))
    marks = "".join(f'<Label class="Co CoF CX{c}" text="{{s:co{c}}}" id="co{c}" hittest="false" />' for c in range(8)) + "".join(f'<Label class="Co CY{r}" text="{{s:ra{r}}}" id="ra{r}" hittest="false" />' for r in range(8))
    moves = "".join(f'<Panel id="ml{i}" class="MRow"><Label id="mn{i}" class="MNo" text="{{s:mn{i}}}" /><Label id="mw{i}" class="MMove" text="{{s:mw{i}}}" /><Label id="mb{i}" class="MMove" text="{{s:mb{i}}}" /></Panel>' for i in range(NM))
    pick = lambda n, items: '<Panel class="PickRow">' + "".join(f'<Button id="{n}{i}" class="Pick">{W(t, "PickT")}</Button>' for i, t in enumerate(items)) + "</Panel>"
    extra = f"""
		<Panel id="table" class="Table Off"><Panel class="Cols"><Panel class="Fill" hittest="false" />
			<Panel class="Mid" hittest="false">{bar(1)}
				<Panel id="flat" class="Flat Off"><Panel class="Rows">{flat}</Panel><Panel class="Men" hittest="false">{men}{marks}</Panel></Panel>{bar(0)}</Panel>
			<Panel class="Fill" hittest="false"><Panel id="side" class="Side"><Panel class="SHead">{T("opening", "SOpen")}{T("status", "SStat")}</Panel><Panel class="SList">{moves}</Panel>
				<Panel class="SBtns">{B("view", "2D / 3D")}{B("refit", "To the board")}{B("undo", "Take back")}</Panel><Panel class="SBtns">{B("draw", "Draw?")}{B("resign", "Resign")}</Panel><Panel class="SBtns">{B("leave", "Leave the table", "CB Wide")}</Panel>{W("YOUR HAND", "Small2")}<Panel class="SBtns Low">{B("g_wave", "Wave")}{B("g_point", "Point")}{B("g_fist", "Fist")}{B("g_drum", "Hurry")}</Panel></Panel></Panel></Panel>
			<Panel id="aim" class="Aim Off" hittest="false" />
			<Panel id="lobby" class="Pop Lobby Off"><Label class="PopTitle" text="Play" />{T("lobbytext", "PopText")}<Panel id="picks" class="Picks">{W("GAME", "Small2")}{pick("gm", ("Chess", "Checkers", "Reversi", "Four in a row"))}{W("AGAINST", "Small2")}{pick("vs", ("Player", "Beginner", "Easy", "Medium", "Hard"))}{W("TIME FOR EACH", "Small2")}{pick("tc", ("1 min", "3 min", "5 min", "10 min", "No clock"))}{W("BOARD", "Small2")}{pick("th", ("Green", "Wood", "Ice", "Neon", "Ruby"))}</Panel><Button id="play" class="Play">{W("Play", "PlayT")}</Button>{B("leave2", "Leave", "CB Wide")}</Panel>
			<Panel id="promo" class="Pop Promo Off"><Label class="PopTitle" text="Your pawn becomes" /><Panel class="PickRow">{"".join(f'<Button id="pr{i}" class="PrB"><Panel id="pi{i}" class="PrI" hittest="false" /></Button>' for i in range(4))}</Panel>{B("prno", "Back", "CB Wide")}</Panel>
			<Panel id="offer" class="Pop Offer Off">{T("offertext", "PopText")}<Panel class="PickRow">{B("yes", "Accept", "CB Yes")}{B("no", "Decline")}</Panel></Panel>
			<Panel id="over" class="Pop Over Off"><Panel class="OTop"><Panel id="overimg" class="OImg" />{T("overtitle", "OTitle")}{T("overwhy", "OWhy")}</Panel>{T("overinfo", "PopText")}<Button id="again" class="Play">{W("Rematch", "PlayT")}</Button><Panel class="PickRow">{B("look", "Look at the board")}{B("leave3", "Leave")}</Panel></Panel>
		</Panel>
		<Panel id="watch" class="Watch Off" hittest="false">{T("wa", "WName")}{T("wc", "WClock")}{T("wmove", "WMove")}{T("wd", "WClock")}{T("wb", "WName")}</Panel>"""
    return ui.layout("chess", "CHESS", play, adv, mods, extra, tests)
def style():
    pos = "".join(f".X{i} {{ transform: translateX({i * SQ}px); }}\n.Y{i} {{ transform: translateY({i * SQ}px); }}\n" for i in range(8)) + "".join(f".CX{i} {{ margin-left: {i * SQ + SQ - 19}px; }}\n.CY{i} {{ margin-top: {i * SQ + 3}px; }}\n" for i in range(8))
    img = "".join(f'.i{k}{s} {{ background-image: url("file://{{images}}/custom_game/chess/{k}{s}.png"); }}\n' for k in "pnbrqkdeov" for s in "wb"); M = 8 * SQ
    themes = "".join(f".T{i} .Light {{ background-color: {a}; }}\n.T{i} .Dark {{ background-color: {b}; }}\n" for i, (a, b) in enumerate((("#ebecd0", "#739552"), ("#f0d9b5", "#b58863"), ("#e3edf7", "#6f9dc4"), ("#3b2a63", "#1a1033"), ("#f3dcd8", "#a8404a")))) + "".join(f".T{i}.Plain .Light {{ background-color: {c}; }}\n" for i, c in enumerate(("#7fa15d", "#bf946c", "#7ca8cc", "#221642", "#b24c56")))
    return ui.style(f""".Table {{ width: 100%; height: 100%; opacity: 1; transition-property: opacity; transition-duration: 0.35s; }}
.Table.Off {{ visibility: collapse; }}
.Cols {{ width: 100%; height: 100%; flow-children: right; }}
.Fill {{ width: fill-parent-flow(1.0); height: 100%; }}
.Mid {{ width: {M}px; height: 100%; }}
.PBar {{ width: 100%; height: 66px; margin-top: 14px; padding: 6px 8px; flow-children: right; background-color: #262421; border-radius: 8px; }}
.PBar0 {{ margin-top: {TOP + M + 12}px; height: 64px; }}
.Face {{ width: 52px; height: 52px; border-radius: 6px; background-color: #4b4847; }}
.Face.White {{ background-color: #7a7672; }}
.FaceImg {{ width: 48px; height: 48px; horizontal-align: center; vertical-align: center; background-size: 100% 100%; background-repeat: no-repeat; }}
.PNames {{ width: fill-parent-flow(1.0); height: 100%; margin-left: 12px; flow-children: down; }}
.PRow {{ flow-children: right; height: 26px; }}
.PName {{ font-size: 22px; font-weight: bold; color: #ffffff; }}
.PInfo {{ font-size: 18px; color: #98959a; margin-left: 10px; margin-top: 3px; }}
.Cap {{ width: 24px; height: 24px; margin-right: -6px; background-size: 100% 100%; background-repeat: no-repeat; visibility: collapse; }}
.Cap.On {{ visibility: visible; }}
.Plus {{ font-size: 18px; color: #98959a; margin-left: 14px; }}
.Clock {{ width: 158px; height: 52px; border-radius: 6px; background-color: #3a3734; opacity: 0.75; }}
.Clock.Run {{ background-color: #ffffff; opacity: 1; }}
.Clock.Low {{ background-color: #c8372d; opacity: 1; }}
.Clock.None {{ visibility: collapse; }}
.ClockText {{ horizontal-align: right; vertical-align: center; margin-right: 14px; font-size: 34px; font-weight: bold; color: #b8b5b2; }}
.Run .ClockText {{ color: #262421; }}
.Low .ClockText {{ color: #ffffff; }}
.Side {{ width: 100%; max-width: 400px; height: {M}px; margin-top: {TOP}px; margin-left: 18px; margin-right: 12px; padding: 16px; flow-children: down; background-color: #262421; border-radius: 8px; }}
.SHead {{ width: 100%; height: 84px; flow-children: down; }}
.SOpen {{ font-size: 23px; font-weight: bold; color: #ffffff; }}
.SStat {{ font-size: 20px; color: #a9d66c; margin-top: 6px; }}
.SList {{ width: 100%; height: 498px; flow-children: down; background-color: #1f1d1b; border-radius: 6px; padding: 8px 0px; }}
.MRow {{ width: 100%; height: 41px; padding: 6px 12px; flow-children: right; }}
.MRow.Odd {{ background-color: #2b2927; }}
.MNo {{ width: 50px; font-size: 20px; color: #8a8784; }}
.MMove {{ width: 116px; padding: 2px 8px; font-size: 21px; font-weight: bold; color: #cfcdca; border-radius: 4px; }}
.MMove.Now {{ background-color: #484644; color: #ffffff; }}
.Low .CB {{ height: 42px; }}
.Low {{ margin-top: 4px; }}
.SBtns {{ width: 100%; margin-top: 10px; flow-children: right; }}
.CB {{ width: fill-parent-flow(1.0); height: 50px; margin: 0px 4px; border-radius: 6px; background-color: #3d3a37; }}
.CB:hover {{ background-color: #55514d; }}
.CB.Off {{ visibility: collapse; }}
.CB.Yes {{ background-color: #81b64c; }}
.CB.Yes:hover {{ background-color: #a3d160; }}
.CB.Sure {{ background-color: #c8372d; }}
.CB.Wide {{ width: 100%; margin: 10px 0px 0px 0px; }}
.CT {{ horizontal-align: center; vertical-align: center; font-size: 20px; font-weight: bold; color: #e6e4e1; }}
.Small2 {{ font-size: 16px; font-weight: bold; color: #98959a; letter-spacing: 1px; margin-top: 10px; }}
.Flat {{ width: {M}px; height: {M}px; margin-top: {TOP}px; opacity: 1; transition-property: opacity; transition-duration: 0.25s; }}
.Flat.Off {{ visibility: collapse; }}
.Rows {{ flow-children: down; }}
.FRow {{ flow-children: right; height: {SQ}px; }}
.Q {{ width: {SQ}px; height: {SQ}px; }}
.Men {{ width: {M}px; height: {M}px; }}
.MX {{ width: {SQ}px; height: {M}px; }}
.MY {{ width: {SQ}px; height: {SQ}px; }}
.MX, .MY {{ transition-property: transform; transition-duration: 0.18s; transition-timing-function: ease-in-out; }}
.Aim {{ width: 12px; height: 12px; horizontal-align: center; vertical-align: center; border-radius: 50%; background-color: #ffffff; border: 2px solid #000000c0; }}
.Aim.Off {{ visibility: collapse; }}
.MX.Gone {{ visibility: collapse; }}
.MI {{ width: {SQ}px; height: {SQ}px; background-size: 100% 100%; background-repeat: no-repeat; }}
.Co {{ font-size: 19px; font-weight: bold; margin-left: 5px; color: #4b4847; }}
.CoF {{ margin-top: {M - 25}px; }}
.D {{ width: 34%; height: 34%; horizontal-align: center; vertical-align: center; border-radius: 50%; background-color: #00000000; }}
.Dot .D {{ background-color: #1010104a; }}
.Ring .D {{ width: 94%; height: 94%; border: 9px solid #1010104a; }}
.Flat .Q.Last {{ background-color: #f5f682; }}
.Flat .Q.Sel {{ background-color: #e9ea3c; }}
.Flat .Q.Check {{ background-color: #eb4a3f; }}
.Q:hover {{ border: 5px solid #ffffffb0; }}
.Pop {{ horizontal-align: center; vertical-align: center; width: 560px; padding: 24px 28px; flow-children: down; background-color: #262421f8; border-radius: 12px; border: 1px solid #ffffff20; box-shadow: #000000c0 0px 10px 50px 10px; opacity: 1; transform: translateY(0px); SOFT }}
.Pop.Off {{ visibility: collapse; opacity: 0; transform: translateY(40px); }}
.PopTitle {{ horizontal-align: center; font-size: 34px; font-weight: bold; color: #ffffff; }}
.PopText {{ horizontal-align: center; font-size: 21px; color: #c3c0bd; margin-top: 8px; text-align: center; }}
.Picks {{ width: 100%; flow-children: down; }}
.Picks.Off {{ visibility: collapse; }}
.PickRow {{ width: 100%; margin-top: 8px; flow-children: right; }}
.Pick {{ width: fill-parent-flow(1.0); height: 52px; margin: 0px 3px; border-radius: 6px; background-color: #3d3a37; border: 2px solid #3d3a37; }}
.Pick:hover {{ background-color: #55514d; }}
.Pick.On {{ border: 2px solid #81b64c; background-color: #31421f; }}
.PickT {{ horizontal-align: center; vertical-align: center; font-size: 18px; font-weight: bold; color: #e6e4e1; }}
.Play {{ width: 100%; height: 76px; margin-top: 20px; border-radius: 10px; background-color: #81b64c; border-bottom: 5px solid #45753c; }}
.Play:hover {{ background-color: #a3d160; }}
.PlayT {{ horizontal-align: center; vertical-align: center; font-size: 34px; font-weight: bold; color: #ffffff; text-shadow: 0px 2px 2px 1.0 #00000060; }}
.Promo {{ width: 560px; }}
.PrB {{ width: fill-parent-flow(1.0); height: 126px; margin: 4px; border-radius: 8px; background-color: #739552; }}
.PrB:hover {{ background-color: #f5f682; }}
.PrI {{ width: 112px; height: 112px; horizontal-align: center; vertical-align: center; background-size: 100% 100%; background-repeat: no-repeat; }}
.Offer {{ width: 460px; vertical-align: center; }}
.Over {{ width: 460px; padding: 0px 0px 22px 0px; }}
.Over .Play {{ width: 400px; horizontal-align: center; }}
.Over .PickRow {{ width: 400px; horizontal-align: center; }}
.OTop {{ width: 100%; height: 190px; border-radius: 12px 12px 0px 0px; background-color: #4b4847; flow-children: down; }}
.Won .OTop {{ background-color: #81b64c; }}
.OImg {{ width: 84px; height: 84px; margin-top: 8px; horizontal-align: center; background-size: 100% 100%; background-repeat: no-repeat; }}
.OTitle {{ horizontal-align: center; font-size: 38px; font-weight: bold; color: #ffffff; }}
.OWhy {{ horizontal-align: center; font-size: 21px; color: #ffffffd0; }}
.Watch {{ horizontal-align: center; margin-top: 92px; padding: 10px 22px; flow-children: right; background-color: #262421e0; border-radius: 10px; opacity: 1; SOFT }}
.Watch.Off {{ opacity: 0; }}
.WName {{ font-size: 24px; font-weight: bold; width: 230px; text-align: center; }}
.WClock {{ font-size: 28px; font-weight: bold; width: 90px; text-align: center; color: #a9d66c; }}
.WMove {{ font-size: 28px; font-weight: bold; width: 150px; text-align: center; color: #ffd72e; }}
{themes}{img}{pos}""")
