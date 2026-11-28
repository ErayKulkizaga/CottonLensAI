# T53 preregistration: the Texas area correction and production, on the longest available history

Written 16 Nov 2026, before the pre-2000 Texas condition series, the 1985–1994 Texas area forecasts (OCR) or the 1985–1994 area finals were loaded.

## Why
- T51-C: the area-corrected Texas production was better than USDA in 4 of 4 months on 2008–2025, but p = 0.135 with 16–18 seasons.
- QuickStats has a Texas cotton condition series from about 1986.
- The parsed reports give Texas harvested-area forecasts:
  - 1995–2011 from text (T48);
  - 1985–1994 from OCR (T47 stage B), using only rows that pass the production = area × yield gate.

## Design (identical to T51-C except the period)
- **Area error:** e = log(H_final / H_m), Texas, reports Sep–Dec.
- **Signal:** pvp = poor + very poor share of Texas cotton, last week ending on or before the 1st of the report month.
- **Model:** e_hat = a + b · pvp, OLS on all earlier seasons with data (at least 8).
- **Scored:** every season from the first one with 8 earlier seasons through 2025.
- **Adjusted production:** P_hat = P_USDA,m · exp(e_hat), compared with USDA's Texas production forecast.
- **Sources:**
  - production forecasts: the T47 / T45 parsed reports and QuickStats from 2012;
  - finals: QuickStats `YEAR` rows.

## Pass rule
- **PASS:** the mean abs. % production error is below USDA's in at least 3 of 4 months, **and** the pooled year-block p < 0.05 (20,000 draws, seed 42).
- **Also reported:** the same result split into seasons before 2008 (new) and from 2008 (T51), and the area-error results.

## Note stated before running
The anchoring was weaker before 2012 (M1: USDA/final response ratio about 0.9). Adding earlier seasons may therefore dilute the effect rather than strengthen it. The result is reported either way.

## Result (16 Nov 2026) — FAIL
Seasons with 8 earlier seasons of data scored 2001–2025 (data seasons per month: Sep 33, Oct 31, Nov 31, Dec 32).

**Texas production error, mean abs. %: USDA → area-adjusted**
| Period | Sep | Oct | Nov | Dec | Months better | Year-block p |
|---|---|---|---|---|---|---|
| All 2001–2025 | 12.5 → 11.8 | 11.7 → 10.0 | 8.3 → 7.3 | 5.3 → 4.8 | 4 / 4 | 0.19 |
| 2001–2007 | 8.5 → 10.6 | 6.2 → 6.9 | 2.9 → 3.2 | 2.2 → 2.1 | 1 / 4 | 0.96 |
| 2008–2025 | 14.1 → 12.3 | 14.1 → 11.3 | 9.9 → 8.4 | 6.3 → 5.7 | 4 / 4 | 0.12 |

**Reading:**
- Adding early seasons diluted the effect, as stated beforehand. Before 2008 USDA's Texas area error was only about 2%, so there was little to correct, and the correction slightly hurt production in three of four months.
- The production gain lives in the post-2008 regime: consistent, 4 of 4 months, but still not significant at 5%.
- The area result itself holds on the long sample: area error 9.3 → 6.6 % (Sep).
- Evidence: `research/evidence/t53-area-production-long-20261116.json`.

## Amendment 1 (28 Nov 2026, omitted-zero parsing fix; original evidence kept)
The same QuickStats omitted-zero behaviour found in T49 Amendment 1 affected 30 early Texas report cutoffs in 1986–1994 (`1986–1991, 1993, 1994`), when `PCT POOR` was reported (`1–21%`) and `PCT VERY POOR` was `0%` (omitted by QuickStats). Restoring those 30 cutoffs expands the scored history to `1995–2025` (data seasons per month: Sep 37, Oct 37, Nov 35, Dec 39). The original file `research/evidence/t53-area-production-long-20261116.json` is kept; the amended run is `research/evidence/t53-area-production-long-amendment1-20261128.json`:

| Period (amended) | Sep | Oct | Nov | Dec | Months better | Year-block p | Verdict |
|---|---|---|---|---|---|---|---|
| All 1995–2025 | 12.5 → 11.9 | 11.3 → 10.1 | 7.7 → 7.0 | 4.9 → 5.0 | 3 / 4 | 0.265 | **FAIL** |
| 1995–2007 | 9.9 → 11.0 | 7.8 → 8.5 | 3.4 → 4.2 | 3.0 → 4.0 | 0 / 4 | 0.917 | — |
| 2008–2025 | 14.1 → 12.5 | 14.1 → 11.5 | 9.9 → 8.4 | 6.3 → 5.7 | 4 / 4 | 0.135 | — |

The substantive conclusion is reinforced: before 2008 USDA's Texas harvested-area error was only ~2.9–3.5%, so adjusting area hurt production in 4 of 4 months (`1995–2007`), whereas the entire gain lives post-2008.
