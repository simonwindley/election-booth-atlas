# Party-code clean-up, after the 2026 declarations (queued 3 Dec 2026)

Do this once the lower house is declared (by 15 Dec) and the upper house (16-18 Dec), so nothing changes mid-count.
Run `python3 -m src.verify_parties` first and last; it should end clean (exit 0).

## 1. Codes shared by unrelated parties (src/parties.py, then rebuild)
- **Reason / Rise Up Australia (RUA).** Fiona Patten's Reason Party (vic2018, vic2022, fed2019, fed2022) is coded RUA, Rise Up Australia's code.
  CANON has 'RUA' twice ('Rise Up Australia' then 'Reason'); the name rule `reason -> RUA` and AEC 'REAS' -> 'RUA'. Give Reason its own code (e.g. RSN, which SUB_NAME in index.html already knows).
- **Freedom Party / Sex Party / Reason (FRP).** The Sex Party (fed2010-16) and 'Reason Australia' (Senate fed2022) share FRP with the Freedom Party of Victoria (vic2022 onwards).
  Rule `sex party|reason -> FRP` and AEC 'ASXP' -> 'FRP'. Sex Party -> Reason lineage (RSN); Freedom Party keeps FRP.
- **Country Alliance (CYA).** Shares CYA with the Australian Federation Party (fed2022 lower house) and Trumpet of Patriots (fed2025 lower house).
  Federation Party -> own code (AFP, in SUB_NAME); Trumpet of Patriots -> UAP like its Senate entry. (index.html SUB_NAME maps CYA to 'Companions and Pets': check.)
- **Socialist Alliance (SAL).** Switch on the name rule held back in src/parties.py so the live feed and Victorian data use SAL; then key the site's flowParty on SAL (to VSP flows) and re-key the upper-house cards (raw/htv/cards_vic2026_lc.json uses OTH:<letter>).

## 2. Big parties filed as Other
Consistent codes across sources: Victorian 2014 has AUSTRALIAN COUNTRY ALLIANCE, RISE UP AUSTRALIA PARTY, SEX PARTY and SOCIALIST ALLIANCE as OTH while the federal data codes them.
New codes worth giving: The West Party (2026: 3,915 Werribee, 3,151 Williamstown), Australia First, Gerard Rennick People First, Voice for the West, Drug Law Reform, Hope Party.
Anything left as Other on purpose goes in data/party_code_exceptions.json (big_other).

## 3. Rebuild and refit
- Rebuild data/elections.sqlite from raw (src.build_db) with the new rules (sqlite: use `pragma journal_mode=MEMORY`; the connected folder can't delete journal files), then src.export_site.
- Rebuild data/national.sqlite (it is empty: 0 bytes since 25 Nov), then refit: `python3 -m src.pref_flows && python3 -m src.onp_flows`.
  pref_flows.json currently carries the pre-3-Dec onp_adjusted block (see its note).
- Add the new codes to KEEP in src/pref_flows.py where there are enough exclusions; check validation (2018 -> 2022: 75/76 pairs, mean 1.84, median 1.23 before).
- Rerun the 2022 checks (python3 -m src.verify data/vic2022 ...) and compare the site's historical modelled results before/after.
