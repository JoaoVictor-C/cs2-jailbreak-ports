import { Instance, Console, CSMoveType, CSInputs } from "cs_script/point_script";
const MAP = /*MAPDATA*/{};
const rides = new Map(), dead = new Map();
const zero = {x:0,y:0,z:0};
function release(w) {
    if (w?.IsValid() && !w.IsNoclipping()) w.SetMoveType(CSMoveType.WALK);
    rides.delete(w);
}
function reset() {
    for (const w of rides.keys()) release(w);
    dead.clear();
    for (const [k,v] of Object.entries({mp_freezetime:0, mp_friendlyfire:false, mp_solid_teammates:0,
        mp_autoteambalance:false, mp_limitteams:0, mp_buytime:0, mp_roundtime:60,
        mp_ignore_round_win_conditions:true, sv_falldamage_scale:0, mp_give_player_c4:false}))
        Console.SetConvar(k,v);
}
function tick() {
    const now=Instance.GetGameTime();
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
}
Instance.SetThink(tick);
Instance.SetNextThink(Instance.GetGameTime());
Instance.OnActivate(reset);
Instance.OnRoundStart(reset);
Instance.OnScriptReload({after:reset});
