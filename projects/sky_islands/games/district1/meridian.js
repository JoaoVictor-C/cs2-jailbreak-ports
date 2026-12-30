// Shared, round-local puzzle. No client timers or per-player geometry.
const sky = MAP.meridian, puzzle = sky.puzzle;
let sequence, unlocked, nextSky, nextCall, callIndex, nextKey;
function resetMeridian(now) {
    sequence = 0;
    unlocked = [undefined, undefined];
    nextSky = now;
    nextCall = now+8;
    callIndex = 0;
    nextKey = new Map();
    for (const [tag,x,y,z] of puzzle.doors)
        for (const e of Entities.FindByName(tag)) e.Teleport({position:{x,y,z}});
}
function locks(men, now) {
    const order = [1,0,2];
    for (const {w,slot} of men) {
        if (w.IsNoclipping() || now<(nextKey.get(slot)??0) || !w.WasInputJustPressed(CSInputs.USE)) continue;
        const p = w.GetEyePosition(), a = w.GetEyeAngles();
        const yaw = a.yaw*Math.PI/180, pitch = a.pitch*Math.PI/180;
        const dx = Math.cos(yaw)*Math.cos(pitch);
        if (dx<.3) continue;
        for (let i=0;i<puzzle.keys.length;i++) {
            const stage = i<3 ? 0 : 1;
            if (unlocked[stage]!==undefined || (stage && unlocked[0]===undefined)) continue;
            const at = puzzle.keys[i], [x,y,z] = at, d = (x-p.x)/dx;
            if (d<=0 || d>112 || Math.abs(p.y+d*Math.sin(yaw)*Math.cos(pitch)-y)>24 ||
                Math.abs(p.z-d*Math.sin(pitch)-z)>27) continue;
            nextKey.set(slot,now+.24);
            const correct = stage ? i===4 : i===order[sequence];
            sequence = correct ? sequence+1 : 0;
            if (correct && (stage || sequence===order.length)) {
                unlocked[stage]=now;
                sequence=0;
                sound("door",at);
            } else sound(correct?"click":"no",at);
            break;
        }
    }
    for (const [i,t] of unlocked.entries()) {
        if (t===undefined || now-t>1.3) continue;
        const [tag,x,y,z]=puzzle.doors[i];
        for (const e of Entities.FindByName(tag))
            e.Move({position:{x,y:y+(i?-116:116)*smooth((now-t)/.85),z}});
    }
}
function meridian(men,now) {
    // Source 2 thinks before the first OnRoundStart during map activation.
    if (start===undefined) return;
    locks(men,now);
    if (now<nextSky) return;
    nextSky=now+.065;
    if (now>=nextCall) {
        const calls=[["brook",[-4340,440,72]],["finch",[1980,-740,210]],
                     ["swifts",[-4700,2450,425]],["escapement",[-1860,725,450]],
                     ["brook",[2700,-720,0]]];
        sound(...calls[callIndex++%calls.length]);
        nextCall=now+6+Math.random()*4;
    }
    const t=now-start;
    const phase=launch===undefined?0:smooth((now-launch)/22);
    const release=landed===undefined?0:smooth((now-landed)/1.4);
    for (const [i,[tag,kind,x,y,z,a]] of sky.scene.entries()) {
        const p={x,y,z}, angles={pitch:0,yaw:a,roll:0};
        const u=t+i*1.7;
        switch(kind) {
        case "hand": angles.roll=180-360*phase-90*release-(landed?6*(now-landed):0); break;
        case "orbit": angles.roll=t*3+phase*90; angles.yaw+=24*Math.sin(.11*t); break;
        case "inner": angles.roll=-5*t-90*phase; angles.pitch=32*Math.sin(.08*t); break;
        case "drift": p.z+=92*Math.sin(.085*u); p.x+=180*Math.sin(.055*u); angles.yaw+=t*.55; break;
        case "swift": {
            const f=t*.108+i*.043;
            p.x+=1880*Math.cos(f); p.y+=1330*Math.sin(f); p.z+=88*Math.sin(f*3);
            angles.yaw=Math.atan2(1330*Math.cos(f),-1880*Math.sin(f))*180/Math.PI;
            angles.roll=14+8*Math.sin(2*f); break;
        }
        case "down": {
            const k=(u%18)/18;
            p.z-=k*324; p.x+=42*Math.sin(8*k); p.y+=32*Math.sin(11*k);
            angles.roll=55*Math.sin(u); angles.yaw=u*40; break;
        }
        case "mist": p.y+=55*Math.sin(.33*u); p.z+=23*Math.sin(.65*u); break;
        case "spray": p.z-=((u*1.1)%1)*570; angles.roll=8*Math.sin(u); break;
        }
        for (const e of Entities.FindByName(tag)) e.Move({position:p,angles});
    }
}
