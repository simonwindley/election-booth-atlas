# Election checklist: before and after every election

Standing checklist for any election the Atlas projects (state or federal). Add to it whenever something slips through.

## Before polling day (from when nominations close)
1. **Candidates**: load the ballot draw; every candidate has an id, party and ballot position; disendorsed candidates named "<Name> (<Party>, disendorsed)" (check endorsement in the news first).
2. **How-to-vote cards: every registered card accounted for.**
   - Fetch the electoral commission's card register daily until it closes; download every card.
   - Read every card. Multi-seat and statewide sheets go through the template reader (tools/htv_template_extract_2026.py; check it against cards read another way). Image-only cards are read by eye.
   - A card is used only if it is a full 1..N ordering and its number 1 is the registrant (party or independent by name). Third-party cards are kept out.
   - Vote-1, partial and withdrawn cards get an entry with the reason (raw/htv/.../no_order.json), not silence.
   - **Gate: tools/htv_check_2026.py must pass (exit 0) before the model is published.** It fails if any candidate who registered a card has neither a card in the model nor a recorded reason.
   - Spot-check: re-read 10% of cards by eye; any disagreement means re-reading that source in full.
   - Export: tools/htv_export_2026.py -> data/htv/htv_orders_*.csv and htv_cards_*.csv.
3. **Preference model**: follow rates and calibration loaded (site/data/calib_*.json); backtest on the previous election (pair right, winner right, median 2CP miss) and record it.
   - **Repeat candidates**: match every candidate to past runs by name; for repeat independents and minor-party leaders, use their own past flows where they were excluded (or flows into them where they made the final two) alongside the party-type weights. Flag high-profile local independents whose cards may be followed less.
4. **Census joins**: booth catchments and booth -> venue mapping built for the new booths; every election-day booth has a census profile.
   - **Gate: tools/check_booth_locations.py must pass** after any venue rebuild: no booth more than 10 km outside its own district (a name-only match once put Narre Warren North's Mitchell booth in Brunswick for 23 years of results). Fixes go in data/venues/vec_venue_overrides.csv.
5. **Rehearsal**: run election night on a local copy (?rehearse) with last election's feed; projections, dashboard, posts and logs all work; the live loop publishes and the automatic refit runs.
6. **Posting kit**: hashtags, card templates, alt-text habits, captions.md and outreach_log.csv ready.

## Election night and the count
- Watch the live log (live/archive/changes_*.csv); each refit logged in tools/calib/refit_log.md.
- Every call needs the exit-margin check (three-way risk) to pass; close seats stay "too close to call".
- When a projection moves, say why (new votes, refit, or a model fix), and correct publicly if it was our mistake.
- **Upper house**: check the minor parties' flows in the upper-house model against the lower-house count (pooled flows from booth 2CP counts on the night; flows by party from each distribution as it is published). If they disagree, run the projection both ways and show it. (Vic 2026: Senate-based flows had Labor; the lower house said Greens; we lost NV and EV. See to_revisit.md.)

## After the count (distributions published)
1. **Score the projections**: projected v final winner, pair and 2CP in every seat; flows scored separately from winners (see to_revisit.md).
2. **Measure how-to-vote follow rates** from the distributions against data/htv/htv_cards_*.csv, by party, card type, vote type and area; update the model's follow rates and backtest.
3. **Refit** the preference calibration on the final counts; archive the calibration and the count history (live/archive/).
   - **Upper house, on declaration**: replace the projection with the official count, never just remove it. Download each region's distribution of preferences, run tools/lc_official_cbc.py, and check every region prints MATCH against the VEC's elected list. Keep the above/below-the-line split. Rule: never take a view off the site without its replacement.
4. **Retrospective**: what worked, what didn't, keep/stop; add any new failure to this checklist.
5. **Archive** the election's cards, register, feeds and logs so the next election starts from them.
