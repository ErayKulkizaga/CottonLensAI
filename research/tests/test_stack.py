import numpy as np
import pandas as pd
import pytest

from research.crop_nowcast.stack import ensemble, grid


def test_grid_is_the_simplex():
    g = grid(4)
    assert g.shape == (1771, 4) and np.allclose(g.sum(1), 1) and g.min() >= 0


def test_weights_never_see_the_test_year():
    rng = np.random.default_rng(0)
    rows = [(s, y) for s in 'ABCDE' for y in range(2013, 2022)]
    f = pd.DataFrame(rows, columns=['state', 'year']).assign(final=lambda x: rng.uniform(50, 150, len(x)))
    for k in ('B', 'H', 'U'):
        f[k] = f.final * np.exp(rng.normal(0, 0.1, len(f)))
    w1, w2 = {}, {}
    ensemble(f, ['B', 'H', 'U'], w1)
    g = f.copy()
    g.loc[g.year == 2019, 'final'] *= 3  # changing year-Y outcomes must not move year-Y weights
    ensemble(g, ['B', 'H', 'U'], w2)
    assert w1[2019] == w2[2019] and w1[2014] is None


def test_gin_parse_both_layouts():
    from research.crop_nowcast.gin_pull import parse

    new = ('Released November 25, 2019, by NASS\n'
           'Running Bales Ginned by Crop - States and United States: November 15, 2016-2019\n'
           'Upland   :\nTexas ......:   (D)   (D)   2,197,400   3,249,800\n'
           'All      :\nTexas ......:   2,613,700   3,140,850   2,200,000   3,254,300\n'
           'Arizona .....:   121,850   109,450   60,050   (D)\n---\n')
    a, r, o = parse(new)
    assert str(a) == '2019-11-15' and str(r) == '2019-11-25' and o == {'TX': 3254300, 'AZ': None}
    old = ('Released November 24, 2009, by NASS\n  As of November 15, Crop Years 2006-2009\n'
           'All Cotton  :\nTX          :    2,322,400   2,635,050   1,485,950   1,868,550\n'
           'NM          :    1/   1/   1/   1/\nUS          :   11,832,450\n')
    a, _, o = parse(old)
    assert str(a) == '2009-11-15' and o == {'TX': 1868550, 'NM': None}


def test_eb_bias_shrinks_toward_zero_and_keeps_consistent_states():
    from research.crop_nowcast.state_bias import eb_bias

    rng = np.random.default_rng(1)
    rows = [('TX', -0.15 + rng.normal(0, 0.03)) for _ in range(12)] + [(s, rng.normal(0, 0.03)) for s in 'ABCD' for _ in range(12)]
    b = eb_bias(pd.DataFrame(rows, columns=['state', 'e']))
    assert -0.16 < b['TX'] < -0.10  # persistent bias kept (slightly shrunk)
    assert all(abs(b[s]) < 0.03 for s in 'ABCD')  # noise states pulled to ~0, not to the pooled mean


def test_cp_parse_takes_production_not_yield():
    from research.crop_nowcast.cp_pull import parse

    old = ('Released December 9, 2005, by NASS\n Cotton:  Area Harvested, Yield, and Production by Type, State,\n'
           'Upland   :\n  MS     : 1,100.0   1,180.0   1,024      854       879      2,346.0    2,160.0\n'
           '  US     :12,000.0 13,000.0   800      830       850     20,000.0   21,500.0\nAmer-Pima:\n')
    new = ('Released August 12, 2010, by NASS\nCotton Area Harvested, Yield, and Production by Type - States\n'
           'Upland           :\nMississippi .....:   300     400     900      950       600      700      800\n'
           'United States ..:  9,000   9,500   800   820   17,000  17,500  18,000\nAmerican Pima    :\n')
    _, o = parse(old)
    assert o == {'MS': 2_160_000, 'US': 21_500_000}
    _, o = parse(new)
    assert o == {'MS': 800_000, 'US': 18_000_000}


def test_t46_parse_corn_skips_toc_and_reads_production():
    from research.crop_nowcast.t46_crops import CROPS, parse_table

    old = ('Released September 12, 2000, by NASS\nContents: Corn for Grain:  Area Harvested, Yield, and Production ... 4\n'
           '         Corn for Grain:  Area Harvested, Yield, and Production by State\n'
           '  State :         :\n        :\nIA      :  12,000   12,100   140.0  145.0  150.0  1,700,000  1,815,000\n'
           'US      :  72,000   73,000   136.0  138.0  139.0  9,900,000  10,400,000\n')
    new = ('Released October 12, 2010, by NASS\nSoybeans for Beans Area Harvested, Yield, and Production - States and United States: 2009\n'
           '      State      :         :\nNorth Dakota ....:  4,000   4,100   30.0   32.0   33.5   120,000   137,350\n'
           'United States ...:  76,000  77,000  44.0  44.7  44.4  3,359,000  3,408,000\n')
    rel, o = parse_table(old, CROPS['corn']['title'])
    assert rel.month == 9 and o == {'IA': 1_815_000_000, 'US': 10_400_000_000}
    _, o = parse_table(new, CROPS['soy']['title'])
    assert o == {'ND': 137_350_000, 'US': 3_408_000_000}


def test_t46_splits_fused_columns_by_area_times_yield():
    from research.crop_nowcast.t46_crops import last_value

    # prev production 10,089,222 fused with current 10,917,000; area 73,000 x yield 149.5 = 10,913,500
    assert last_value(['72,000', '73,000', '142.2', '148.0', '149.5', '10,089,22210,917,000']) == 10_917_000
    assert last_value(['1', '2', '3', '4,567']) == 4567


def test_t47_clean_1990s_layouts():
    from research.crop_nowcast.cp_pull import parse
    from research.crop_nowcast.t47_blind_old import clean

    t = ('Released August 12, 1996, by NASS\n Cotton:  Area Harvested, Yield, and Production, by Type, State\n'
         'Upland  :\nFL 2/   :  100.0  110.0  700  710  150.0  160.0  170.0\nTX      : 5,000.0 5,100.0 500 510 4,000.0 4,100.0 4,200.0\n'
         'US      : 5,100.0 5,210.0 505 515 4,150.0 4,260.0 4,370.0\nAm-Pima :\nTX      : 10.0 11.0 800 810 20.0 21.0 22.0\n'
         'US      : 10.0 11.0 800 810 20.0 21.0 22.0\nAll     :\n')
    _, o = parse(clean(t))
    assert o == {'FL': 170_000, 'TX': 4_200_000, 'US': 4_370_000}


def test_t47_ocr_rows_area_times_yield_check():
    from research.crop_nowcast.t47_blind_old import ocr_rows

    t = ('Upland :\n TX  : 5,000.0  4,800.0  480  470  475  5,000.0  4,750.0\n'
         ' AL  :   400.0    410.0  600  610  12,345.6  999.9\n'          # fails the check -> dropped
         ' U.S. : 10.000.0 10,100.0  500  505  10,416.7 10,625.5\nAmer-Pima :\n TX : 1 2 3 4 5 6\n')
    o = ocr_rows(t)
    assert set(o) == {'TX', 'US'} and o['TX'] == (4800.0, 475.0, 4750.0) and o['US'][0] == 10100.0


def test_t49_evaluate_recovers_planted_anchoring():
    import numpy as np
    import pandas as pd

    from research.crop_nowcast.t49_anchoring import evaluate

    rng = np.random.default_rng(0)
    rows = []
    for y in range(2000, 2026):
        for m in ('SEP', 'OCT', 'NOV', 'DEC'):
            pvp = rng.uniform(0.05, 0.7)
            e = -0.5 * pvp + 0.1 + rng.normal(0, 0.02)        # USDA area too high when condition is poor
            rows.append({'state': 'TX', 'year': y, 'month': m, 'area': 1000.0, 'final': 1000.0 * np.exp(e), 'pvp': pvp})
    r = evaluate(pd.DataFrame(rows), {'SEP': 9, 'OCT': 10, 'NOV': 11, 'DEC': 12}, 'loso')
    assert r['pooled_corr'] < -0.9 and r['pass']
    null = pd.DataFrame(rows).assign(final=lambda x: 1000.0 * np.exp(rng.normal(0, 0.05, len(x))))
    assert not evaluate(null, {'SEP': 9, 'OCT': 10, 'NOV': 11, 'DEC': 12}, 'loso')['pass']


def test_t50_score_detects_persistence_and_rejects_null():
    import numpy as np
    import pandas as pd

    from research.crop_nowcast.t50_revision_direction import score

    rng = np.random.default_rng(1)
    years = np.repeat(np.arange(1985, 2012), 6)
    sig = pd.DataFrame({'year': years, 'hit': (rng.random(len(years)) < 0.7).astype(int)})
    null = pd.DataFrame({'year': years, 'hit': (rng.random(len(years)) < 0.5).astype(int)})
    assert score(sig)['season_block_p'] < 0.01
    assert score(null)['season_block_p'] > 0.05


def test_t51_point_in_time_condition_and_training_years():
    """T51-E: the condition week used for each Texas report ends before the survey date (released by the 1st), and
    rolling fits for season Y use only seasons < Y. Skipped when the local data cache is absent (e.g. CI)."""
    from pathlib import Path

    import pandas as pd
    import pytest

    root = Path(__file__).resolve().parents[2] / 'output/t49'
    if not (root / 'condition.csv').exists():
        pytest.skip('local T49 data cache not present')
    from research.crop_nowcast.t49_anchoring import COTTON_M, pvp_at

    cond = pd.read_csv(root / 'condition.csv')
    tx = cond[(cond.crop == 'COTTON') & (cond.state == 'TX')]
    for y in range(2000, 2026):
        for m, mon in COTTON_M.items():
            ref = pd.Timestamp(y, mon, 1)
            v = pvp_at(cond, 'COTTON', 'TX', y, mon)
            if v != v:
                continue
            used = tx[(tx.year == y) & (pd.to_datetime(tx.week_ending) <= ref - pd.Timedelta(days=1))].week_ending.max()
            assert pd.Timestamp(used) + pd.Timedelta(days=1) <= ref  # week ends Sunday, released Monday, on or before the 1st
            later = tx[(tx.year == y) & (pd.to_datetime(tx.week_ending) > ref - pd.Timedelta(days=1))]
            if len(later):
                bumped = later.assign(v=later.v + 50)
                alt = pd.concat([cond[~cond.index.isin(later.index)], bumped])
                assert pvp_at(alt, 'COTTON', 'TX', y, mon) == v  # later weeks cannot change the value used


def test_t51_rolling_predict_uses_only_past_seasons():
    import numpy as np
    import pandas as pd

    from research.crop_nowcast.t51_area_production import predict

    tr = pd.DataFrame({'year': np.arange(2000, 2010), 'pvp': np.linspace(0.1, 0.6, 10), 'e': np.linspace(0, -0.3, 10)})
    a = predict(tr, 0.4, 'anchor')
    poisoned = pd.concat([tr, pd.DataFrame({'year': [2010], 'pvp': [0.4], 'e': [5.0]})])
    assert predict(poisoned[poisoned.year < 2010], 0.4, 'anchor') == a


def test_monitor_log_chain_detects_tampering(tmp_path):
    import json

    from research.monitor.monitor import append, verify

    log = tmp_path / 'log.jsonl'
    append(log, {'report': '2026-09', 'outputs': {'x': 1}})
    append(log, {'report': '2026-10', 'outputs': {'x': 2}})
    assert verify(log) == (True, None)
    lines = log.read_text(encoding='utf-8').splitlines()
    rec = json.loads(lines[0])
    rec['outputs']['x'] = 99  # edit an earlier forecast after the fact
    log.write_text(json.dumps(rec, sort_keys=True) + '\n' + lines[1] + '\n', encoding='utf-8')
    assert verify(log) == (False, 0)


def test_monitor_parse_report_skips_contents_and_area_only_tables():
    from research.monitor.monitor import parse_report

    text = ('Released September 12, 2025, by NASS\n'
            'Cotton Area Harvested, Yield, and Production by Type - States and United States ...... 20\n'
            'Cotton Area Planted and Harvested by Type - States and United States\n'
            'Upland           :\nTexas ...........:   6,000.0   3,600.0\nUnited States ...:   9,000.0   7,000.0\n'
            'American Pima    :\n'
            'Cotton Area Harvested, Yield, and Production by Type - States and United States: 2024 and Forecasted\n'
            'Upland           :\nTexas ...........:   4,000.0   3,600.0    600    693    5,000.0   5,200.0\n'
            'United States ...:   8,000.0   7,500.0    800    826   13,000.0  12,915.0\nAmerican Pima    :\n')
    rel, rows = parse_report(text)
    assert rel.month == 9 and rows['TX'] == (3600.0, 693.0, 5200.0) and rows['US'][2] == 12915.0


def test_monitor_publish_writes_latest_and_errors_once_finals_exist(tmp_path, monkeypatch):
    import json

    from research.monitor import publish
    from research.monitor.monitor import append

    assert publish.err(0, 10) == '-100.0%'

    log = tmp_path / 'log.jsonl'
    append(log, {'report': '2026-11', 'release': '2026-11-10', 'status': 'ok', 'model_version': 'model_v2',
                 'usda': {'us_production_bales': 100.0, 'tx_production_bales': 40.0, 'tx_harvested_acres': 10},
                 'outputs': {'us_production_bales': {'value': 98, 'status': 'model'},
                             'tx_harvested_acres': {'value': 8, 'status': 'model', 'interval80': [7, 9]}}})
    finals = tmp_path / 'finals.json'
    finals.write_text(json.dumps({'2026': {'us_production_bales': 98.0}}), encoding='utf-8')
    monkeypatch.setattr(publish, 'FINALS', finals)
    append(log, {'report': '2026-10', 'release': '2026-10-10', 'status': 'ok', 'model_version': 'model_v2',
                 'usda': {}, 'outputs': {}})
    assert publish.main(['--log', str(log), '--out', str(tmp_path / 'site')]) == 0
    assert json.loads((tmp_path / 'site/latest.json').read_text(encoding='utf-8'))['report'] == '2026-11'
    page = (tmp_path / 'site/index.html').read_text(encoding='utf-8')
    assert 'Latest: <b>2026-11</b>' in page
    assert '+2.0%' in page and '+0.0%' in page  # USDA 100 vs final 98; monitor 98 vs 98


def test_monitor_build_record_gates_and_months_without_model(monkeypatch):
    import datetime as dt

    from research.monitor import monitor as mon

    def report(scale):  # TX + OK; area (1000 ac) x yield (lb) / 480 = production (1000 bales); states sum to US
        ay = {'TX': (4000.0, 600.0, 5000.0 * scale), 'OK': (400.0, 600.0, 500.0 * scale)}
        ay['US'] = (4400.0, 600.0, 5500.0 * scale)
        return ay

    reports = {8: report(1.0), 9: report(0.98)}
    monkeypatch.setattr(mon, 'crop_production', lambda y, m: (dt.date(y, m, 12), {k: v[2] * 1000 for k, v in reports[m].items()},
                                                              reports[m], 'sha', '/x.txt') if m in reports else None)
    monkeypatch.setattr(mon, 'git_commit', lambda: 'test')
    cond = {'value': (dt.date(2026, 8, 30), 0.4, 'sha', '/c.txt')}
    monkeypatch.setattr(mon, 'condition_tx', lambda ref: cond['value'])

    aug = mon.build_record(2026, 8)  # no coefficients and no earlier report: expected, not a failure
    assert aug['status'] == 'ok' and aug['reasons'] == []
    assert {o['status'] for o in aug['outputs'].values()} == {'no_model'}

    sep = mon.build_record(2026, 9)
    assert sep['status'] == 'ok' and sep['outputs']['tx_harvested_acres']['status'] == 'model'
    assert sep['outputs']['next_revision_direction'] == {'US': 'down', 'TX': 'down'}

    cond['value'] = None  # condition data missing: the area model must fall back to USDA and say why
    stale = mon.build_record(2026, 9)
    assert stale['status'] == 'partial_fallback'
    assert stale['outputs']['tx_harvested_acres'] == {'value': 4_000_000, 'status': 'fallback_usda'}
    assert stale['outputs']['us_production_bales']['status'] == 'model'


def test_monitor_rejects_malformed_month():
    from research.monitor.monitor import main

    assert main(['run', '2026-11; echo injected']) == 2
    assert main(['run', '2026-13']) == 2
    assert main(['typo', '2026-11']) == 2


def test_pvp_at_preserves_weeks_with_omitted_zero_category():
    from research.crop_nowcast.t49_anchoring import _num_or_zero, pvp_at

    assert _num_or_zero('-') == 0.0 and _num_or_zero('(Z)') == 0.0 and _num_or_zero('(D)') is None
    cond = pd.DataFrame([
        {'crop': 'COTTON', 'state': 'OK', 'year': 2009, 'unit': 'PCT POOR', 'week_ending': '2009-08-30', 'v': 3.0},
    ])
    assert np.isclose(pvp_at(cond, 'COTTON', 'OK', 2009, 9), 0.03)


def test_monitor_clamps_extreme_tx_revision_and_skips_dec_next_direction(monkeypatch):
    import datetime as dt

    from research.monitor import monitor as mon

    def report(tx_scale):
        ay = {'TX': (4000.0, 600.0, 5000.0 * tx_scale), 'OK': (400.0, 600.0, 500.0)}
        ay['US'] = (4400.0, round((5000.0 * tx_scale + 500.0) * 480 / 4400.0), 5000.0 * tx_scale + 500.0)
        return ay

    reports = {10: report(1.0), 11: report(2.0), 12: report(2.0)}
    monkeypatch.setattr(mon, 'crop_production', lambda y, m: (dt.date(y, m, 10), {k: v[2] * 1000 for k, v in reports[m].items()},
                                                              reports[m], 'sha', '/x.txt') if m in reports else None)
    monkeypatch.setattr(mon, 'git_commit', lambda: 'test')
    monkeypatch.setattr(mon, 'condition_tx', lambda ref: (ref - dt.timedelta(days=5), 0.4, 'sha', '/c.txt'))

    nov = mon.build_record(2026, 11)
    assert nov['status'] == 'partial_fallback'
    assert nov['outputs']['tx_production_bales'] == {'value': 10_000_000, 'status': 'fallback_usda'}
    assert 'next_revision_direction' in nov['outputs']

    dec = mon.build_record(2026, 12)
    assert 'next_revision_direction' not in dec['outputs']
    for ratio in (0.49, 0.5, 0.55, 1.5, 1.6):
        reports[11] = report(ratio)
        output = mon.build_record(2026, 11)['outputs']['tx_production_bales']
        assert output['status'] == ('model' if 0.5 <= ratio <= 1.5 else 'fallback_usda')


def test_revision_score_requires_a_prior_call_and_observed_change():
    from research.monitor.publish import direction_results

    nov = {'report': '2026-11', 'logged_utc': '2026-11-16T19:00:00Z',
           'outputs': {'next_revision_direction': {'TX': 'down', 'US': 'down'}},
           'usda': {'tx_production_bales': 50, 'us_production_bales': 100}}
    dec = {'report': '2026-12', 'release': '2026-12-10', 'usda': {'tx_production_bales': 50, 'us_production_bales': 98}}
    result = direction_results([nov, dec])
    assert 'US: called down, USDA down (correct)' in result
    assert 'TX: called down, USDA unchanged (unscored)' in result
    nov['logged_utc'] = '2026-12-11T00:00:00Z'
    assert direction_results([nov, dec]) == ''


def test_m1_outage_preserves_cached_inputs(tmp_path, monkeypatch):
    from research.crop_nowcast import m1_data, nass_pull

    def outage(*args):
        raise SystemExit('failed QuickStats')

    files = [tmp_path / name for name in ('tx_planted_final.csv', 'tx_condition.csv')]
    for path in files:
        path.write_bytes(b'existing')
    monkeypatch.setattr(nass_pull, 'nass_key', lambda: 'fixture')
    monkeypatch.setattr(nass_pull, 'fetch', lambda *args: b'{"data":[]}')
    monkeypatch.setattr(m1_data, 'get', outage)
    with pytest.raises(SystemExit, match='failed QuickStats'):
        m1_data.cmd_qs(tmp_path)
    assert all(path.read_bytes() == b'existing' for path in files)


def test_t56_requires_pre_2008_input(tmp_path):
    from research.crop_nowcast.t56_production import practice_yields

    with pytest.raises(FileNotFoundError, match='state_yield_2000_2007.csv'):
        practice_yields(tmp_path)
    (tmp_path / 'state_yield_2000_2007.csv').write_text('state,year,practice,v\n', encoding='utf-8')
    with pytest.raises(ValueError, match='No pre-2008 practice yields'):
        practice_yields(tmp_path)


def test_t56_marginal_yield_scaling_avoids_full_area_overshoot():
    from research.crop_nowcast.t56_production import dryland_rho, evaluate_panel

    rng = np.random.default_rng(7)
    cond_rows, panel_rows, yield_rows = [], [], []
    for y in range(2000, 2027):  # include one later season to check the frozen evaluation window
        yield_rows += [
            {'state': 'TX', 'year': y, 'practice': 'NON-IRRIGATED', 'v': 330.0},
            {'state': 'TX', 'year': y, 'practice': 'ALL PRODUCTION PRACTICES', 'v': 600.0},
            {'state': 'OK', 'year': y, 'practice': 'NON-IRRIGATED', 'v': 360.0},
            {'state': 'OK', 'year': y, 'practice': 'ALL PRODUCTION PRACTICES', 'v': 600.0},
        ]
        pvp = float(rng.uniform(0.1, 0.65))
        cond_rows += [
            {'crop': 'COTTON', 'state': st, 'year': y, 'unit': 'PCT POOR', 'week_ending': f'{y}-{mo:02d}-25', 'v': 100 * pvp}
            for st in ('TX', 'OK', 'KS') for mo in (7, 8, 9, 10, 11)
        ]
        e_area = -0.5 * pvp + 0.08 + rng.normal(0, 0.015)
        # Abandoned acres are dryland (rho ~ 0.55), so only ~0.55 of area error passes into bales in early months
        for m in ('AUG', 'SEP', 'OCT', 'NOV', 'DEC'):
            pass_through = 0.55 if m in ('AUG', 'SEP', 'OCT') else 0.1
            e_prod = pass_through * e_area + rng.normal(0, 0.02)
            for st, base_p in (('TX', 5000.0), ('OK', 400.0), ('KS', 100.0)):
                panel_rows.append({
                    'state': st, 'year': y, 'month': m, 'area': 1000.0, 'area_final': 1000.0 * np.exp(e_area),
                    'prod': base_p, 'prod_final': base_p * np.exp(e_prod),
                })
            panel_rows.append({'state': 'GA', 'year': y, 'month': m, 'area': 1200.0, 'area_final': 1200.0, 'prod': 2500.0, 'prod_final': 2500.0})
            tot_u = 5000.0 + 400.0 + 100.0 + 2500.0
            tot_f = (5000.0 + 400.0 + 100.0) * np.exp(e_prod) + 2500.0
            panel_rows.append({'state': 'US', 'year': y, 'month': m, 'area': 4200.0, 'area_final': 4200.0, 'prod': tot_u, 'prod_final': tot_f})

    piv = pd.DataFrame(yield_rows).pivot_table(index=['state', 'year'], columns='practice', values='v')
    assert np.isclose(dryland_rho(piv, 'TX', 2015), 0.55)
    assert dryland_rho(piv, 'KS', 2015) == 1.0
    res = evaluate_panel(pd.DataFrame(panel_rows), pd.DataFrame(cond_rows), piv)
    assert res['A1_tx_aug_area']['seasons'] == [2008, 2025, 18]
    assert res['A2_okks_aug_area_loso']['months']['AUG']['seasons'] == 26
    assert res['B3_us_early_production']['by_month']['AUG']['seasons'] == 18
    assert res['A1_tx_aug_area']['pass'] and res['A2_okks_aug_area_loso']['pass']
    assert res['B1_tx_early_production']['pass'] and res['B3_us_early_production']['pass']
