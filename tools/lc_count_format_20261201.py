"""Site patch (1 Dec): the upper-house projected count in the same format as the lower-house count by count (Simon), plus the
five seats along the top, empty until a quota fills them, and the projected count on the map's region side panel.

lcStepper(rid, autoplay) is rewritten on the lower house's countByCount: Count up on/off (the same remembered setting), ‹ Play ›,
a slider and 'Step k of N', a caption for each step, rows that keep every group listed (out ones greyed with the step they went
out at), bars in quotas with a line at each quota, the votes that just arrived striped in the colour they came from, and a folded
'Where preferences went' table. Above it, the region's five seats: empty squares, each filled in its party's colour at the step a
quota (or the last seat) fills it. Used on region pages, the Dashboard's Replay and now the map's region side panel.
Usage: python3 tools/lc_count_format_20261201.py site/index.html
"""
import sys
p = sys.argv[1]; s = open(p).read()
assert 'lcc-seats' not in s, 'already applied'
def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:100], s.count(old))
    s = s.replace(old, new)

a = s.index('// the projected count, step by step (region pages, and the Dashboard\'s Replay); autoplay: start playing at once\nfunction lcStepper(rid, autoplay) {')
b = s.index('  return { nodes, play, stop };\n}\n', a) + len('  return { nodes, play, stop };\n}\n')
NEW = r'''// the projected count, step by step (region pages, the Dashboard's Replay and the map's region panel), in the format of the
// lower house's count by count; autoplay: start playing at once
function lcStepper(rid, autoplay) {
  const j = LCPROJ.j, R = j && j.regions[rid], B = R && R.base; if (!B || !B.snaps || B.snaps.length < 2) return null;
  const steps = B.steps, snaps = B.snaps, N = snaps.length - 1, QV = B.quota || 0;
  const order = Object.keys(snaps[0].q).filter(k => snaps[0].q[k] >= 0.0005 || steps.some(s => s[1] === k)).sort((a, b) => snaps[0].q[b] - snaps[0].q[a]);
  const nm = (k) => { const g = lcpGroup(rid, k); if (g && g.fam === 'COAL') { const n = lcpName(rid, k); return n.length <= 12 ? n : 'Coalition'; } return lcpShort(rid, k); }, col = (k) => lcpColor(rid, k);
  const outAt = {}; snaps.forEach((S, i) => { for (const k of order) if (outAt[k] == null && i > 0 && S.q[k] == null && !S.el.includes(k)) outAt[k] = i; });
  const scale = Math.max(2.2, ...snaps.flatMap(S => Object.values(S.q).filter(v => v != null))) * 1.04;
  const seatAt = []; snaps.forEach((S, i) => { while (seatAt.length < S.el.length) seatAt.push({ k: S.el[seatAt.length], i }); });
  const st = { k: 0 }; let timer = null, anim = null;
  const wrap = h('div', { class: 'cbc lcc' });
  const stopAll = () => { if (timer) { clearInterval(timer); timer = null; } if (anim) { cancelAnimationFrame(anim); anim = null; } };
  const elCount = (i) => { const e = {}; for (const k of snaps[i].el) e[k] = (e[k] || 0) + 1; return e; };
  const qs = (v) => v == null ? '' : v.toFixed(2);
  const caption = (i) => {
    if (i === 0) { const top = order.slice(0, 3).map(k => `${nm(k)} ${qs(snaps[0].q[k])}`).join(', '); return `First preferences, in quotas (a quota is a sixth of the formal vote, plus one${QV ? `: about ${fmt(Math.round(QV))} votes` : ''}). ${top}.`; }
    const [act, k, q] = steps[i - 1], was = snaps[i - 1].el.filter(x => x === k).length, P = snaps[i - 1], S = snaps[i];
    if (act === 'quota') return `${nm(k)} reaches a quota (${q.toFixed(2)}): seat ${S.el.length} of 5, its ${['', 'first', 'second', 'third', 'fourth'][was + 1] || 'next'} for the group. The surplus stays with its next candidate.`;
    if (act === 'fill') return `${nm(k)} takes the last seat with ${q.toFixed(2)} quotas. All five filled.`;
    const gain = order.filter(x => x !== k && S.q[x] != null && (S.q[x] - (P.q[x] || 0)) > 0.0005).map(x => [x, S.q[x] - (P.q[x] || 0)]).sort((a, b) => b[1] - a[1]);
    const exh = S.ex - P.ex, moved = gain.reduce((a, [, v]) => a + v, 0) + exh;
    return `${was ? `${nm(k)}'s next candidate` : nm(k)} is out on ${q.toFixed(2)} quotas.` + (moved > 0.0005 ? ` Its votes move: ` + gain.slice(0, 3).map(([x, v]) => `${pct(v / moved, 0)} to ${nm(x)}`).join(', ') + (gain.length > 3 ? ', the rest spread' : '') + (exh / moved >= 0.02 ? `; ${pct(exh / moved, 0)} exhaust` : '') + '.' : '');
  };
  // the five seats: empty until filled
  const seatsRow = (i, flash) => { const box = h('div', { class: 'lcc-seats', role: 'img', 'aria-label': `${snaps[i].el.length} of 5 seats filled` });
    for (let n = 0; n < 5; n++) { const s0 = seatAt[n], on = s0 && s0.i <= i;
      box.append(h('div', { class: 'lcc-seat' + (on ? ' on' : '') + (on && flash && s0.i === i ? ' new' : ''), title: on ? `Seat ${n + 1}: ${lcpCand(rid, s0.k, snaps[s0.i].el.filter(x => x === s0.k).length - 1) || nm(s0.k)} (${lcpName(rid, s0.k)}), step ${s0.i}` : `Seat ${n + 1}: still to fill` },
        h('i', { style: on ? `background:${col(s0.k)};border-color:${col(s0.k)}` : '' }), h('span', {}, on ? nm(s0.k) : `Seat ${n + 1}`))); }
    return box; };
  const rowsChart = (i, merged) => {
    const S = snaps[i], P = i && !merged ? snaps[i - 1] : null, act = i && !merged ? steps[i - 1] : null, E = elCount(i);
    const rows = h('div', { class: 'cbc-rows lcc-rows' });
    for (let qn = 1; qn <= Math.floor(scale); qn++) rows.append(h('div', { class: 'cbc-need lcc-q', style: `left:calc(var(--cbc-name) + 6px + (100% - var(--cbc-name) - var(--cbc-num) - 12px) * ${(qn / scale).toFixed(4)})` }, h('span', {}, qn === 1 ? '1 quota' : String(qn))));
    for (const k of order) {
      const v = S.q[k], wasOut = outAt[k] != null && (merged ? outAt[k] <= i : outAt[k] < i), isOut = act && act[0] === 'exclude' && act[1] === k;
      const pv = P ? P.q[k] : null, add = P && act[0] === 'exclude' && !isOut && v != null && pv != null ? Math.max(0, v - pv) : 0;
      const base = isOut || wasOut ? 0 : v == null ? 0 : v - add;
      const track = h('div', { class: 'cbc-track' }, h('i', { class: 'cbc-base', style: `width:${(100 * base / scale).toFixed(2)}%;background:${col(k)}` }),
        h('i', { class: 'cbc-add', style: `left:${(100 * base / scale).toFixed(2)}%;width:${(100 * add / scale).toFixed(2)}%;background:${act && act[0] === 'exclude' ? col(act[1]) : 'transparent'}` }));
      const e = E[k] || 0, tick = e ? ` ✓${e > 1 ? '×' + e : ''}` : '';
      const num = wasOut ? h('span', { class: 'cbc-num muted' }, e ? 'elected' : `out, step ${outAt[k]}`)
        : isOut ? h('span', { class: 'cbc-num neg' }, `−${qs(pv)} · out`)
        : v == null ? h('span', { class: 'cbc-num muted' }, 'elected')
        : h('span', { class: 'cbc-num' }, h('b', {}, qs(v)), h('small', {}, add >= 0.005 ? ` +${qs(add)}` : ''));
      rows.append(h('div', { class: 'cbc-row' + (wasOut && !e ? ' gone' : '') + (isOut ? ' leaving' : '') + (e ? ' won' : ''), 'data-k': k }, h('span', { class: 'cbc-name' }, h('span', { class: 'chip' }, h('i', { style: `background:${col(k)}` }), nm(k) + tick)), track, num));
    }
    const ex = S.ex || 0; rows.append(h('div', { class: 'cbc-row lcc-ex' }, h('span', { class: 'cbc-name hint' }, 'Exhausted'), h('div', { class: 'cbc-track' }, h('i', { class: 'cbc-base', style: `width:${(100 * ex / scale).toFixed(2)}%;background:var(--fg-3)` })), h('span', { class: 'cbc-num' }, qs(ex))));
    return rows;
  };
  const capSlot = h('div', { class: 'cbc-cap', 'aria-live': 'polite' }), chartSlot = h('div'), seatSlot = h('div');
  const animOn = () => CBC_STATE.has('anim') ? CBC_STATE.get('anim') : !(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  // the move from step i-1 to step i: every bar slides from where it was; an excluded group counts down while the others count up
  const animateTo = (i) => {
    const S = snaps[i], P = snaps[i - 1], act = steps[i - 1];
    const chart = rowsChart(i - 1, true); chartSlot.replaceChildren(chart); capSlot.textContent = caption(i); setCtl(i);
    const rows = new Map([...chart.querySelectorAll('.cbc-row[data-k]')].map(n => [n.dataset.k, n]));
    if (act[0] === 'exclude') { const r = rows.get(act[1]); if (r) r.classList.add('leaving'); for (const [k, r2] of rows) if (k !== act[1]) r2.querySelector('.cbc-add').style.background = col(act[1]); }
    const exRow = chart.querySelector('.lcc-ex .cbc-base');
    const T = act[0] === 'exclude' ? 1300 : 900, t0 = performance.now(); const ease = (x) => x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2;
    const frame = (now) => {
      const t = Math.min(1, (now - t0) / T), e = ease(t);
      for (const [k, r] of rows) { const a0 = P.q[k], a1 = S.q[k]; if (a0 == null) continue; const b = r.querySelector('.cbc-base'), ad = r.querySelector('.cbc-add'), nb = r.querySelector('.cbc-num b');
        if (act[0] === 'exclude' && k === act[1]) { const v = a0 * (1 - e); b.style.width = `${(100 * v / scale).toFixed(2)}%`; if (nb) nb.textContent = qs(v); continue; }
        if (act[0] !== 'exclude' && k === act[1]) { const v = a0 + ((a1 == null ? 0 : a1) - a0) * e; b.style.width = `${(100 * v / scale).toFixed(2)}%`; if (nb) nb.textContent = qs(v); continue; }
        const d = a1 == null ? 0 : a1 - a0; if (d <= 0.0005) continue; ad.style.left = `${(100 * a0 / scale).toFixed(2)}%`; ad.style.width = `${(100 * d * e / scale).toFixed(2)}%`;
        if (nb) nb.textContent = qs(a0 + d * e); const sm = r.querySelector('.cbc-num small'); if (sm) sm.textContent = d * e >= 0.005 ? ` +${qs(d * e)}` : ''; }
      if (exRow) exRow.style.width = `${(100 * (P.ex + (S.ex - P.ex) * e) / scale).toFixed(2)}%`;
      if (t < 1) { anim = requestAnimationFrame(frame); return; }
      anim = null; seatSlot.replaceChildren(seatsRow(i, true));
      setTimeout(() => { if (wrap.isConnected && st.k === i && !anim) chartSlot.replaceChildren(rowsChart(i)); }, 300);
    };
    anim = requestAnimationFrame(frame);
  };
  const btn = (label, title, fn) => h('button', { type: 'button', class: 'cbc-btn', title, 'aria-label': title, onclick: fn }, label);
  const bPrev = btn('‹', 'Previous step', () => { stopAll(); show(st.k - 1); }), bNext = btn('›', 'Next step', () => { stopAll(); step(); });
  const bPlay = btn('Play', 'Play the count', () => { if (timer) { stopAll(); setCtl(st.k); return; } play(); });
  const range = h('input', { type: 'range', min: '0', max: String(N), value: '0', step: '1', 'aria-label': 'Count step', class: 'cbc-range', oninput: (e) => { stopAll(); show(+e.target.value); } });
  const kLab = h('span', { class: 'cbc-k mono' });
  const flowRows = [];
  const flows = h('details', { class: 'cbc-flows', ontoggle: (ev) => CBC_STATE.set('flowsOpen', ev.currentTarget.open) }, h('summary', {}, h('span', {}, 'Where preferences went (projected)'), h('span', { class: 'hint' }, ` · ${N} steps`)),
    h('div', { class: 'tablewrap' }, h('table', { class: 'data' }, h('thead', {}, h('tr', {}, h('th', { class: 'num' }, 'Step'), h('th', {}, 'What happens'), h('th', { class: 'num' }, 'Quotas'), h('th', {}, 'Where they went'))),
      h('tbody', {}, ...steps.map(([act, k, q], i) => { const P = snaps[i], S = snaps[i + 1];
        const gain = act === 'exclude' ? order.filter(x => x !== k && S.q[x] != null && (S.q[x] - (P.q[x] || 0)) > 0.0005).map(x => [x, S.q[x] - (P.q[x] || 0)]).sort((a, b) => b[1] - a[1]) : [];
        const exh = act === 'exclude' ? S.ex - P.ex : 0, moved = gain.reduce((a, [, v]) => a + v, 0) + exh;
        const tr = h('tr', { class: 'cbc-frow', tabindex: '0', title: 'Show this step', onclick: () => { stopAll(); show(i + 1); }, onkeydown: (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); stopAll(); show(i + 1); } } },
          h('td', { class: 'num' }, String(i + 1)), h('td', {}, h('span', { class: 'chip' }, h('i', { style: `background:${col(k)}` }), nm(k)), h('div', { class: 'hint' }, act === 'quota' ? 'reaches a quota: elected' : act === 'fill' ? 'takes the last seat' : 'excluded')),
          h('td', { class: 'num' }, q.toFixed(2)),
          h('td', {}, moved > 0.0005 ? [h('div', { class: 'cbc-fbar' }, ...gain.map(([x, v]) => h('b', { style: `width:${(100 * v / moved).toFixed(2)}%;background:${col(x)}`, title: `${nm(x)} ${qs(v)}` })), exh > 0.0005 ? h('b', { style: `width:${(100 * exh / moved).toFixed(2)}%;background:var(--fg-3)`, title: `exhausted ${qs(exh)}` }) : ''),
            h('div', { class: 'hint', style: 'margin-top:3px' }, gain.slice(0, 5).map(([x, v]) => `${nm(x)} ${pct(v / moved, 0)}`).join(' · ') + (exh / moved >= 0.01 ? ` · exhausted ${pct(exh / moved, 0)}` : ''))] : h('span', { class: 'hint' }, act === 'exclude' ? '–' : 'surplus stays with the group')));
        flowRows.push(tr); return tr; })))));
  if (CBC_STATE.get('flowsOpen')) flows.open = true;
  function setCtl(k) { flowRows.forEach((r, n) => r.classList.toggle('cur', n + 1 === k)); bPrev.disabled = k === 0; bNext.disabled = k >= N; range.value = String(k); kLab.textContent = k === 0 ? 'First preferences' : `Step ${k} of ${N}`; bPlay.textContent = timer ? 'Pause' : (k >= N ? 'Replay' : 'Play'); }
  function show(k) { st.k = Math.max(0, Math.min(k, N)); capSlot.textContent = caption(st.k); seatSlot.replaceChildren(seatsRow(st.k)); chartSlot.replaceChildren(rowsChart(st.k)); setCtl(st.k); }
  function step() { if (st.k >= N) return; if (!animOn()) { show(st.k + 1); return; } st.k++; animateTo(st.k); }
  function play() { stopAll(); if (st.k >= N) show(0); timer = setInterval(() => { if (!wrap.isConnected) { stopAll(); return; } if (st.k >= N) { stopAll(); setCtl(st.k); return; } step(); }, animOn() ? 1700 : 900); step(); setCtl(st.k); }
  const animBtn = h('button', { type: 'button', class: 'cbc-tab cbc-anim' + (animOn() ? ' on' : ''), 'aria-pressed': String(animOn()), title: 'Show the votes counting across, one step at a time',
    onclick: (ev) => { stopAll(); const v = !animOn(); CBC_STATE.set('anim', v); ev.currentTarget.classList.toggle('on', v); ev.currentTarget.setAttribute('aria-pressed', String(v)); ev.currentTarget.textContent = v ? 'Count up: on' : 'Count up: off'; show(st.k); } }, animOn() ? 'Count up: on' : 'Count up: off');
  wrap.append(seatSlot, h('div', { class: 'cbc-tabs' }, h('span', { class: 'cbc-tab on' }, 'Rows'), animBtn), h('div', { class: 'cbc-ctl' }, bPrev, bPlay, bNext, range, kLab), capSlot, chartSlot,
    h('p', { class: 'hint', style: 'margin-top:6px' }, 'Our projected count (the middle scenario), in quotas. Each line is a quota. A group that fills a seat keeps any surplus for its next candidate; when a group is excluded its votes go to the next group its voters numbered (striped: just arrived), or exhaust. The VEC counts the real preferences over the next two weeks.'), flows);
  show(0); if (autoplay) setTimeout(play, 500);
  const stop = () => { stopAll(); setCtl(st.k); };
  return { nodes: [wrap], play, stop };
}
'''
s = s[:a] + NEW + s[b:]
# styles
rep(".lcp-step .what { flex-basis: 100%; font-weight: 600; }",
    ".lcp-step .what { flex-basis: 100%; font-weight: 600; }\n.lcc-seats { display: flex; gap: 8px; margin: 2px 0 10px; }\n.lcc-seat { flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; align-items: center; gap: 4px; font-size: 11.5px; color: var(--fg-3); }\n.lcc-seat i { display: block; width: 100%; max-width: 64px; height: 26px; border-radius: 5px; border: 1.5px dashed var(--line); background: var(--surface); transition: background .5s ease, border-color .5s ease, transform .4s ease; }\n.lcc-seat.on { color: var(--fg); font-weight: 600; }\n.lcc-seat.on i { border-style: solid; }\n.lcc-seat.new i { animation: lccpop .6s ease; }\n@keyframes lccpop { 0% { transform: scale(.6); } 60% { transform: scale(1.12); } 100% { transform: scale(1); } }\n.lcc-seat span { max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }\n.lcc-rows { --cbc-name: 132px; --cbc-num: 74px; padding-top: 18px; }\n.lcc-q { border-left-style: dotted; opacity: .7; }\n.cbc-row.won .cbc-name { font-weight: 700; }\n.lcc-ex .cbc-name { color: var(--fg-3); }")
# the map's region panel: the projected count, as in the lower house's seat panel
rep("""        h('div', { class: 'hint' }, `${lcpWhen()}. The full count, step by step, on the region page.`), h('h3', {}, 'The count so far')); }""",
    """        h('div', { class: 'hint' }, `${lcpWhen()}.`));
      const stp = lcStepper(cid); if (stp) root.append(h('h3', {}, 'Our projected count, step by step'), ...stp.nodes);
      root.append(h('h3', {}, 'The count so far')); }""")
open(p, 'w').write(s); print('ok')
