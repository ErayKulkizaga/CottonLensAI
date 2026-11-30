"""Post-hoc robustness (audit 1 Dec 2026): re-run T49, T51 (standard MAPE) and T56 with earlier condition cutoffs.

Baseline uses the last Crop Progress week ending on or before ref - 1 day (ref = 1st of the report month).
Lag 3 keeps only weeks published before the 1st even when the Monday release slips to Tuesday; lag 8 drops one more week.
Not a hypothesis test; it checks whether the release-date choice drives the results.
Usage: python research/crop_nowcast/pvp_timing_sensitivity.py OUT_JSON   (repo root, PYTHONPATH as for the tests)
"""
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

import research.crop_nowcast.t49_anchoring as T49
import research.crop_nowcast.t51_area_production as T51
import research.crop_nowcast.t56_production as T56

O = Path(__file__).resolve().parents[2] / 'output'


def make_pvp_at(lag):
    def pvp_at(cond, crop, state, year, month):
        c = cond[(cond.crop == crop) & (cond.state == state) & (cond.year == year)]
        c = c[pd.to_datetime(c.week_ending) <= pd.Timestamp(year, month, 1) - pd.Timedelta(days=lag)]
        if c.empty:
            return np.nan
        last = c[c.week_ending == c.week_ending.max()]
        sub = last[last.unit.isin({'PCT POOR', 'PCT VERY POOR'})]
        return float(sub.v.sum()) / 100 if len(sub) else np.nan
    return pvp_at


def run(lag, tmp):
    T49.pvp_at = T56.pvp_at = make_pvp_at(lag)  # T51 reads pvp through T49.cotton_rows
    T51.main(str(O / 't49'), str(tmp / 't51.json'), mape_by_final=True)
    T49.cmd_run(str(O / 't49'), str(tmp / 't49.json'))
    T56.cmd_run(str(O / 't56'), str(tmp / 't56.json'))
    t51, t49, t56 = (json.loads((tmp / f).read_text(encoding='utf-8')) for f in ('t51.json', 't49.json', 't56.json'))
    a = t51['A_area_mae_pct']
    return {
        'T51_tx_area_sep_dec': {'usda_mape': a['usda']['all'], 'anchor_mape': a['anchor']['all'],
                                'p_vs_usda': t51['A_p_anchor_vs']['usda'], 'chow_p_2012': t51['D_break']['chow_p_2012']},
        'T49': {k: {'p': v['year_block_p'], 'months_better': v['months_better'], 'pass': v['pass']} for k, v in t49.items()},
        'T56_A1_tx_aug_area': {k: t56['A1_tx_aug_area'][k] for k in ('usda_mape', 'anchor_mape', 'p_vs_usda')},
        'T56_production': {k: {f: t56[k][f] for f in ('pooled_usda_mape', 'pooled_marginal_rho_mape',
                                                      'pooled_unscaled_area_mape', 'year_block_p')}
                           for k in ('B1_tx_early_production', 'B2_okks_early_production', 'B3_us_early_production')},
    }


if __name__ == '__main__':
    out = {}
    for lag in (1, 3, 8):
        with tempfile.TemporaryDirectory() as d:
            out[f'lag_{lag}_days'] = run(lag, Path(d))
    base = out['lag_1_days']['T51_tx_area_sep_dec']
    assert abs(base['anchor_mape'] - 8.03) < 0.01 and base['p_vs_usda'] == 0.0003, 'baseline must match T51 amendment 1'
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1, default=float), encoding='utf-8')
