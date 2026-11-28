"""T56 (docs/prereg/T56_DRYLAND_MARGINAL_PRODUCTION_PREREG_20261128.md):
1 August harvested-area anchoring and pre-ginning cotton production (AUG, SEP, OCT)
with physical dryland marginal-yield scaling (rho = historical non-irrigated / all-practices yield).

  pull  out_dir             QuickStats 2000-2007 state upland cotton yields by practice for TX, OK, KS
  run   t56_dir out.json    run Part A (1 Aug area) and Part B (early-season production: TX, OK+KS, US)
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from research.crop_nowcast.nass_pull import nass_key
from research.crop_nowcast.state_model import nass_state
from research.crop_nowcast.t49_anchoring import evaluate as eval_loso
from research.crop_nowcast.t49_anchoring import pvp_at, qs
from research.crop_nowcast.t51_area_production import block_p, ols

O = ROOT / 'output'
ALL_M = {'AUG': 8, 'SEP': 9, 'OCT': 10, 'NOV': 11, 'DEC': 12}
EARLY = ('AUG', 'SEP', 'OCT')
LATE = ('NOV', 'DEC')
PLAINS = ('TX', 'OK', 'KS')
FIRST, MIN_TRAIN = 2008, 8


def cmd_pull(out_dir):
    key = nass_key()
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for st in PLAINS:
        for y in range(2000, 2008):
            for r in qs(key, commodity_desc='COTTON', class_desc='UPLAND', statisticcat_desc='YIELD',
                        unit_desc='LB / ACRE', agg_level_desc='STATE', state_alpha=st, year=str(y)):
                if r.get('reference_period_desc') == 'YEAR' and r.get('domain_desc', 'TOTAL') == 'TOTAL':
                    s = str(r.get('Value', '')).replace(',', '').strip()
                    if s.replace('.', '', 1).isdigit():
                        rows.append({'state': st, 'year': y, 'practice': r['prodn_practice_desc'], 'v': float(s)})
    if not rows:
        raise ValueError('QuickStats returned no pre-2008 practice yields')
    pd.DataFrame(rows).to_csv(out / 'state_yield_2000_2007.csv', index=False)
    print('saved pre-2008 practice yields:', len(rows))


def practice_yields(t56_dir):
    p0 = Path(t56_dir) / 'state_yield_2000_2007.csv'
    early = pd.read_csv(p0, usecols=['state', 'year', 'practice', 'v'])
    if early.empty:
        raise ValueError(f'No pre-2008 practice yields in {p0}')
    parts = [early]
    d = pd.DataFrame(json.loads((O / 'crop-nowcast-t39/nass/state_yield.json').read_text())['data'])
    d = d[(d.reference_period_desc == 'YEAR') & d.state_alpha.isin(PLAINS)].copy()
    d['v'] = pd.to_numeric(d.Value.str.replace(',', ''), errors='coerce')
    d['year'] = d.year.astype(int)
    parts.append(d[['state_alpha', 'year', 'prodn_practice_desc', 'v']].rename(
        columns={'state_alpha': 'state', 'prodn_practice_desc': 'practice'}))
    y = pd.concat(parts).dropna(subset=['v']).drop_duplicates(['state', 'year', 'practice'])
    piv = y.pivot_table(index=['state', 'year'], columns='practice', values='v')
    return piv


def dryland_rho(piv, state, year):
    """Historical ratio mean(Y_non_irrigated) / mean(Y_all) strictly on seasons < year; 1.0 if < 3 paired seasons."""
    if state not in piv.index.get_level_values(0) or 'NON-IRRIGATED' not in piv.columns or 'ALL PRODUCTION PRACTICES' not in piv.columns:
        return 1.0
    sub = piv.loc[state]
    sub = sub[sub.index < year][['NON-IRRIGATED', 'ALL PRODUCTION PRACTICES']].dropna()
    if len(sub) < 3 or sub['ALL PRODUCTION PRACTICES'].mean() <= 0:
        return 1.0
    return float(np.clip(sub['NON-IRRIGATED'].mean() / sub['ALL PRODUCTION PRACTICES'].mean(), 0.0, 1.0))


def load_panel():
    """All 17 upland states + US, 2000-2025, months AUG..DEC: area_m, area_final, prod_m, prod_final."""
    f48 = pd.read_csv(O / 'crop-nowcast-t48/forecasts_area_yield.csv')
    f48 = f48[(f48.year >= 2000) & (f48.year <= 2011) & f48.month.isin(ALL_M)][['state', 'year', 'month', 'area', 'prod']]
    fin48 = pd.read_csv(O / 'crop-nowcast-t48/finals_area_yield.csv')
    fa48 = fin48[fin48.stat == 'AREA HARVESTED'].set_index(['state', 'year']).v
    fp48 = fin48[fin48.stat == 'PRODUCTION'].set_index(['state', 'year']).v

    sh = nass_state(O / 'crop-nowcast-t39/nass', 'state_harvested')
    sp = nass_state(O / 'crop-nowcast-t39/nass', 'state_production')
    uh = nass_state(O / 'crop-nowcast-t39/nass', 'us_harvested')
    up = nass_state(O / 'crop-nowcast-t39/nass', 'us_production')

    def fc_post12(df, is_us=False):
        x = df[(df.year >= 2012) & df.reference_period_desc.str.endswith('FORECAST')].copy()
        x['month'] = x.reference_period_desc.str[7:10]
        x = x[x.month.isin(ALL_M)]
        x['state'] = 'US' if is_us else x.state_alpha
        return x[['state', 'year', 'month', 'v']]

    a12 = pd.concat([fc_post12(sh), fc_post12(uh, True)]).rename(columns={'v': 'area'})
    p12 = pd.concat([fc_post12(sp), fc_post12(up, True)]).rename(columns={'v': 'prod'})
    post12 = p12.merge(a12, on=['state', 'year', 'month'], how='left')

    fa12 = pd.concat([
        sh[(sh.year >= 2012) & (sh.reference_period_desc == 'YEAR')].assign(state=lambda x: x.state_alpha)[['state', 'year', 'v']],
        uh[(uh.year >= 2012) & (uh.reference_period_desc == 'YEAR')].assign(state='US')[['state', 'year', 'v']],
    ]).set_index(['state', 'year']).v
    fp12 = pd.concat([
        sp[(sp.year >= 2012) & (sp.reference_period_desc == 'YEAR')].assign(state=lambda x: x.state_alpha)[['state', 'year', 'v']],
        up[(up.year >= 2012) & (up.reference_period_desc == 'YEAR')].assign(state='US')[['state', 'year', 'v']],
    ]).set_index(['state', 'year']).v

    fa = pd.concat([fa48[fa48.index.get_level_values(1) <= 2011], fa12])
    fp = pd.concat([fp48[fp48.index.get_level_values(1) <= 2011], fp12])

    d = pd.concat([f48, post12], ignore_index=True).drop_duplicates(['state', 'year', 'month'])
    d['area_final'] = [fa.get((s, y), np.nan) for s, y in zip(d.state, d.year)]
    d['prod_final'] = [fp.get((s, y), np.nan) for s, y in zip(d.state, d.year)]
    return d


def score_early_prod(df, months=EARLY):
    sub = df[df.month.isin(months)].copy()
    sub['e_usda'] = 100 * np.abs(sub['prod'] / sub.prod_final - 1)
    sub['e_rho'] = 100 * np.abs(sub.prod_hat_rho / sub.prod_final - 1)
    sub['e_full'] = 100 * np.abs(sub.prod_hat_full / sub.prod_final - 1)
    by_m = {m: {
        'seasons': int(sub[sub.month == m].year.nunique()),
        'usda_mape': float(sub[sub.month == m].e_usda.mean()),
        'marginal_rho_mape': float(sub[sub.month == m].e_rho.mean()),
        'unscaled_area_mape': float(sub[sub.month == m].e_full.mean()),
        'month_p_vs_usda': block_p((sub[sub.month == m].e_usda - sub[sub.month == m].e_rho).groupby(sub[sub.month == m].year).mean()),
    } for m in months if (sub.month == m).any()}
    gain_y = (sub.e_usda - sub.e_rho).groupby(sub.year).mean()
    better = int(sum(v['marginal_rho_mape'] < v['usda_mape'] for v in by_m.values()))
    return {
        'by_month': by_m,
        'months_better_than_usda': better,
        'n_months': len(by_m),
        'pooled_usda_mape': float(sub.e_usda.mean()),
        'pooled_marginal_rho_mape': float(sub.e_rho.mean()),
        'pooled_unscaled_area_mape': float(sub.e_full.mean()),
        'mean_gain_pts': float(gain_y.mean()),
        'years_won': int((gain_y > 0).sum()),
        'years_lost': int((gain_y < 0).sum()),
        'year_block_p': block_p(gain_y),
    }


def evaluate_panel(panel, cond, piv):
    panel = panel[panel.year.between(2000, 2025)]  # frozen T56 evaluation window, including LOSO training
    plains = panel[panel.state.isin(PLAINS)].copy()
    plains['pvp'] = [pvp_at(cond, 'COTTON', s, int(y), ALL_M[m]) for s, y, m in zip(plains.state, plains.year, plains.month)]
    plains['e_area'] = np.log(plains.area_final / plains.area)

    # Part A1: Texas 1 Aug harvested area (rolling 2008-2025)
    tx_aug = plains[(plains.state == 'TX') & (plains.month == 'AUG')].dropna(subset=['area', 'area_final', 'pvp']).sort_values('year')
    a1_rows = []
    for y in sorted(tx_aug.year.unique()):
        tr = tx_aug[tx_aug.year < y]
        if y < FIRST or tr.year.nunique() < MIN_TRAIN:
            continue
        te = tx_aug[tx_aug.year == y].iloc[0]
        a, b = ols(tr.pvp, tr.e_area)
        eh = float(a + b * te.pvp)
        eh_bias = float(tr.e_area.mean())
        a1_rows.append({
            'year': int(y), 'pvp': float(te.pvp), 'e_area': float(te.e_area), 'eh_anchor': eh, 'eh_bias': eh_bias,
            'mape_usda': 100 * abs(float(te.area / te.area_final - 1)),
            'mape_bias': 100 * abs(float(np.expm1(eh_bias - te.e_area))),
            'mape_anchor': 100 * abs(float(np.expm1(eh - te.e_area))),
        })
    a1 = pd.DataFrame(a1_rows)
    part_a1 = {
        'seasons': [int(a1.year.min()), int(a1.year.max()), len(a1)],
        'usda_mape': float(a1.mape_usda.mean()),
        'bias_mape': float(a1.mape_bias.mean()),
        'anchor_mape': float(a1.mape_anchor.mean()),
        'p_vs_usda': block_p(a1.mape_usda - a1.mape_anchor),
        'p_vs_bias': block_p(a1.mape_bias - a1.mape_anchor),
        'years_won_vs_usda': int((a1.mape_anchor < a1.mape_usda).sum()),
    }
    part_a1['pass'] = bool(part_a1['anchor_mape'] < part_a1['usda_mape']
                           and part_a1['anchor_mape'] < part_a1['bias_mape']
                           and part_a1['p_vs_usda'] < 0.05)

    # Part A2: OK + KS 1 Aug harvested area (independent states, LOSO 2000-2025)
    okks_aug = plains[plains.state.isin(('OK', 'KS')) & (plains.month == 'AUG')].dropna(subset=['area', 'area_final', 'pvp']).copy()
    okks_aug_for_loso = okks_aug[['state', 'year', 'month', 'area', 'area_final', 'pvp']].rename(columns={'area_final': 'final'})
    part_a2 = eval_loso(okks_aug_for_loso, {'AUG': 8}, 'loso')

    # Part B: Rolling production predictions (2008-2025) for TX and OK+KS across AUG..DEC
    pred_rows = []
    for m in ALL_M:
        tx_m = plains[(plains.state == 'TX') & (plains.month == m)].dropna(subset=['area', 'area_final', 'pvp', 'prod', 'prod_final'])
        okks_m = plains[plains.state.isin(('OK', 'KS')) & (plains.month == m)].dropna(subset=['area', 'area_final', 'pvp', 'prod', 'prod_final'])
        for y in range(FIRST, 2026):
            # TX rolling fit
            tr_tx = tx_m[tx_m.year < y]
            te_tx = tx_m[tx_m.year == y]
            if tr_tx.year.nunique() >= MIN_TRAIN and len(te_tx):
                a, b = ols(tr_tx.pvp, tr_tx.e_area)
                r = te_tx.iloc[0]
                eh = float(a + b * r.pvp)
                rho = dryland_rho(piv, 'TX', y)
                pred_rows.append({
                    'state': 'TX', 'year': y, 'month': m, 'pvp': float(r.pvp), 'eh_area': eh, 'rho': rho,
                    'prod': float(r['prod']), 'prod_final': float(r.prod_final),
                    'prod_hat_rho': float(r['prod'] * np.exp(rho * eh)),
                    'prod_hat_full': float(r['prod'] * np.exp(eh)),
                })
            # OK + KS pooled rolling fit
            tr_ok = okks_m[okks_m.year < y]
            te_ok = okks_m[okks_m.year == y]
            if tr_ok.year.nunique() >= MIN_TRAIN and len(te_ok):
                a, b = ols(tr_ok.pvp, tr_ok.e_area)
                for _, r in te_ok.iterrows():
                    eh = float(a + b * r.pvp)
                    rho = dryland_rho(piv, r.state, y)
                    pred_rows.append({
                        'state': r.state, 'year': y, 'month': m, 'pvp': float(r.pvp), 'eh_area': eh, 'rho': rho,
                        'prod': float(r['prod']), 'prod_final': float(r.prod_final),
                        'prod_hat_rho': float(r['prod'] * np.exp(rho * eh)),
                        'prod_hat_full': float(r['prod'] * np.exp(eh)),
                    })
    preds = pd.DataFrame(pred_rows)

    tx_preds = preds[preds.state == 'TX']
    b1_early = score_early_prod(tx_preds, EARLY)
    b1_early['pass'] = bool(b1_early['months_better_than_usda'] == 3
                            and b1_early['pooled_marginal_rho_mape'] < b1_early['pooled_unscaled_area_mape']
                            and b1_early['year_block_p'] < 0.05)

    okks_preds = preds[preds.state.isin(('OK', 'KS'))]
    b2_early = score_early_prod(okks_preds, EARLY)
    b2_early['pass'] = bool(b2_early['months_better_than_usda'] >= 2 and b2_early['year_block_p'] < 0.05)

    # Part B3: US national production (adjusting TX, OK, KS; other 14 states at USDA)
    st_all = panel[(panel.state != 'US') & (panel.year >= FIRST)].dropna(subset=['prod']).copy()
    st_all = st_all.merge(preds[['state', 'year', 'month', 'prod_hat_rho', 'prod_hat_full']],
                          on=['state', 'year', 'month'], how='left')
    st_all['prod_hat_rho'] = st_all.prod_hat_rho.fillna(st_all['prod'])
    st_all['prod_hat_full'] = st_all.prod_hat_full.fillna(st_all['prod'])
    sums = st_all.groupby(['year', 'month'])[['prod', 'prod_hat_rho', 'prod_hat_full']].sum().reset_index()
    us = panel[(panel.state == 'US') & (panel.year >= FIRST)].dropna(subset=['prod', 'prod_final'])[
        ['year', 'month', 'prod', 'prod_final']].rename(columns={'prod': 'us_usda'})
    usm = us.merge(sums, on=['year', 'month'])
    usm['prod_hat_rho'] = usm.us_usda * usm.prod_hat_rho / usm['prod']
    usm['prod_hat_full'] = usm.us_usda * usm.prod_hat_full / usm['prod']
    usm = usm.drop(columns=['prod']).rename(columns={'us_usda': 'prod'})

    b3_early = score_early_prod(usm, EARLY)
    b3_early['pass'] = bool(b3_early['months_better_than_usda'] == 3 and b3_early['year_block_p'] < 0.05)

    return {
        'A1_tx_aug_area': part_a1,
        'A2_okks_aug_area_loso': {k: v for k, v in part_a2.items() if k != 'months'} | {'months': part_a2['months']},
        'B1_tx_early_production': b1_early,
        'B2_okks_early_production': b2_early,
        'B3_us_early_production': b3_early,
        'secondary_tx_late_production': score_early_prod(tx_preds, LATE),
        'secondary_us_late_production': score_early_prod(usm, LATE),
        'rho_tx_range': [round(float(tx_preds.rho.min()), 4), round(float(tx_preds.rho.max()), 4)],
    }


def cmd_run(t56_dir, out_json):
    cond = pd.read_csv(O / 't49/condition.csv')
    piv = practice_yields(t56_dir)
    panel = load_panel()
    res = evaluate_panel(panel, cond, piv)
    for k, v in res.items():
        print(k, json.dumps(v, default=float)[:700])
    Path(out_json).write_text(json.dumps(res, indent=1, default=float), encoding='utf-8')


if __name__ == '__main__':
    {'pull': cmd_pull, 'run': cmd_run}[sys.argv[1]](*sys.argv[2:])
