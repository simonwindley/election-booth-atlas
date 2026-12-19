# What held, what faded

Generated 2026-12-19 20:49. 7 snapshot(s) on record.

## member_personal_vote

How much is a sitting member worth to their party's vote? The sophomore surge and the open-seat penalty.

| Vital | First | Previous | Latest | Since previous | Since first |
|---|---|---|---|---|---|
| Open-seat penalty (pts) [federal] | -3.44 [-5.02, -1.92] | -3.44 [-5.02, -1.92] | -3.44 [-5.02, -1.92] | held | held |
| Open-seat penalty (pts) [state] | -2.56 [-3.78, -1.36] | -2.56 [-3.78, -1.36] | -2.62 [-3.73, -1.45] | held | held |
| Sophomore gain (pts) [federal] | 1 [-1.11, 3.39] | 1 [-1.11, 3.39] | 1 [-1.11, 3.39] | held | held |
| Sophomore gain (pts) [state] | 4.2 [2.83, 5.57] | 4.2 [2.83, 5.57] | 3.85 [2.59, 5.14] | held | held |

## seat_loss

What predicts a sitting member losing their seat?

| Vital | First | Previous | Latest | Since previous | Since first |
|---|---|---|---|---|---|
| Members beat uniform swing by (pts) | 1.07 | 1.07 | 1.38 | held | held |
| Out-of-sample AUC | 0.943 | 0.943 | 0.957 | held | held |
| Seat spread around uniform swing (pts) | 3.25 | 3.25 | 3.78 | held | held |

## state_government_at_federal

The reverse: do Victorians punish the state government at federal elections?

| Vital | First | Previous | Latest | Since previous | Since first |
|---|---|---|---|---|---|
| Labor state government, federal Labor swing (pts per unit) [all states, pooled] | 0.46 | -0.19 | -0.19 | still negligible | still negligible |
| Labor state government, federal Labor swing (pts per unit) [within states] | 0.39 | -0.28 | -0.28 | still negligible | still negligible |

## seat_swing_deviation

What makes a seat swing more or less than the state? The continuous version of seat_loss, with far more statistical power.

| Vital | First | Previous | Latest | Since previous | Since first |
|---|---|---|---|---|---|
| Open seat effect (pts) | 0.629 [-0.02, 1.29] | 0.629 [-0.02, 1.29] | 0.677 [0.075, 1.26] | held | held |
| Out-of-sample error (pts) | 3.24 | 3.24 | 3.27 | held | held |
| Regional dampening (pts per pt of state swing) | -0.224 [-0.322, -0.104] | -0.224 [-0.322, -0.104] | -0.104 [-0.209, -0.023] | faded | faded |
| Regression to the mean (pts per pt of margin) | -0.073 [-0.098, -0.05] | -0.073 [-0.098, -0.05] | -0.074 [-0.1, -0.051] | held | held |
| Sophomore surge (pts) [Victoria, federal] | 1.08 [0.158, 1.91] | 1.08 [0.158, 1.91] | 1.06 [0.247, 1.82] | held | held |
| Sophomore surge (pts) [Victoria, state] | 2.38 [1.69, 3.03] | 2.38 [1.69, 3.03] | 2.28 [1.69, 2.81] | held | held |

## open_seat_penalty

Why does a retiring member cost their party ~2.6 points of first preferences but much less on the two-party count? Where does the vote go, and is it just regression to the mean?

| Vital | First | Previous | Latest | Since previous | Since first |
|---|---|---|---|---|---|
| Open seat: minor-party first preferences v veteran (pts) | 2.55 [1.39, 3.69] | 2.55 [1.39, 3.69] | 2.85 [1.75, 3.96] | held | held |
| Open seat: party first preferences v veteran (pts) [federal] | -3.61 [-5.16, -2.13] | -3.61 [-5.16, -2.13] | -3.61 [-5.16, -2.13] | held | held |
| Open seat: party first preferences v veteran (pts) [state] | -2.25 [-3.43, -1.22] | -2.25 [-3.43, -1.22] | -2.39 [-3.55, -1.24] | held | held |
| Open seat: two-party v veteran (pts) [federal] | -1.72 [-2.45, -0.97] | -1.72 [-2.45, -0.97] | -1.73 [-2.48, -0.95] | held | held |
| Open seat: two-party v veteran (pts) [state] | -0.81 [-1.61, 0.09] | -0.81 [-1.61, 0.09] | -0.86 [-1.63, 0.03] | held | held |

## hometown_effect

The hometown (friends-and-neighbours) effect: how fast does an independent's first-preference vote fall away with distance from their home base, and does it differ for urban and regional independents?

| Vital | First | Previous | Latest | Since previous | Since first |
|---|---|---|---|---|---|
| Independent decay slope (median) | -0.259 [-0.417, -0.123] | -0.259 [-0.417, -0.123] | -0.259 [-0.417, -0.123] | held | held |
| Independents: share kept at 20 km vs 1 km [all] | 0.54 | 0.54 | 0.54 | held | held |
| Independents: share kept at 20 km vs 1 km [regional] | 0.53 | 0.53 | 0.53 | held | held |
| Independents: share kept at 20 km vs 1 km [urban] | 0.66 | 0.66 | 0.66 | held | held |
| Labor: share kept at 20 km vs 1 km | 0.79 | 0.79 | 0.79 | held | held |

## Not tracked yet

Questions that run but have no vitals listed: economy_followup, member_tenure, member_leaders, transferred_voters, member_outlook_2026, returning_challengers, two_levels_members, federal_member_spillover, federal_government_headwind, notional_results, boundary_effects, primary_swings, demographic_change, mood_model, issues_model, pref_flows, htv_following, ballot_position, site_model_page, onp_effect, weather, leader_sex, astrology, afl, economy.
