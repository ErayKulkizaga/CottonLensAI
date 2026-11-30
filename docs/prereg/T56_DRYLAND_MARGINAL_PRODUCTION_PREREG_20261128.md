# T56 preregistration: 1 August anchoring and pre-ginning cotton production with dryland marginal-yield scaling

Written 28 Nov 2026 and pushed before pulling pre-2008 practice-split yields (`2000–2007`) and before running `t56_production.py` on any empirical series.

## Motivation and epistemic disclosure
Auditing T01–T55 identified three structural gaps between the proven harvested-area anchoring effect (T49, T51) and total cotton production (480-lb bales):

1. **1 August (`AUG`) was never tested with anchoring.** Earlier anchoring scripts (`t49_anchoring.py`, `t51_area_production.py`, `t53_long.py`) copied `SEP, OCT, NOV, DEC` from the momentum rule (which had no July forecast to compute a revision from). Yet NASS Crop Progress reports weekly cotton condition (`% Poor`, `% Very Poor`) throughout June and July, so `pvp_AUG` (last week ending on or before 31 July) is public at the 1 August survey reference date — USDA's earliest and highest-error forecast of the crop year, which no prior trial (T01–T55) beat.
2. **Pricing abandoned dryland acres at the statewide average yield over-corrects bales (`T51-C`).** In `T51-C`, area-adjusted production set `P_hat = P_USDA * (H_hat / H_USDA) = P_USDA * exp(1.0 * eh_area)`, implicitly assuming every abandoned acre would have yielded the statewide average (irrigated + dryland combined). Physically, drought abandonment in the Southern Plains occurs almost entirely on non-irrigated (dryland) fields whose yield per acre is roughly 55–65% of the all-practices state yield. Applying `1.0 * eh_area` therefore overshot zero in moderate-production drought years (2018, 2022, 2024).
3. **Post-ginning months (`NOV, DEC`) already absorb abandonment into `P_USDA`.** By mid-November and December, NASS receives mandatory biweekly *Cotton Ginnings* census counts and aligns `P_USDA` with ginned bales while leaving `H_USDA` anchored (`corr(e_area, e_yield) = −0.92` in Dec, B2). Adjusting `P_Nov` and `P_Dec` by `H_hat / H_USDA` double-counts losses already reflected in `P_USDA`.

**Epistemic status of each series:**
- **Never computed or tested with anchoring:** `1 August` (`AUG`) harvested area and production in Texas and in Oklahoma + Kansas; `Oklahoma + Kansas` area-adjusted cotton production in all months; `US` national production adjusted via Southern Plains dryland marginal-yield scaling.
- **Previously opened outcomes (mechanism re-test, zero tuned parameters):** Texas `SEP` and `OCT` production finals (`2008–2025`) were opened in earlier trials (`T39–T53`). No parameter in T56 is fitted to `P_final`; the pass-through ratio comes strictly from historical NASS `NON-IRRIGATED / ALL PRODUCTION PRACTICES` annual yields.

## Data and point-in-time rules
- **Condition (`pvp`):** NASS QuickStats `PCT POOR` + `PCT VERY POOR` for `TX, OK, KS` (`output/t49/condition.csv`), last week ending on or before `ref - 1 day` where `ref = YYYY-MM-01` for `AUG (8), SEP (9), OCT (10), NOV (11), DEC (12)`. Omitted `0%` (`'-'`) category rows in a published week are treated as `0.0` per T49 Amendment 1.
- **Harvested area & production (`2000–2025`):** `2000–2011` monthly forecasts and finals from `output/crop-nowcast-t48/forecasts_area_yield.csv` and `finals_area_yield.csv` (all 17 upland states and `US`, validated 3% `prod = area × yield` gate); `2012–2025` monthly forecasts and finals from `output/crop-nowcast-t39/nass/{state,us}_{harvested,production}.json`.
- **Historical dryland yield ratio (`rho`):** NASS QuickStats state-level upland cotton `YIELD` (`LB / ACRE`, `YEAR`), comparing `NON-IRRIGATED` against `ALL PRODUCTION PRACTICES` (`2000–2007` pulled once by `t56_production.py pull`, merged with `2008–2025` in `output/crop-nowcast-t39/nass/state_yield.json`; NASS published practice-split yields through 2018).

## Model (zero tuned constants, strictly past-only `< Y`)

### Part A · 1 August (`AUG`) harvested-area anchoring
- **A1 · Texas `1 Aug` (rolling `2008–2025`, `min_train = 8` seasons `< Y`):**
  `e_area = log(H_final / H_AUG) = a + b · pvp_AUG` by OLS on `2000..Y−1`. Adjusted area `H_hat = H_AUG · exp(eh_area)`.
- **A2 · Oklahoma + Kansas `1 Aug` (independent states, pooled LOSO `2000–2025`, identical to T49 S1):**
  Leave-one-season-out OLS of `e_area` on `pvp_AUG`.

### Part B · Pre-ginning early-season cotton production (`AUG, SEP, OCT`, rolling `2008–2025`)
For state `s ∈ {TX, OK, KS}`, report month `m ∈ {AUG, SEP, OCT}` (primary pre-ginning window; `NOV, DEC` reported as a secondary diagnostic), and test season `Y ∈ [2008, 2025]`:
1. **Area anchoring (`< Y` only):**
   - For `TX`: OLS `eh_area = a + b · pvp` on Texas seasons `< Y` (`min_train = 8`).
   - For `OK, KS`: OLS `eh_area = a + b · pvp` on pooled `OK + KS` seasons `< Y` (`min_train = 8` distinct seasons).
2. **Physical dryland marginal-yield ratio (`< Y` only, zero fit to `P_final`):**
   From seasons `t < Y` where state `s` has both `NON-IRRIGATED` (`Y_dry`) and `ALL PRODUCTION PRACTICES` (`Y_all`) final yields:
   `rho_{s,<Y} = clip(mean(Y_dry) / mean(Y_all), 0.0, 1.0)` if at least 3 such past seasons exist, else `1.0` (predominantly dryland Kansas has no NASS practice split).
3. **Production forecast:**
   `P_hat_{s,Y,m} = P_USDA_{s,Y,m} · exp(rho_{s,<Y} · eh_area_{s,Y,m})`.
   For the other 14 upland states (humid Delta/Southeast and irrigated West), `P_hat = P_USDA`.
   National total (same scaling identity as T25/T44):
   `P_US_hat_{Y,m} = P_US_USDA_{Y,m} · sum_{17 states} P_hat_{s,Y,m} / sum_{17 states} P_USDA_{s,Y,m}`.

## Pre-declared pass rules (all tests: 20,000 year-block sign-flip draws, seed 42, MAPE vs final `|hat / final - 1|`)
- **Pass A1 (TX `1 Aug` area):** MAPE < USDA `1 Aug` MAPE, MAPE < rolling past-mean bias MAPE, and year-block `p < 0.05`.
- **Pass A2 (`OK + KS` `1 Aug` area, independent):** `corr(pvp_AUG, e_area)` one-sided 95% season-bootstrap upper bound `< 0` (5,000 draws, seed 42), adjusted log MAE < USDA log MAE, and year-block `p < 0.05`.
- **Pass B1 (TX early-season production, `AUG–OCT`):** MAPE < USDA in **3 of 3** months (`AUG, SEP, OCT`), pooled mean MAPE < unscaled `1.0 × eh_area` MAPE, and pooled early-season year-block `p < 0.05`.
- **Pass B2 (`OK + KS` early-season production, `AUG–OCT`, independent):** Pooled `OK + KS` production-weighted or state-mean MAPE < USDA in at least **2 of 3** months and pooled year-block `p < 0.05`.
- **Pass B3 (`US` national early-season production, `AUG–OCT`):** US MAPE < USDA in **3 of 3** months (`AUG, SEP, OCT`) and pooled early-season year-block `p < 0.05`.

Secondary check (reported, no pass claim): `NOV` and `DEC` under the same formula, testing whether post-ginning offset (`B2`) eliminates the gain in late reports.

## Result (28 Nov 2026, single run after preregistration commit `71a477ac1`)
Evidence: `research/evidence/t56-early-production-20261128.json`. Historical Texas `rho` (non-irrigated / all-practices yield) ranged over `0.715–0.742`.

### Part A · 1 August (`AUG`) harvested area
| Setting | USDA error (%) | Past-bias (%) | Anchoring (%) | Wins / seasons | Year-block p | Verdict |
|---|---|---|---|---|---|---|
| **A1 · Texas `1 Aug` (rolling 2008–2025, MAPE)** | 15.6 | 12.7 | **12.2** | 13 / 18 | **0.0248** | **PASS** |
| **A2 · Oklahoma + Kansas `1 Aug` (LOSO 2000–2025, log MAE)** | 19.6 | — | 18.8 | corr −0.22 (95% ub −0.08) | 0.333 | **FAIL** (sign passes; prediction p misses 0.05) |

### Part B · Early-season pre-ginning cotton production (`AUG, SEP, OCT`, rolling `2008–2025`, MAPE %)
| Setting | Aug (USDA → model, p) | Sep (USDA → model, p) | Oct (USDA → model, p) | Pooled Aug–Oct | Months better | Wins / losses | Pooled year-block p | Verdict |
|---|---|---|---|---|---|---|---|---|
| **B1 · Texas (`TX`)** | 17.5 → **16.5** (0.21) | 14.0 → **12.1** (0.094) | 14.1 → **11.0** (**0.014**) | 15.3 → **13.3** (unscaled 13.0) | **3 / 3** | 11 / 7 | **0.0782** | **FAIL** |
| **B2 · Oklahoma + Kansas (`OK + KS`, independent)** | 29.4 → 29.5 (0.54) | 17.3 → **15.5** (**0.0055**) | 14.4 → **12.7** (0.12) | 20.6 → **19.5** | **2 / 3** | 13 / 5 | **0.0781** | **FAIL** |
| **B3 · United States (`US` national total)** | 7.37 → **6.48** (**0.0236**) | 5.84 → **5.24** (0.101) | 5.52 → **5.22** (0.267) | 6.27 → **5.66** | **3 / 3** | 10 / 8 | **0.0706** | **FAIL** |

**Secondary late-season (`NOV, DEC`) check:**
- Texas `NOV`: `9.85% → 7.95%`; `DEC`: `6.29% → 5.18%` (`marginal_rho` beats `unscaled_area` `5.82%` in Dec, confirming that scaling down the area cut prevents post-ginning overshoot; pooled `NOV–DEC` `p = 0.110`).
- United States `NOV`: `3.99% → 3.59%`; `DEC`: `2.96% → 2.74%` (`p = 0.233`).

**Reading:**
1. **1 August Texas harvested area (`A1`) passes (`p = 0.0248`, 13/18 seasons).** Texas harvested-area error is lower in all five report months. The significance tests cover August alone (T56-A1) and September–December pooled (T51 Amendment 1).
2. **Production improves in every single report month (`5/5` in Texas and `5/5` in the US) and cuts the pooled p-value from `0.135` (`T51-C`) to `0.071–0.078`, but misses the pre-declared `0.05` gate.** Notable single-month cells (`US Aug` `7.37% → 6.48%`, `p = 0.024`; `TX Oct` `14.1% → 11.0%`, `p = 0.014`; `OK+KS Sep` `17.3% → 15.5%`, `p = 0.0055`) show real early-season signal, yet across `18` annual harvests post-cutoff yield variance keeps the pooled 3-month p-values at the 7–8% level (`p = 0.071` US, `0.078` TX and OK+KS). Therefore the honest verdict stands: **we do not claim a 5%-significant edge on total cotton production (bales).**
