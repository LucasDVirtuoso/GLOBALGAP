"""Check that the public data reproduce the tables published in DRd (v. 16, p. 846-871, 2026)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import descriptives  # noqa: E402
import estimation  # noqa: E402
from common import load  # noqa: E402

df, obs = estimation.prepare()
T4 = estimation.table4(df, obs, estimation.PUBLISHED_INCOME)
T4_REAL = estimation.table4(df, obs, "real_fixed")
T5 = estimation.table5(obs)
DESC = descriptives.run()

# column, variable, coefficient, standard error, observations (column 1: pyfixest drops one singleton of the 693)
TABLE_4 = [
    ("(1)", "cert", 0.0560, 0.0083, 692), ("(2)", "cert", 0.0432, 0.0083, 692), ("(3)", "cert", -0.0141, 0.0044, 676),
    ("(4)", "cert", -0.0144, 0.0043, 676), ("(5)", "cert_lag", 0.0020, 0.0059, 548), ("(6)", "ln1_cert", -0.2129, 0.1088, 676),
    ("(7)", "cert", -0.0130, 0.0045, 676), ("(7)", "any_cert", -0.1399, 0.2136, 676), ("(8)", "cert", 0.0005, 0.0019, 805),
]
TABLE_5 = [
    ("main", "between", 0.0432, 0.0083), ("main", "within", -0.0144, 0.0043), ("income_ppp", "between", 0.0446, 0.0086),
    ("income_ppp", "within", -0.0124, 0.0043), ("income_real", "between", 0.0432, 0.0084), ("income_real", "within", -0.0125, 0.0043),
    ("sample_2018_2021", "between", 0.0476, 0.0094), ("sample_2018_2021", "within", -0.0313, 0.0126),
    ("cert_from_lists", "between", 0.0487, 0.0086), ("cert_from_lists", "within", -0.0147, 0.0047),
    ("cert_recoded_2022", "between", 0.0544, 0.0114), ("cert_recoded_2022", "within", -0.0242, 0.0119),
    ("certified_pairs", "within", -0.0034, 0.0058),
]


@pytest.mark.parametrize("col, var, coef, se, n", TABLE_4)
def test_table4(col, var, coef, se, n):
    m = T4[col]
    assert (round(m["coef"][var], 4), round(m["se"][var], 4), m["n"]) == (coef, se, n)


@pytest.mark.parametrize("variant, side, coef, se", TABLE_5)
def test_table5(variant, side, coef, se):
    m = T5[variant][side]
    assert (round(m["coef"], 4), round(m["se"], 4)) == (coef, se)


@pytest.mark.parametrize("country, hhi_records, hhi_exports", [("Argentina", 2966, 4545), ("Brazil", 2217, 1753), ("Chile", 1996, 1765)])
def test_table2(country, hhi_records, hhi_exports):
    c = DESC["concentration"][country]
    assert (round(c["records"]["hhi"]), round(c["exports"]["hhi"])) == (hhi_records, hhi_exports)


@pytest.mark.parametrize("key, n, pearson, spearman", [("Argentina_2018", 15, 0.744, 0.632), ("Brazil_2022", 138, 0.742, 0.593), ("Chile_2022", 38, 0.901, 0.918)])
def test_table3(key, n, pearson, spearman):
    c = DESC["correlations"][key]
    assert (c["n"], round(c["pearson"], 3), round(c["spearman"], 3)) == (n, pearson, spearman)


def test_wild_cluster_bootstrap_significance():
    p = estimation.bootstrap_pair(obs, estimation.PUBLISHED_INCOME, reps=1999)
    assert p["(2)"] < 0.05 and p["(4)"] < 0.10


def test_diagnostics():
    d = estimation.diagnostics(obs)
    assert round(d["wooldridge"]["F"], 2) == 12.03
    assert round(d["mundlak"]["stat"], 2) == 30.74
    assert (d["variation"]["pairs"], d["variation"]["states"], d["variation"]["pairs_with_change"]) == (161, 23, 40)


def test_conclusion_holds_with_real_gdp():
    """With real GDP the link is still positive across pairs and not positive within them."""
    assert T4_REAL["(2)"]["coef"]["cert"] > 0 and T4_REAL["(2)"]["p"]["cert"] < 0.01
    assert all(T4_REAL[c]["coef"]["cert"] <= 0 for c in ["(3)", "(4)", "(7)", "(8)"])


def test_sample_and_privacy():
    assert len(df) == 805 and len(obs) == 693
    for name in ["certification_by_unit", "exports_by_unit", "producer_summary", "panel_brazil"]:
        assert not {"ggn", "nome_empresa", "cidade", "producer", "city"} & set(load(name).columns)
