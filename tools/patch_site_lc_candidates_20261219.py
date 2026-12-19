"""Site: the upper-house count by count gets a Groups / Candidates switch. Candidates: one row per candidate (grouped by
party, in the groups' order), so each individual's exclusion and where their votes went can be followed step by step.
Data loads only when asked for: site/data/live/lc_official_cand.json (2026) and site/data/lc_cbc_cand.json.gz (2006-2022),
both from tools/lc_official_cbc.py. Needs the two earlier 19 Dec patches. Backup: site/_xfer/index_pre_lccand_20261219.html.
Run from the project root."""
import shutil, sys
P = 'site/index.html'
s = open(P, encoding='utf-8').read()
if 'const LCCAND' in s:
    sys.exit('already applied')
if 'function pastShapes' not in s:
    sys.exit('apply patch_site_lc_official_20261219.py and patch_site_lc_pastdash_20261219.py first')
shutil.copy(P, 'site/_xfer/index_pre_lccand_20261219.html')


def one(old, new):
    global s
    n = s.count(old)
    assert n == 1, (n, old[:100])
    s = s.replace(old, new, 1)


# 1. the loader
one("const LCCBC = { j: null, loading: null };\n",
"""const LCCBC = { j: null, loading: null };
// candidate-level detail for the count by count, fetched only when someone switches to Candidates
const LCCAND = { off: null, past: null, p: {} };
function ensureLcCand(past) {
  const k = past ? 'past' : 'off'; if (LCCAND[k]) return Promise.resolve(LCCAND[k]);
  if (!LCCAND.p[k]) LCCAND.p[k] = (past ? loadGz('lc_cbc_cand') : fetch(`${DATA}live/lc_official_cand.json?t=${Date.now()}`, { cache: 'no-store' }).then(r => r.ok ? r.json() : null))
    .then(j => (LCCAND[k] = j || {})).catch(() => (LCCAND[k] = {}));
  return LCCAND.p[k];
}
""")

# 2. inside the stepper
i = s.index('function lcStepper(rid, autoplay, eid)'); j = s.index('\nfunction lcProjNodes', i)
body = s[i:j]


def inb(old, new):
    global body
    n = body.count(old)
    assert n == 1, (n, old[:100])
    body = body.replace(old, new, 1)


inb("  const st = { k: 0 }; let timer = null, anim = null;\n",
"""  const st = { k: 0 }; let timer = null, anim = null;
  st.mode = OFF && CBC_STATE.get('lcmode') === 'c' ? 'c' : 'g';   // groups or candidates (the official counts only)
  const candData = () => { const src = PAST ? LCCAND.past && LCCAND.past[eid] : LCCAND.off && LCCAND.off.regions; return src ? src[rid] : null; };
""")
inb("  const capSlot = h('div', { class: 'cbc-cap', 'aria-live': 'polite' }), chartSlot = h('div'), seatSlot = h('div');\n",
"""  // candidates: one row per candidate, grouped by party in the groups' order and coloured by party; bars in quotas, figures in votes
  const candChart = (i) => {
    const C = candData(); if (!C) return h('div', { class: 'hint', style: 'padding:8px 0' }, 'Loading the candidates…');
    if (!C.ord) { const gi = (k) => { const x = order.indexOf(k); return x < 0 ? 999 : x; };
      C.ord = C.cands.map((c, ix) => ix).sort((a, b) => gi(C.cands[a][0]) - gi(C.cands[b][0]) || C.cv[0][b] - C.cv[0][a] || a - b);   // within a party: most first preferences first (the ticket's top)
      C.scale = Math.max(1.2, ...C.cv.flat().map(v => v / QV)) * 1.04; }
    const sc = C.scale, V = C.cv[i], PV = i ? C.cv[i - 1] : null, act = i ? steps[i - 1] : null, who = i ? C.sc[i - 1] : -1, moving = !!(act && (act[0] === 'exclude' || act[0] === 'surplus'));
    const rows = h('div', { class: 'cbc-rows lcc-rows lcc-cands' });
    for (let qn = 1; qn <= Math.floor(sc); qn++) rows.append(h('div', { class: 'cbc-need lcc-q', style: `left:calc(var(--cbc-name) + 6px + (100% - var(--cbc-name) - var(--cbc-num) - 12px) * ${(qn / sc).toFixed(4)})` }, h('span', {}, qn === 1 ? '1 quota' : String(qn))));
    for (const ix of C.ord) {
      const [k, name] = C.cands[ix], v = V[ix] / QV, pv = PV ? PV[ix] / QV : null;
      const out = C.cx[ix] != null && C.cx[ix] < i, leaving = C.cx[ix] === i, el = C.ce[ix] != null && C.ce[ix] <= i;
      const add = moving && ix !== who && pv != null ? Math.max(0, v - pv) : 0, base = out || leaving ? 0 : Math.max(0, v - add), gain = PV && moving && ix !== who ? V[ix] - PV[ix] : 0;
      const track = h('div', { class: 'cbc-track' }, h('i', { class: 'cbc-base', style: `width:${(100 * base / sc).toFixed(2)}%;background:${col(k)}` }),
        h('i', { class: 'cbc-add', style: `left:${(100 * base / sc).toFixed(2)}%;width:${(100 * add / sc).toFixed(2)}%;background:${moving ? col(act[1]) : 'transparent'}` }));
      const num = out ? h('span', { class: 'cbc-num muted' }, `out, step ${C.cx[ix]}`)
        : leaving ? h('span', { class: 'cbc-num neg' }, `−${fmt(PV[ix])} · out`)
        : h('span', { class: 'cbc-num' }, h('b', {}, fmt(V[ix])), h('small', {}, gain >= 1 ? ` +${fmt(gain)}` : ''));
      rows.append(h('div', { class: 'cbc-row' + (out ? ' gone' : '') + (leaving ? ' leaving' : '') + (el ? ' won' : '') + (ix === who ? ' cur' : ''), title: `${name} (${nm(k)})` },
        h('span', { class: 'cbc-name' }, h('span', { class: 'chip' }, h('i', { style: `background:${col(k)}` }), name + (el ? ' ✓' : ''))), track, num));
    }
    const ex = snaps[i].ex || 0; rows.append(h('div', { class: 'cbc-row lcc-ex' }, h('span', { class: 'cbc-name hint' }, 'Exhausted'), h('div', { class: 'cbc-track' }, h('i', { class: 'cbc-base', style: `width:${(100 * ex / sc).toFixed(2)}%;background:var(--fg-3)` })), h('span', { class: 'cbc-num' }, fmt(Math.round(ex * QV)))));
    return h('div', {}, h('div', { class: 'hint', style: 'margin:2px 0 6px' }, 'One row per candidate, grouped by party: the votes each holds (bars in quotas). ✓ elected; striped: votes that arrived at this step; the step\\'s own candidate in bold.'), rows); };
  const capSlot = h('div', { class: 'cbc-cap', 'aria-live': 'polite' }), chartSlot = h('div'), seatSlot = h('div');
""")
inb("chartSlot.replaceChildren(rowsChart(st.k)); setCtl(st.k); }", "chartSlot.replaceChildren(st.mode === 'c' ? candChart(st.k) : rowsChart(st.k)); setCtl(st.k); }")
inb("function step() { if (st.k >= N) return; if (!animOn()) { show(st.k + 1); return; }", "function step() { if (st.k >= N) return; if (!animOn() || st.mode === 'c') { show(st.k + 1); return; }")
inb("  wrap.append(seatSlot, h('div', { class: 'cbc-tabs' }, h('span', { class: 'cbc-tab on' }, 'Rows'), animBtn),",
"""  const modeBtn = (m, label, title) => h('button', { type: 'button', class: 'cbc-tab cbc-mode' + (st.mode === m ? ' on' : ''), 'data-m': m, 'aria-pressed': String(st.mode === m), title,
    onclick: (ev) => { stopAll(); st.mode = m; CBC_STATE.set('lcmode', m);
      for (const b of ev.currentTarget.parentElement.querySelectorAll('.cbc-mode')) { const on = b.dataset.m === m; b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); }
      if (m === 'c' && !candData()) ensureLcCand(PAST).then(() => { if (wrap.isConnected && st.mode === 'c') show(st.k); });
      show(st.k); } }, label);
  const modes = OFF ? h('span', { class: 'cbc-modes', role: 'group', 'aria-label': 'Show' }, modeBtn('g', 'Groups', 'One row per group (party)'), modeBtn('c', 'Candidates', 'One row per candidate: follow each one out of the count')) : h('span', { class: 'cbc-tab on' }, 'Rows');
  if (st.mode === 'c' && !candData()) ensureLcCand(PAST).then(() => { if (wrap.isConnected && st.mode === 'c') show(st.k); });
  wrap.append(seatSlot, h('div', { class: 'cbc-tabs' }, modes, animBtn),""")
s = s[:i] + body + s[j:]

# 3. a little style: the step's own candidate in bold
one("</style>", ".lcc-cands .cbc-row.cur .cbc-name { font-weight: 700; }\n.cbc-modes { display: inline-flex; gap: 6px; }\n</style>")

open(P, 'w', encoding='utf-8').write(s)
print('applied')
