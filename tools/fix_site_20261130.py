"""Three small fixes to site/index.html (30 Nov 2026):
1. Map legend can be minimised (remembered per browser).
2. Seat and region pages' "on the map" buttons open the 2026 map once 2026 results are in (were hard-coded to 2022).
3. Dashboard "Not called" wording: the VEC pair 'projected' is our 2022-plus-swing estimate, not a VEC projection."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read(); orig = s
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (old[:70], c); s = s.replace(old, new)
# 1. legend minimise
rep(".legend .rampbox { width: 180px; }",
    ".legend .rampbox { width: 180px; }\n.legend { padding-right: 34px; } .legend .lg-min { position: absolute; top: 3px; right: 4px; border: 0; background: transparent; color: var(--fg-2); font: inherit; font-size: 18px; line-height: 1; padding: 2px 7px; cursor: pointer; border-radius: 8px; } .legend .lg-min:hover { background: var(--surface-2); }\n.legend.min { right: auto; padding: 0; } .legend.min > :not(.lg-min) { display: none !important; } .legend.min .lg-min { position: static; font-size: 12px; font-weight: 600; color: var(--accent); padding: 6px 12px; }")
rep("function evcLegend(on) {",
    "const LEGEND_KEY = 'eba_legend_min';\n"
    "function legendMinBtn(lg) { let b = lg.querySelector('.lg-min'); if (!b) { b = h('button', { type: 'button', class: 'lg-min', onclick: () => { const on = !lg.classList.contains('min'); try { localStorage.setItem(LEGEND_KEY, on ? '1' : '0'); } catch (e) {} legendMinSync(lg); } }); lg.append(b); } legendMinSync(lg); }\n"
    "function legendMinSync(lg) { let on = false; try { on = localStorage.getItem(LEGEND_KEY) === '1'; } catch (e) {} lg.classList.toggle('min', on); const b = lg.querySelector('.lg-min'); if (b) { b.textContent = on ? 'Show key' : '\\u2212'; b.title = on ? 'Show the map key' : 'Hide the map key'; b.setAttribute('aria-label', b.title); b.setAttribute('aria-expanded', String(!on)); } }\n"
    "function setLegend(node) { const lg = el('legend'); if (!lg) return; lg.innerHTML = ''; lg.append(node); legendMinBtn(lg); }\n"
    "function evcLegend(on) {")
rep("el('legend').innerHTML = ''; el('legend').append(legend);", "setLegend(legend);", 4)
# 2. seat and region map buttons follow the 2026 results
rep("function seatOnMap(cid) { setUnit('booth'); setElection('vic2022'); if (state.metric !== 'tcpwin') { el('sel-metric').value = 'tcpwin'; el('sel-metric').dispatchEvent(new Event('change')); } showView('map'); const oc = contestIn('vic2022', cid, LIVE.election);\n  if (oc) setTimeout(() => { selectContest('vic2022', oc.contest_id, false); flyToContest('vic2022', oc.contest_id); }, 400); }",
    "function seatOnMap(cid) { const now = !!seatLive(cid), eid = now ? LIVE.election : 'vic2022', metric = now ? 'projwin' : 'tcpwin';   // once 2026 results are in, show them; before that, the last election\n"
    "  setUnit('booth'); setElection(eid); if (state.metric !== metric) { el('sel-metric').value = metric; el('sel-metric').dispatchEvent(new Event('change')); } showView('map'); const oc = now ? { contest_id: cid } : contestIn('vic2022', cid, LIVE.election);\n"
    "  if (oc) setTimeout(() => { selectContest(eid, oc.contest_id, false); flyToContest(eid, oc.contest_id); }, 400); }")
rep("function regionOnMap(rid) { setUnit('lc'); setElection('vic2022'); showView('map'); setTimeout(() => selectRegion('vic2022', rid, true), 500); }",
    "function regionOnMap(rid) { const lr = LIVE.lc && LIVE.lc.regions && LIVE.lc.regions[rid], eid = lr && lr.formal ? LIVE.election : 'vic2022'; setUnit('lc'); setElection(eid); showView('map'); setTimeout(() => selectRegion(eid, rid, true), 500); }")
# 3. wording
rep("check(pr, `the VEC's two-candidate ${pr && pr.method === 'projected' ? 'projection' : 'count'}`);",
    "check(pr, pr && pr.method === 'projected' ? `the 2022 result plus the swing in the VEC's two-candidate count` : `the VEC's two-candidate count`);")
open(p, 'w', encoding='utf-8').write(s); print('ok', len(orig), len(s))
