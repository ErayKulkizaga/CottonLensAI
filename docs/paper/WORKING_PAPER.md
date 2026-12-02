# Where USDA's Cotton Forecasts Miss: Revision Smoothing, Harvested-Area Anchoring, and a Preregistered Out-of-Sample Re-test

**Eray Kulkizaga** · Independent researcher, Türkiye · Working paper draft, 16 November 2026, revised 1 December 2026 after a pre-outreach audit (`docs/AUDIT_PRE_OUTREACH_20261201.md`) · Code and evidence: `github.com/ErayKulkizaga/CottonLensAI`

> Draft for review. Every number below is reproduced from committed evidence files; see the reproducibility section. AI coding tools (OpenAI Codex, Anthropic Claude) wrote and ran most of the code under the author's direction; all decisions about scope, unsealing and publication were the author's.

## Summary in plain language
Each fall USDA forecasts how many Texas cotton acres will be harvested; in drought years many planted acres are abandoned. I test whether USDA's in-season forecast adjusts too slowly to a public drought signal (the share of the crop rated poor or very poor in USDA's weekly Crop Progress report). Adding one correction, fitted only on past years, cut the average Texas forecast error from 14.6% to 8.0% (2008-2025, Sep-Dec reports). Texas is where I found the pattern, so this is a real-time demonstration, not independent proof. In Oklahoma and Kansas the result is only borderline (p = 0.045), and production gains are not statistically significant. All tests were preregistered, failures are reported, and 2026 forecasts are locked for scoring in May 2027. The technical abstract follows.

## Abstract
USDA's monthly Crop Production forecasts are the benchmark for the US cotton market. Earlier work found that their revisions are positively correlated ("smoothing"), but that adjusting for it gives weak and unstable gains. We re-test that finding under a leakage-controlled protocol, with pass rules time-stamped on GitHub's servers before the data that tests them was scored (the repository was made public on 17 November 2026) and with USDA forecasts recovered for seasons never used in development (1985–2011, partly by OCR of scanned reports).

Five results:
1. **Blind out-of-sample gains.** Over all 23 blind seasons, a no-intercept correction estimated only from USDA's own past revisions is closer to the final crop than USDA in 88 of 128 season × report × region comparisons (year-block permutation p = 0.007).
2. **Next-revision direction.** The direction of USDA's next revision is predictable from its last revision 67% of the time on blind cotton seasons (preregistered, p = 0.012), and 57–69% for corn and soybeans. The effect is absent in cotton after 2012.
3. **The source of the error moved.** Decomposing the error into harvested area and yield shows that Texas misses moved from yield (area error about 3.8% at 1 September, 1995–2011) to harvested area (about 14.9%, 2012–2025). USDA's in-season harvested area responds to the publicly reported share of the crop in poor or very poor condition at only about two-thirds of the rate at which final abandonment does.
4. **A real-time area correction, demonstrated on the discovery state.** A one-variable model fitted only on past seasons lowers USDA's in-season Texas harvested-area error (MAPE against the final) from 14.6% to 8.0% over Sep–Dec (`p = 0.0003`; 11.4% to 7.0%, `p = 0.0005`, under the original forecast-denominator metric that was corrected after scoring) and from 15.6% to 12.2% at 1 August (`p = 0.025`). Texas is where the anchoring was discovered, so this is a real-time demonstration, not an independent test. USDA also leaves Texas area unchanged from November to December, so those two months are not independent observations. Results are insensitive to moving the condition cutoff 3–8 days earlier (8.1–8.3%, `p ≤ 0.0004`).
5. **Independent evidence is borderline; production is not significant.** In Oklahoma and Kansas cotton (never used for discovery; leave-one-season-out, not real time) the correction is better in 4 of 4 months, with `p = 0.045` after a parsing fix made after the first run (`p = 0.056`) and `p = 0.050` with a 3-day-earlier cutoff; at 1 August it fails (`p = 0.33`). The mechanism is absent in winter wheat. Corrected production has lower error than USDA in every report month for Texas and the US, but the pooled pre-ginning `p = 0.071–0.078`, and the preregistered dryland-yield scaling (T56) did not beat the unscaled correction in the early months, so T56 fails its own rule.

We report all failed tests and release the recovered forecast archive.

## 1. Introduction
- **Literature.** Nordhaus (1987) defines efficient revisions; positive revision correlation is "smoothing".
  - Isengildina-Massa, MacDonald & Xie (2012) found smoothing to be the most persistent inefficiency in USDA cotton forecasts.
  - Isengildina-Massa et al. (2013) showed that correcting for it improves accuracy only for some series, and that the coefficients are unstable.
  - Goyal & Adjemian (2023) argue that the cause is information rigidity (costly or noisy data) rather than deliberate smoothing.
  - **Abandonment is known to be under-forecast at the national level.** Sawadgo (2023) shows that US upland abandonment ended above USDA's August forecast in 15 of the previous 19 seasons, by about 2 percentage points on average.
  - **Condition ratings are known to track abandonment.** Pro Farmer (Langford 2026) regresses national abandonment on third-week-of-August condition ratings over 40 years; its 2026 estimate (23.4%) is essentially USDA's. This suggests USDA's national figure already reflects conditions; USDA's outlook describes regional abandonment as 10-year averages adjusted for Southwest crop conditions (ERS 2021).
  - Hudson (2023) documents a rising trend in Texas abandonment and its links to ENSO and crop insurance.
- **Contributions.** Taking the national under-forecast and the condition–abandonment link as known, this paper quantifies them at the **state level** (Texas; Oklahoma and Kansas as the independent check):
  - the post-2012 shift of USDA's Texas error from yield to harvested area, from an exact area/yield decomposition over 1995–2025;
  - USDA's in-season harvested area responds to the public poor/very-poor share at 0.65–0.69 of the rate at which final abandonment does (2012–2025), a specific, measurable form of information rigidity;
  - the area–yield offset that keeps most of the area gain from reaching production (only 36% passes through);
  - a real-time, preregistered (server time-stamped) area correction, with dated 2026 forward locks for Texas, Oklahoma and Kansas;
  - a leakage-audited re-test of revision smoothing with blind seasons;
  - an open archive of recovered 1985–2011 monthly forecasts.

## 2. Data
- **USDA forecasts:**
  - 2012–2025: NASS QuickStats.
  - 1995–2011: parsed from Crop Production text reports.
  - 1985–1994: OCR of scanned reports, keeping only rows that satisfy production = area × yield within 3%, with each report's states summing to the US within 2–10%.
  - Validation: parsed values equal QuickStats in 153/153 cotton and 441/441 corn/soybean overlap cells (2012–2013).
- **Finals:** NASS annual estimates.
- **Crop condition:** NASS Crop Progress, weekly share rated poor or very poor; the last week ending before the 1st of the report month.
- **Drought:** US Drought Monitor, county shares weighted by cotton planted area.
- **Recovered archive:** `docs/research_package/data/usda_monthly_forecasts_recovered_1985_2011.csv` (5,088 rows).

## 3. Protocol
- **Rolling fits.** Every model is fitted only on seasons before the one predicted.
- **Preregistration.** Pass rules were written and pushed to GitHub before the test was scored; GitHub's server-side push events (archived 1 Dec 2026) show each preregistration 3–64 minutes before its evidence. The repository was private until 17 November 2026, so earlier preregistrations are time-stamped, not publicly posted. A push time cannot prove that data was not viewed locally, and Texas 2012–2025 had already been examined when T49/T51 were written (Texas is the discovery set). Amendments are dated and limited to data or parsing fixes, and invalid runs are kept; two amendments made after scoring (T49 omitted-zero rows, T51 MAPE denominator) are reported with both results.
- **Inference.** Year-block sign-flip permutation (20,000 draws) treats each season as one unit. Holm and Benjamini–Hochberg corrections are reported for multi-cell results.
- **Point in time.** Condition data are the last Crop Progress week ending before the 1st of the report month, released by the 2nd of the month, about a week or more before the Crop Production report it adjusts. A robustness run moves the cutoff 3 and 8 days earlier (`research/evidence/pvp-timing-sensitivity-20261201.json`).
- **Reproduction.** A single command (`python research/reproduce.py`) reproduces the headline results.

## 4. Results
### 4.1 Revision smoothing, re-tested
- **2002–2025.** The rolling no-intercept correction has a lower mean absolute percentage error than USDA in all 12 report × region cells, but no cell survives Holm/BH correction.
- **Coefficient decay.** The coefficient decays from 0.03–0.08 to 0.003–0.019.
- **Published-style adjustment.** A series-level adjustment with an intercept (Isengildina-Massa et al. 2013) is better in 6 of 8 cells.
- **Blind eras.** Frozen 2000–2025 coefficients fail on 1985–1999. Re-estimated within each blind era, the rule beats USDA in 7 of 8 cells (1987–1999) and, pooled with 2002–2011, in 88 of 128 comparisons (p = 0.007).
- **Disclosure:** the decision to pool the two blind eras was made after both were scored. It uses every blind season.
- **Next-revision direction (T50).** Persistence predicts the sign of USDA's next revision:
  - blind cotton: 66.7% (62/93, p = 0.012); Texas 79%; all states 72%;
  - corn and soybeans: 57–69%;
  - cotton after 2012: 43%.
- **Market test (T52).** A report-day futures test on 2010–2021 is null (p = 0.30). In that era the signal itself no longer works.
- **Market test in the signal era (T55).** On 2000–2009, when the signal called USDA's revision 67% of the time, the report-day futures return in the predicted direction averages +0.47% but is not significant (p = 0.082) and half of it comes from one season (2003).

### 4.2 Where the error comes from
log(final / forecast) = area part + yield part, exactly.
- **Texas.** At 1 Sep the area error is 3.8% in 1995–2011 and 14.9% in 2012–2025; the area share of the error variance is 0.24 and 0.72. USDA's in-season area barely moves between August and December in both periods.
- **United States.** The yield part dominates the US error in both periods.
- **Structural break.** A Chow test at 2012 gives p = 0.0005. The sup-F scan peaks in 2019 (permutation p = 0.055). The change is real, but its date is not pinned.

### 4.3 Anchoring of the harvested area
**Measure.** Final abandonment, 1 − H_final / P, and USDA's in-season abandonment, 1 − H_m / P, are each regressed on the public poor/very-poor share at the survey date.

**Findings, 2012–2025:**
- USDA's slope is 0.65–0.69 of the final's (95% CIs below 1). It was about 0.9 in 2000–2011.
- The correlation between the poor share and USDA's remaining area error is −0.82 to −0.88.
- The frequency of poor conditions did not change between periods; the response of abandonment to them did.

**Real-time correction on the discovery state (T49, T51).** A rolling one-variable model reduces USDA's Texas Sep–Dec area MAPE from 14.6% to 8.0% (`p = 0.0003`) and beats a past-mean bias correction (11.3%, `p = 0.004`); under the original forecast-denominator metric the figures are 11.4%, 7.0% and 9.6%. By month: Sep 14.5 → 8.4, Oct 15.1 → 8.3, Nov 14.3 → 7.6, Dec 14.3 → 7.9. USDA's Texas harvested area is identical in its November and December reports in every season 2012–2025, so the Nov and Dec cells share USDA's error and are not independent; the year-block test treats each season as one unit. At 1 August (T56) the error falls from 15.6% to 12.2% (`p = 0.025`).

**Timing robustness (post hoc, 1 Dec 2026).** With the condition cutoff 3 or 8 days earlier, Texas Sep–Dec MAPE is 8.11% / 8.28% (`p = 0.0003` / `0.0004`) and 1 August `p = 0.027` / `0.033`.

**Independent tests:**

| Setting | Result |
|---|---|
| Oklahoma + Kansas cotton (leave-one-season-out) | **borderline support**: corr −0.62, 4/4 months better, p = 0.045 after T49 Amendment 1, a parsing fix made after the first run (p = 0.056, 6 omitted-zero rows dropped); p = 0.050 with a 3-day-earlier cutoff, 0.042 with 8 days. 1 August area (T56): fails, p = 0.33 |
| Winter wheat | none |
| Grain sorghum (T54) | the same negative relation (corr −0.44), but the correction does not beat USDA's already small area errors (p = 0.70) |

**Why the area gain does not carry over (B2, descriptive; T56, preregistered).** After 2012 the Texas area and yield parts of USDA's error move in opposite directions: corr −0.57 over Sep–Dec (Dec −0.92), slope of the yield part on the area part −0.42; before 2012 the correlation was +0.21. When USDA overstates harvested area it understates yield per harvested acre, because the fields written off are low-yielding dryland fields (and by Nov–Dec NASS aligns production with ginnings while leaving area anchored). Only 36% of the unscaled anchoring model's gain on area survives into production.

**Production (T51, T53, T56).** Area-corrected Texas production is better than USDA in 4 of 4 months on Sep–Dec after 2008 (`p = 0.135`, T51). T56 (preregistered 28 Nov 2026, after the 17 Nov decision to stop new hypothesis tests; the name was reused from a shelved market test) scaled the area adjustment by historical non-irrigated/all-practices yield (`rho ≈ 0.72`). Production MAPE is below USDA's in every report month (`Aug–Dec`) for Texas and the US, but the preregistered pre-ginning (`Aug–Oct`) pooled tests fail: US `6.27% → 5.66%` (`p = 0.071`), Texas `15.3% → 13.3%` (`p = 0.078`), Oklahoma/Kansas `p = 0.078` (worse than USDA at 1 August). The rule also required the scaled correction to beat the unscaled one; in the early months it does not (Texas 13.3% vs 13.0%, US 5.66% vs 5.52%), so the gain comes from the area correction itself, and scaling helps only in December. **T56 fails.** Single-month cells are not interpreted, as none is corrected for multiple comparisons.

## 5. What did not work
The project's ledger records 56 numbered trials and many more in an earlier price phase:
- daily price forecasting (about 33,000 model fits, no edge over a no-change forecast);
- satellite county models;
- a histogram CNN on MODIS (data-starved);
- bias corrections that broke when USDA's bias reversed in 2022–2025;
- Landsat abandonment signals that missed 2023;
- corn/soybean production corrections;
- the frozen-coefficient blind tests;
- the market tests (2010–2021 and 2000–2009).

They are reported with the same detail as the successes.

## 6. Forward tests (dated in git)
- **2026 US production:** 12,763,510 bales (USDA Nov 12,794,000).
- **Texas harvested area:** 3,258,029 acres (USDA 3,900,000; CAL1 real-time 80% interval 2.62–4.06 M, `model_v1` hindsight interval 2.92–3.64 M).
- **Directions of the 10 Dec 2026 revision:** US down, Texas down.
- **Oklahoma and Kansas harvested area (independent states):** 243,609 and 67,878 acres (USDA 320,000 and 77,000).
- **Monitor.** A public, hash-chained monitor (`research/monitor/`) reproduced these locks from the report text and will log every report.
- **Scoring:** 10 Dec 2026 for the revision directions; May 2027 for the finals.

## 7. Limitations
- Few seasons per test (14–26).
- Texas was the discovery state for the anchoring; its real-time result is a demonstration, and independent support (Oklahoma/Kansas) is borderline and rests partly on a post-scoring parsing fix.
- Preregistrations before 17 November 2026 were time-stamped in a private repository, not publicly posted.
- The blind-era pooling was chosen after seeing the eras.
- The cause of the post-2012 change (FSA failed-acre timing, dryland economics) is untested.
- Intervals: in-sample conformal intervals under-cover (64% for 80%), and so do hindsight out-of-sample quantiles applied in real time (52%). Only a doubled real-time quantile calibrates (CAL1: 83% / 93%), and it is wide (about ±16% of area at 80%); the Texas 2026 80% interval (2.62–4.06 M acres) includes USDA's figure.

## References
- Economic Research Service, USDA (2021). *Cotton and Wool Outlook*, CWS-21f, June 2021.
- Goyal, R. & Adjemian, M. K. (2023). Information rigidities in USDA crop production forecasts. *American Journal of Agricultural Economics* 105(5), 1405–1425.
- Hudson, D. (2023). Understanding Texas cotton abandonment: climate, weather, and insurance. Briefing Paper BP-23-01, International Center for Agricultural Competitiveness, Texas Tech University.
- Isengildina, O., Irwin, S. H. & Good, D. L. (2013). Do big crops get bigger and small crops get smaller? *Journal of Agricultural and Applied Economics* 45(1), 95–107.
- Isengildina-Massa, O., MacDonald, S. & Xie, R. (2012). A comprehensive evaluation of USDA cotton forecasts. *Journal of Agricultural and Resource Economics* 37(1), 98–113.
- Isengildina-Massa, O., MacDonald, S., Xie, R. & Sharp, J. (2013). Smoothing in USDA's commodity forecasts. NCCC-134 Conference, St. Louis.
- Langford, S. (2026). Cotton crop conditions point to abandonment rates rising from 2025. *Pro Farmer*, 24 August 2026.
- Nordhaus, W. D. (1987). Forecasting efficiency: concepts and applications. *Review of Economics and Statistics* 69(4), 667–674.
- Sawadgo, W. (2023). How is the cotton crop looking in 2023? *Southern Ag Today*, 21 August 2023.
- You, J., Li, X., Low, M., Lobell, D. & Ermon, S. (2017). Deep Gaussian process for crop yield prediction based on remote sensing data. *AAAI*.

## Reproducibility
- `python research/reproduce.py` re-runs the 13 headline results, including Texas area (T51 and standard-MAPE amendment), Oklahoma/Kansas (T49 amendment 1), 1 August area and early production (T56), T50 and the pooled blind test; 13/13 match. The pooled step re-derives the pool from the committed per-era results.
- The preregistrations are in `docs/prereg/` (`T39` to `T56`, `LINK1`, `CAL1`) and the evidence files in `research/evidence/`.
- `research/crop_nowcast/pvp_timing_sensitivity.py` re-runs T49, T51 and T56 with earlier condition cutoffs.
- Reproduction reads cached public NASS data; outside users must re-pull it with their own NASS API key (pull scripts are named in each evidence file).
- The trial ledger is `docs/CROP_NOWCAST_TRIALS.md`.
