// The stadium: football, volleyball and ice hockey on the same field. sport.js = teams, clock, goals, podium for all of them. football.js = the ball with the physics of CS2. court.js = the ball and the puck that the script moves. Places come from build_stadium.py.
import { Instance, Console, Entities, CSInputs, CSDamageTypes, CSDamageFlags, CSGearSlot, CSMoveType, CustomCameraMode } from "cs_script/point_script";

const GAME = "stadium", MAP = /*MAPDATA*/{};
const DEBUG = true;             // tab TEST, bots, dead players come back
const O = [0, 0, 0];            // middle of the field. The final map moves it
const PLAY = [["sport", "Sport", ["football", "volleyball", "hockey"]], ["mode", "Mode", ["match", "golden goal", "penalties"]], ["minutes", "Minutes", ["2", "3", "5", "8"], "3"], ["goals", "Goals to win", ["3", "5", "7", "10", "15", "no limit"], "5"], ["teams", "Teams", ["mixed", "by place in room"]], ["damage", "Losers: damage", ["none", "25", "50", "deadly"]]];
const ADV = [["keeper", "Goalkeeper", ["auto", "players", "seraph", "none"]], ["skill", "Seraph", ["easy", "normal", "hard"], "normal"], ["power", "Shot power", ["weak", "normal", "strong"], "normal"], ["curve", "Curved shots", ["on", "off"]], ["header", "Headers", ["on", "off"]], ["glow", "Teams glow", ["on", "off"]], ["ice", "Ice (hockey)", ["normal", "more grip", "slippery"]], ["aim", "Aim", ["line and ring", "only the ring", "line, only alone", "off"]], ["size", "Volleyball size", ["normal", "big", "huge", "giant"]], ["view", "View", ["own eyes", "from behind"]], ["count", "Countdown", ["3", "5"]]];
const MODS = [["moon", "MOON", "everybody jumps high and lands late"], ["two", "TWO BALLS", "football and hockey: two at the same time"], ["bouncy", "BOUNCY WALLS", "the ball comes back faster from the glass"]];
/*INCLUDE ../core.js*/
/*INCLUDE sport.js*/
/*INCLUDE football.js*/
/*INCLUDE aimline.js*/
/*INCLUDE volley.js*/
/*INCLUDE court.js*/
sport = sports.football;
const ABOUT = { football: "Red against blue.", volleyball: "Three touches, then over the net. Alone you play against the seraph.", hockey: "Everybody slides. Run into the puck to take it." };
const game_ = {
    near: p => Math.abs(p.at[0]) < 1700 && Math.abs(p.at[1]) < 1500 && Math.abs(p.at[2]) < 1200, about: () => lobbyNames() + (penalties() ? "Five shots each, the keeper catches with E." : ABOUT[options.play.sport] + (options.play.mode === "golden goal" ? " The first one wins." : "")), get help() { return sport.help; },
    start, stop, locked: key => running() && ["sport", "mode", "teams", "minutes"].includes(key),
    changed: key => { if (key === "sport") setSport(); if (key === "two" && running() && !penalties()) for (const p of active()) hint(p, "From the next kick off", 3); },
    abort: () => { for (const p of people.values()) p.gone = false; close(); }, reset: () => { if (running()) return; forgetSent(); visible("glass", true); setSport(); light(WHITE, 1); },
    spawned: p => { if (playing(p)) { game.list = game.list.filter(q => q !== p); safely("glow", () => p.pawn.Unglow()); } }, left: p => { p.gone = true; sport.left?.(p); },
    tick: { clock: runClock, borders: runBorders, gates: runGates, ball: dt => sport.run(dt), aim: runAim, seraphs: runSeraphs, view: () => { for (const p of players) if (!p.bot && (p.camera ?? 0) < 2) camera(p, playing(p) && options.adv.view === "from behind" ? 1 : 0); }, screens: runScreens },
    tests: { mine: p => sport.toMe(p, aim(p)), red: () => scored(0, undefined), blue: () => scored(1, undefined), short: () => { game.clock = Math.min(game.clock, 10); } },
};
run();
