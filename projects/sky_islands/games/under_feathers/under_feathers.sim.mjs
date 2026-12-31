import fs from "node:fs";
import assert from "node:assert/strict";
const dir=(process.env.GAMES_OUT ?? "C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive/content/csgo_addons/jail_sky_games")+"/maps/scripts/";
const read=n=>fs.readFileSync(dir+n+".js","utf8");
for (const n of ["casino","gartic","maze","roulette","city","sanctuary"]) {
    const source=read("uf_"+n);
    new Function(source.replace(/^import .*$/gm,""));
    if (["city","sanctuary"].includes(n)) {
        assert.match(source,/insideCity\(/);
        continue;
    }
    const at=s=>JSON.parse(s.match(/^const O = (\[.*?\])/m)[1]);
    assert.deepEqual(at(source),at(read("d2_"+n)).map((a,i)=>a+[6200,800,-1936][i]));
    for(const [x,y,z] of JSON.parse(source.match(/HUB = (\[\[.*?\]\])/)[1]))
        assert(x>2400 && x<10000 && y>-2400 && y<4000 && z<-1600);
}
console.log("6 scripts and translated street exits OK");

process.env.DEEP_JOINED="1";
await import("../district2/district2.sim.mjs");
