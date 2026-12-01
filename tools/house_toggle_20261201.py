"""Site patch (1 Dec): a House choice above 'Show' on the map (Simon: 'Upper house / lower house, then Booths /
Electorates, then whatever follows').

House: Lower house | Upper house (Victorian state elections from 2006). Then Show:
  lower house: Booths | Electorates
  upper house: Booths | Electorates | Regions   (booths and electorates where the VEC has upper-house booth figures:
               2010-2022 and the 2026 count; Regions for every year from 2006)
'Colour by' then lists only that house's layers. The upper-house layers (lclead, lc, lcgap) were already in the
menu; this only regroups the controls. Usage: python3 tools/house_toggle_20261201.py site/index.html
"""
import sys
p = sys.argv[1]; s = open(p).read()
assert 'seg-house' not in s, 'already applied'

def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:90], s.count(old))
    s = s.replace(old, new)

rep('''        <div class="field"><label>Show</label>
          <div class="seg" id="seg-unit"><button data-v="booth" aria-pressed="true">Booths</button><button data-v="contest" aria-pressed="false">Electorates</button><button data-v="lc" aria-pressed="false">Upper house</button></div></div>''',
    '''        <div class="field" id="f-house" hidden><label>House</label>
          <div class="seg" id="seg-house" role="group" aria-label="House"><button type="button" data-v="la" aria-pressed="true">Lower house</button><button type="button" data-v="lc" aria-pressed="false">Upper house</button></div></div>
        <div class="field"><label>Show</label>
          <div class="seg" id="seg-unit"><button data-v="booth" aria-pressed="true">Booths</button><button data-v="contest" aria-pressed="false">Electorates</button><button data-v="lc" aria-pressed="false">Upper house</button></div></div>''')
rep('''            <optgroup label="Upper house (state elections)">''', '''            <optgroup label="Upper house (state elections)" id="og-lc">''')

JS = r'''
// ---- House (lower | upper) above Show on the map: the upper house gets Booths | Electorates | Regions and only its own layers
const LC_METRICS = ['lclead', 'lc', 'lcgap'];
const HOUSE = { ogs: null, last: null, h: 'la' };
function houseOn() { const e = idx.electionById && idx.electionById.get(state.election); return !!(e && e.level === 'state' && /^vic\d{4}$/.test(state.election) && +state.election.slice(3) >= 2006); }
function lcBoothsOn() { return state.election === LIVE.election || LCB_FILES.includes(state.election); }
function curHouse() { if (!houseOn()) return 'la'; if (state.unit === 'lc' || LC_METRICS.includes(state.metric)) HOUSE.h = 'lc'; return HOUSE.h; }
function syncHouse() {
  const fh = el('f-house'); if (!fh) return; const on = houseOn(), hs = curHouse(); fh.hidden = !on;
  if (!on && LC_METRICS.includes(state.metric)) { const sm0 = el('sel-metric'), m = !el('og-live').hidden ? 'projwin' : 'tcpwin'; HOUSE.h = 'la'; state.metric = m; HOUSE.last = null; setTimeout(() => { sm0.value = m; sm0.dispatchEvent(new Event('change')); }, 0); }
  if (on && hs === 'lc' && !lcBoothsOn() && state.unit !== 'lc') { setTimeout(() => setUnit('lc'), 0); }
  if (!on && state.unit === 'lc' && /^fed/.test(state.election)) { setTimeout(() => setUnit('booth'), 0); }
  for (const b of el('seg-house').querySelectorAll('button')) b.setAttribute('aria-pressed', String(b.dataset.v === hs));
  const bt = (v) => el('seg-unit').querySelector(`button[data-v="${v}"]`);
  bt('lc').textContent = on ? 'Regions' : 'Upper house';
  bt('lc').hidden = on && hs === 'la'; bt('booth').hidden = on && hs === 'lc' && !lcBoothsOn(); bt('contest').hidden = on && hs === 'lc' && !lcBoothsOn();
  const q = el('seg-quick'); if (q) q.hidden = hs === 'lc';
  // the Colour-by menu: only this house's layers (whole optgroups moved out and back, which works in every browser)
  const sm = el('sel-metric'); if (!HOUSE.ogs) HOUSE.ogs = [...sm.children];
  const key = hs + (on ? '' : 'x'); if (HOUSE.last !== key) { HOUSE.last = key; const v = sm.value;
    const keep = HOUSE.ogs.filter(g => on ? (hs === 'lc') === (g.id === 'og-lc') : g.id !== 'og-lc');
    let park = el('sel-metric-park'); if (!park) { park = h('select', { id: 'sel-metric-park', hidden: true, 'aria-hidden': 'true', tabindex: '-1' }); sm.after(park); }   // parked groups stay in the page, so the code that looks them up by id still finds them
    for (const g of HOUSE.ogs) if (g.parentElement === sm && !keep.includes(g)) park.append(g);
    for (const g of keep) sm.append(g);
    if ([...sm.options].some(o => o.value === v)) sm.value = v; }
}
function setHouse(hs) {
  if (curHouse() === hs) return;
  const sm = el('sel-metric'); LIVE.userTouched = true; HOUSE.h = hs;
  if (hs === 'lc') {
    if (!lcBoothsOn()) { setUnit('lc'); syncHouse(); return; }
    HOUSE.last = null; state.metric = 'lclead'; syncHouse(); sm.value = 'lclead'; sm.dispatchEvent(new Event('change'));
  } else {
    const night = !el('og-live').hidden, m = night ? 'projwin' : 'tcpwin';
    state.metric = m; if (state.unit === 'lc') state.unit = 'booth'; HOUSE.last = null; syncHouse(); sm.value = m; setUnit(state.unit); sm.dispatchEvent(new Event('change'));
  }
}
'''
anchor = 'function setUnit(u) {'
rep(anchor, JS.strip('\n') + '\n' + anchor)
# keep the controls in step wherever the map redraws (unit, metric and election changes all end there)
rep('async function renderMap() {', 'async function renderMap() {\n  try { syncHouse(); } catch (e) { }')
rep("    for (const b of el('seg-unit').querySelectorAll('button')) b.addEventListener('click', () => setUnit(b.dataset.v));",
    "    for (const b of el('seg-unit').querySelectorAll('button')) b.addEventListener('click', () => setUnit(b.dataset.v));\n    for (const b of el('seg-house').querySelectorAll('button')) b.addEventListener('click', () => setHouse(b.dataset.v));\n    el('sel-metric').addEventListener('change', () => syncHouse()); el('sel-election').addEventListener('change', () => setTimeout(syncHouse, 0)); for (const b of el('seg-unit').querySelectorAll('button')) b.addEventListener('click', () => syncHouse()); setTimeout(syncHouse, 0);\n    for (const b of el('seg-unit').querySelectorAll('button')) b.addEventListener('click', () => { if (curHouse() === 'lc' && b.dataset.v !== 'lc' && !LC_METRICS.includes(state.metric)) { const sm = el('sel-metric'); sm.value = 'lclead'; sm.dispatchEvent(new Event('change')); } });")
# syncModelOptions looks options up inside the menu; a parked group's options are in the parking select
seg = s[s.index('function syncModelOptions() {'):s.index('function syncQuick() {')]
n = seg.count('sm.querySelector(')
assert n == 5, n
s = s.replace(seg, seg.replace('sm.querySelector(', 'mq(').replace("{ const sm = el('sel-metric'), v = sm.value,", "{ const sm = el('sel-metric'), mq = (q) => sm.querySelector(q) || (el('sel-metric-park') && el('sel-metric-park').querySelector(q)), v = sm.value,", 1))
assert 'mq = (q)' in s
open(p, 'w').write(s)
print('ok')
