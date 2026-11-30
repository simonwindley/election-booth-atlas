import { createRequire } from 'module'; import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const d = JSON.parse(fs.readFileSync('latest_0953.json'));
const b = await chromium.launch(); const p = await b.newPage();
await p.goto('http://localhost:8765/index_dbg.html?debug#dash', { waitUntil: 'networkidle' }); await p.waitForTimeout(9000);
const r = await p.evaluate(async (d) => { const A = window.__atlas; A.loadLive(d); await new Promise(r => setTimeout(r, 3000));
 const out = { types: [typeof A.tcpShares] }; const rows = [];
 for (const [cid, lc] of Object.entries(d.contests)) {
   const cands = new Map(lc.candidates.map(c => [c.candidate_id, c])); const pair = lc.tcp_pair || []; if (pair.length !== 2) continue;
   const parties = pair.map(k => A.grpParty(cands.get(k).party)); if (!(parties.includes('ALP') && parties.includes('COAL'))) continue;
   const alp = pair[parties.indexOf('ALP')], lib = pair[parties.indexOf('COAL')];
   const prevC = A.contestTcp('vic2022', cid); const prevWin = prevC && prevC.pair ? A.grpParty(prevC.pair.slice().sort((a,b)=>b.share-a.share)[0].party) : null;
   const P = A.projectSeat(cid); const projWin = A.grpParty(P.tcp.pair[0].cand.party);
   for (const [bid, bo] of Object.entries(lc.booths)) {
     if (bo.type !== 'ordinary') continue; const t = ((bo.tcp || {})[alp] || 0) + ((bo.tcp || {})[lib] || 0); if (t < 200) continue;
     const old = A.tcpShares('vic2022', bid); if (!old) continue; const oA = old.find(x => A.grpParty(x.party) === 'ALP'); const oL = old.find(x => A.grpParty(x.party) === 'COAL'); if (!oA || !oL) continue;
     const fpT = Object.values(bo.fp).reduce((a, v) => a + v, 0);
     const alpFp = Object.entries(bo.fp).filter(([k]) => A.grpParty(cands.get(k).party) === 'ALP').reduce((a, [, v]) => a + v, 0);
     const libFp = Object.entries(bo.fp).filter(([k]) => A.grpParty(cands.get(k).party) === 'COAL').reduce((a, [, v]) => a + v, 0);
     rows.push({ cid, seat: lc.name, booth: bo.name, bid, n: t, alp26: bo.tcp[alp] / t, alp22: oA.share, sw: bo.tcp[alp] / t - oA.share, alpFp: alpFp / fpT, libFp: libFp / fpT, prevWin, projWin });
   }
 }
 out.rows = rows; return out; }, d);
fs.writeFileSync('fix/altona.json', JSON.stringify(r)); console.log(r.types, r.rows.length);
await b.close();
