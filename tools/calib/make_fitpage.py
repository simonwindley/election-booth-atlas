# builds site/index_fit.html from site/index.html: exposes model internals for the refit (window.__fed) and lets simulateCount replay a given exclusion order
s = open('/tmp/claude-0/sp/eba/site/index.html').read()
k = "if (/[?&]debug\\b/.test(location.search)) window.__atlas ="
assert s.count(k) == 1
hook = ("window.__calReset = () => { CAL_W = null; CAL_SRC = null; LOCAL_W.clear(); projReset(); }; "
        "window.__fed = { D, dopCounts, officialCounts, cbcCand, idx, firstPrefs, ensurePref, prefWeights, simulateCount, LIVE, seatCards, HTV: () => HTV, HTV_BASE, BALLOT: () => BALLOT, adjScaleSeat, localW, calibrated, CALIB_2026, LOCAL_2026, LANG_LA22, ensureHtv, applyCalibFile, CALIB_FILE: () => CALIB_FILE }; ")
s = s.replace(k, hook + k)
k2 = "const x = pool.reduce((a, b) => total(a) <= total(b) ? a : b);"
assert s.count(k2) == 1
s = s.replace(k2, "const ox = opts.order && opts.order[ladder.length]; const x = (ox && piles.has(ox) && pool.includes(ox)) ? ox : pool.reduce((a, b) => total(a) <= total(b) ? a : b);")
open('/tmp/claude-0/sp/eba/site/index_fit.html', 'w').write(s)
print('ok')
