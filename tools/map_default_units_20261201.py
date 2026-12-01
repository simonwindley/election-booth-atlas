"""Site patch (1 Dec): the map opens on Electorates, and the upper house on Regions (Simon: 'more representative of who's
elected'). Booths stay one tap away, and links that go to a booth still open the Booths view.
- Default unit: Electorates (the page's starting state, and the election-night opening view).
- House, Upper house: switches to Regions. House, Lower house: back to Electorates.
Usage: python3 tools/map_default_units_20261201.py site/index.html
"""
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:100], s.count(old))
    s = s.replace(old, new)
rep("layer: 'dots', bound: 'auto', unit: 'booth', showDay: true", "layer: 'dots', bound: 'auto', unit: 'contest', showDay: true")
rep("state.metric = 'projwin'; state.unit = 'booth'; el('sel-election').value = state.election; el('sel-metric').value = 'projwin'; for (const o of el('seg-unit').querySelectorAll('button')) o.setAttribute('aria-pressed', o.dataset.v === 'booth');",
    "state.metric = 'projwin'; state.unit = 'contest'; el('sel-election').value = state.election; el('sel-metric').value = 'projwin'; for (const o of el('seg-unit').querySelectorAll('button')) o.setAttribute('aria-pressed', o.dataset.v === 'contest');")
rep("el('f-party').hidden = true; if (state.unit !== 'booth') setUnit('booth'); else if (mapReady) renderMap(); } }",
    "el('f-party').hidden = true; if (state.unit !== 'contest') setUnit('contest'); else if (mapReady) renderMap(); } }")
rep("    HOUSE.last = null; state.metric = 'lclead'; syncHouse(); sm.value = 'lclead'; sm.dispatchEvent(new Event('change'));",
    "    HOUSE.last = null; state.metric = 'lclead'; syncHouse(); sm.value = 'lclead'; if (state.unit !== 'lc') setUnit('lc'); sm.dispatchEvent(new Event('change'));   // the upper house opens on Regions: who is elected")
rep("state.metric = m; if (state.unit === 'lc') state.unit = 'booth'; HOUSE.last = null;", "state.metric = m; if (state.unit === 'lc') state.unit = 'contest'; HOUSE.last = null;")
rep('<div class="seg" id="seg-unit"><button data-v="booth" aria-pressed="true">Booths</button><button data-v="contest" aria-pressed="false">Electorates</button>',
    '<div class="seg" id="seg-unit"><button data-v="booth" aria-pressed="false">Booths</button><button data-v="contest" aria-pressed="true">Electorates</button>')
rep('<div class="field"><label>Draw booths as</label>', '<div class="field" hidden><label>Draw booths as</label>')
rep('<p class="hint" id="unit-hint">Election-day booths only. Early, postal and absent votes are counted at electorate level and are shown in the booth panel for context.</p>',
    '<p class="hint" id="unit-hint">Whole electorates, every vote type. This is what decides who is elected.</p>')
rep("if (em) em.textContent = u === 'lc' ? 'Click a region for its count so far, our projection of its five seats, and a link to the region page.' : 'Click a booth",
    "if (em) em.textContent = u === 'lc' ? 'Click a region for its count so far, our projection of its five seats, and a link to the region page.' : u === 'contest' ? 'Click an electorate for its count and our projection, or switch to Booths to see every polling place.' : 'Click a booth")
rep('<aside class="detail" id="detail"><div class="empty">Click a booth to see its results and how the same venue has voted across elections, or switch to Electorates and click a seat for the full result.</div></aside>',
    '<aside class="detail" id="detail"><div class="empty">Click an electorate for its count and our projection, or switch to Booths to see every polling place.</div></aside>')
open(p, 'w').write(s); print('ok')
