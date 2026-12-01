"""Site patch (1 Dec): the upper-house projected count on the Dashboard (Simon: 'worth getting preference count projections into
the dashboard? it's upper house preferences that started this whole page').

- The count stepper on region pages becomes lcStepper(rid, autoplay), with a play/pause button (steps every 0.9 s).
- Dashboard, Upper house, 'Our projection: the Council': each region gets a '▶ Replay' button (as the lower-house seats do);
  it opens a row under the region with the same projected count, playing step by step.
Usage: python3 tools/lc_dash_replay_20261201.py site/index.html
"""
import sys
p = sys.argv[1]; s = open(p).read()
assert 'function lcStepper(' not in s, 'already applied'
def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:90], s.count(old))
    s = s.replace(old, new)

# 1. lift the stepper out of lcProjNodes
a = s.index('  // the count stepper\n  if (B.snaps && B.snaps.length > 1) {')
b = s.index('  // upper v lower, and above v below the line')
old = s[a:b]
assert "draw();\n  }\n" in old[-20:], old[-60:]
s = s[:a] + "  // the count stepper\n  { const st = lcStepper(rid); if (st) out.push(h('h3', {}, 'The projected count, step by step'), ...st.nodes); }\n" + s[b:]

STEPPER = r'''
// the projected count, step by step (region pages, and the Dashboard's Replay); autoplay: start playing at once
function lcStepper(rid, autoplay) {
  const j = LCPROJ.j, R = j && j.regions[rid], B = R && R.base; if (!B || !B.snaps || B.snaps.length < 2) return null;
  const steps = B.steps, snaps = B.snaps; let i = 0, timer = null;
  const keys = Object.keys(snaps[0].q).sort((a, b) => snaps[0].q[b] - snaps[0].q[a]);
  const nameOf = (k) => lcpName(rid, k);
  const what = h('div', { class: 'what' }), bars = h('div', { class: 'lcp-bars' }), rng = h('input', { type: 'range', min: '0', max: String(snaps.length - 1), value: '0', 'aria-label': 'Count step' });
  const elec = (n) => { const e = {}; for (const k of snaps[n].el) e[k] = (e[k] || 0) + 1; return e; };
  const playBtn = h('button', { type: 'button', class: 'play', 'aria-label': 'Play the count' }, '▶');
  const stop = () => { if (timer) { clearInterval(timer); timer = null; } playBtn.textContent = '▶'; playBtn.setAttribute('aria-label', 'Play the count'); };
  const draw = () => { rng.value = String(i); const S = snaps[i], E = elec(i);
    what.textContent = i === 0 ? 'Projected first preferences, in quotas (a quota is a sixth of the formal vote, plus one).' : (() => { const [a, k, q] = steps[i - 1]; const nm = nameOf(k); const was = snaps[i - 1].el.filter(x => x === k).length;
      return `Step ${i} of ${snaps.length - 1}: ` + (a === 'quota' ? `${nm} reaches a quota (${q.toFixed(2)}): seat ${was + 1} for the group; the surplus stays with its next candidate` : a === 'fill' ? `${nm} takes the last seat with ${q.toFixed(2)} quotas` : was ? `${nm}'s next candidate is excluded on ${q.toFixed(2)} quotas; those votes move on` : `${nm} excluded on ${q.toFixed(2)} quotas; its votes move on`); })();
    bars.innerHTML = '';
    for (const k of keys) { const q = S.q[k], e = E[k] || 0, out2 = q == null && !e;
      bars.append(h('span', { class: e ? 'el' : out2 ? 'out' : '' }, nameOf(k) + (e ? ` ✓${e > 1 ? '×' + e : ''}` : '')),
        h('div', { class: 'bar' }, h('i', { style: `width:${Math.min(100, 100 * ((q || 0)) / 3)}%;background:${lcpColor(rid, k)}` })),
        h('span', { class: 'n' }, q != null ? q.toFixed(2) : e ? 'elected' : '')); }
    bars.append(h('span', { class: 'hint' }, 'Exhausted'), h('div', { class: 'bar' }, h('i', { style: `width:${Math.min(100, 100 * S.ex / 3)}%;background:var(--fg-3)` })), h('span', { class: 'n' }, S.ex.toFixed(2))); };
  const play = () => { stop(); if (i >= snaps.length - 1) i = 0; draw(); playBtn.textContent = '⏸'; playBtn.setAttribute('aria-label', 'Pause the count');
    timer = setInterval(() => { if (!bars.isConnected) { stop(); return; } i++; draw(); if (i >= snaps.length - 1) stop(); }, 900); };
  playBtn.addEventListener('click', () => { if (timer) stop(); else play(); });
  rng.addEventListener('input', () => { stop(); i = +rng.value; draw(); });
  const btn = (lab, f, aria) => h('button', { type: 'button', 'aria-label': aria, onclick: () => { stop(); i = Math.max(0, Math.min(snaps.length - 1, f(i))); draw(); } }, lab);
  const nodes = [h('div', { class: 'lcp-step' }, btn('⏮', () => 0, 'First step'), btn('‹', x => x - 1, 'Previous step'), playBtn, rng, btn('›', x => x + 1, 'Next step'), btn('⏭', () => snaps.length - 1, 'Last step'), what), bars,
    h('p', { class: 'hint' }, 'Votes in quotas at each step of our projected count (the middle scenario). Each third of a bar is one quota. A group that fills a seat keeps any surplus for its next candidate; votes that run out of numbered preferences exhaust.')];
  draw(); if (autoplay) setTimeout(play, 500);
  return { nodes, play, stop };
}
'''
rep('// region page: the projection section\nfunction lcProjNodes(rid) {', STEPPER.strip('\n') + '\n// region page: the projection section\nfunction lcProjNodes(rid) {')

# 2. Dashboard: a Replay button per region, opening the count under the row
rep("""    tb.append(h('tr', { class: 'clickable', onclick: () => openRegion(rid) }, h('td', {}, h('a', { href: '#region/' + rid.replace(/^vicr-/, ''), onclick: (ev) => { ev.preventDefault(); openRegion(rid); } }, reg.name)),
      h('td', {}, h('div', { class: 'lcp-five' },""",
    """    let rr = null;
    const rbtn = h('button', { type: 'button', class: 'map-btn replay-btn lcp-replay-btn', title: `Replay our projected count in ${reg.name}, step by step`, onclick: (ev) => { ev.stopPropagation();
      if (rr && rr.isConnected) { rr.remove(); rr = null; rbtn.textContent = '▶ Replay'; return; }
      const st = lcStepper(rid, true); if (!st) return; rbtn.textContent = '✕ Close';
      rr = h('tr', { class: 'lcp-replay-row' }, h('td', { colspan: '3' }, h('div', { class: 'lcp-replay' }, h('div', { class: 'lcp-replay-h' }, `${reg.name}: our projected count, step by step`), ...st.nodes)));
      ev.currentTarget.closest('tr').after(rr); } }, '▶ Replay');
    tb.append(h('tr', { class: 'clickable', onclick: () => openRegion(rid) }, h('td', {}, h('a', { href: '#region/' + rid.replace(/^vicr-/, ''), onclick: (ev) => { ev.preventDefault(); openRegion(rid); } }, reg.name), h('div', { style: 'margin-top:6px' }, rbtn)),
      h('td', {}, h('div', { class: 'lcp-five' },""")
rep("h('p', { class: 'hint', style: 'margin:2px 0 10px' }, 'Solid: likely (90%+). Pale: leaning (60–90%). Hatched: a toss-up. Ranges: seats likely to seats with at least a 10% chance. Hover a seat for who; click for the region.'),",
    "h('p', { class: 'hint', style: 'margin:2px 0 10px' }, 'Solid: likely (90%+). Pale: leaning (60–90%). Hatched: a toss-up. Ranges: seats likely to seats with at least a 10% chance. Hover a seat for who; click for the region. ▶ Replay: our projected count for a region, step by step.'),")
# 3. styles
rep(".lcp-step .what { flex-basis: 100%; font-weight: 600; }",
    ".lcp-step .what { flex-basis: 100%; font-weight: 600; }\n.lcp-step button.play { background: var(--fg); color: #fff; border-color: var(--fg); }\n.lcp-replay-row > td { background: var(--surface-2, #F7F4EE); padding: 10px 12px 4px !important; }\n.lcp-replay-h { font-weight: 800; margin-bottom: 2px; }\n.lcp-replay .lcp-bars { margin-bottom: 4px; }\n.lcp-replay-btn { white-space: nowrap; }")
open(p, 'w').write(s); print('ok')
