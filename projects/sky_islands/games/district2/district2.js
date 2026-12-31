import { Instance, Console, Entities, CSMoveType, CSInputs } from "cs_script/point_script";
const MAP = /*MAPDATA*/{};
// The joined map puts the place of the city here (under_feathers/build_under_feathers.py).
const ORIGIN = [0,0,0];
const doors = MAP.doors.map(d => ({...d, open:0, until:0}));
const rides = new Map(), dead = new Map();
const zero = {x:0,y:0,z:0};
function release(w) {
    if (w?.IsValid() && !w.IsNoclipping()) w.SetMoveType(CSMoveType.WALK);
    rides.delete(w);
}
function swing(d, open) {
    d.open=open;
    const [x,y,z]=d.at.map((a,i)=>a+(d.to[i]-a)*open+ORIGIN[i]);
    for (const e of Entities.FindByName(d.name)) e.Move({position:{x,y,z}});
}
function reset() {
    for (const w of rides.keys()) release(w);
    for (const d of doors) { d.until=0; swing(d,0); }
    dead.clear();
    for (const [k,v] of Object.entries({mp_freezetime:0, mp_friendlyfire:false, mp_solid_teammates:0,
        mp_autoteambalance:false, mp_limitteams:0, mp_buytime:0, mp_roundtime:60,
        mp_ignore_round_win_conditions:true, sv_falldamage_scale:0, mp_give_player_c4:false}))
        Console.SetConvar(k,v);
}
// Two barred doors at the foot of the guard stairs. A guard opens them by walking up to them,
// from both sides. While somebody stands in the opening they stay open, so nobody is stuck in the bars.
// Without a human guard on the server everybody may pass, for tests, like the armory of District 1.
function gates(men, now, dt) {
    const alone=!Instance.GetAllPlayerControllers().some(c =>
        c?.IsConnected() && !c.IsBot() && c.GetPlayerPawn()?.GetTeamNumber()===3);
    for (const d of doors) {
        for (const {x,y,z,team} of men) {
            const far=Math.hypot(x-d.at[0],y-d.at[1]);
            if (z<-20 || z>120) continue;
            const inside=far<64 && Math.abs((x-d.at[0])*d.way[0]+(y-d.at[1])*d.way[1])<22;
            if (far<120 && (alone || team===3) || inside && d.open>0) d.until=now+1;
        }
        const open=Math.max(0,Math.min(1,d.open+(now<d.until ? dt : -dt)/.4));
        if (open!==d.open) swing(d,open);
    }
}
let last=0;
function tick() {
    const now=Instance.GetGameTime(), men=[];
    Instance.SetNextThink(now+.015);
    for (const c of Instance.GetAllPlayerControllers()) {
        const w=c?.GetPlayerPawn();
        if (!w?.IsValid() || !c.IsConnected() || w.GetTeamNumber()<2) continue;
        if (!w.IsAlive()) {
            if (rides.has(w)) release(w);
            if (!dead.has(w)) dead.set(w,now);
            if (now-dead.get(w)>3) { dead.delete(w); w.Reset(); }
            continue;
        }
        dead.delete(w);
        if (w.IsNoclipping()) { rides.delete(w); continue; }
        const {x,y,z}=w.GetAbsOrigin();
        men.push({x,y,z,team:w.GetTeamNumber()});
        if (z < -420) {
            const [x,y,z]=MAP.starts[c.GetPlayerSlot()%MAP.starts.length];
            w.Teleport({position:{x,y,z},velocity:zero});
        }
        if (Math.abs(x-268)<98 && Math.abs(y)<96 &&
            (Math.abs(z-704)<12 || Math.abs(z-2000)<12) &&
            w.WasInputJustPressed(CSInputs.USE) && !rides.has(w)) {
            rides.set(w,{start:now,up:z<1000});
            w.SetMoveType(CSMoveType.NONE);
        }
        const ride=rides.get(w);
        if (ride) {
            const t=Math.min(1,(now-ride.start)/18);
            const f=t*t*(3-2*t);
            w.Teleport({position:{x:t===1 && ride.up ? 354 : 268,y:0,z:708+1296*(ride.up?f:1-f)},velocity:zero});
            if (t===1) release(w);
        }
    }
    gates(men,now,Math.min(.1,now-last));
    last=now;
}
Instance.SetThink(tick);
Instance.SetNextThink(Instance.GetGameTime());
Instance.OnActivate(reset);
Instance.OnRoundStart(reset);
Instance.OnScriptReload({after:reset});
