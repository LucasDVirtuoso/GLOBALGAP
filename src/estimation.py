"""Panel estimates for Brazil: Tables 4 and 5 of the article, plus diagnostics.

Unit of observation: state x fruit x year, 2018-2022. The question is whether the
positive association between certification and exports survives when each
state-fruit pair is compared only with itself over time.
"""
from __future__ import annotations

import json
import warnings

import numpy as np
import pandas as pd
import pyfixest as pf
from scipy import stats
from statsmodels.stats.outliers_influence import variance_inflation_factor

from common import LANGS, RESULTS, load, number, save_table, stars

warnings.filterwarnings("ignore")
STATE_FE = "state + year + fruit"
PAIR_FE = "pair + year"
# Fixed-weight foreign income in columns (2) to (8): destination GDP in current US dollars
PUBLISHED_INCOME = "nominal_fixed"


def prepare() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return the full grid (with zero flows) and the 693 observations with exports."""
    df = load("panel_brazil")
    df["pair"] = df["state"] + "|" + df["fruit"]
    df = df.sort_values(["pair", "year"]).reset_index(drop=True)
    df["cert"] = df["certified_records"]
    df["cert_lag"] = df.groupby("pair")["cert"].shift(1)
    df["ln1_cert"] = np.log1p(df["cert"])
    df["any_cert"] = (df["cert"] > 0).astype(int)
    # PAM reports no production for some exporting states: ln Q is set to 0 and flagged by no_prod
    df["no_prod"] = (df["production_t"] == 0).astype(int)
    df["ln_prod"] = np.where(df["production_t"] > 0, np.log(df["production_t"].clip(lower=1) * 1000), 0.0)
    for c in ["real_fixed", "ppp_fixed", "nominal_fixed", "nominal_annual"]:
        df[f"ln_inc_{c}"] = np.log(df[f"income_{c}"] / 1e9)
    obs = df[df["exports_usd"] > 0].copy()
    obs["ln_exports"] = np.log(obs["exports_usd"])
    obs["ln_price"] = np.log(obs["exports_usd"] / obs["exports_kg"])
    return df, obs


def fit(formula: str, data: pd.DataFrame, vcov, ppml: bool = False) -> dict:
    model = (pf.fepois if ppml else pf.feols)(formula, data=data, vcov=vcov)
    t = model.tidy()
    return {"coef": t["Estimate"].to_dict(), "se": t["Std. Error"].to_dict(), "p": t["Pr(>|t|)"].to_dict(),
            "n": int(model._N), "r2_within": None if ppml else float(model._r2_within)}


def table4(df: pd.DataFrame, obs: pd.DataFrame, income: str) -> dict:
    """Eight specifications; ``income`` picks the foreign income series of columns (2) to (8)."""
    pair, state = {"CRV1": "pair"}, {"CRV1": "state"}
    rest = f"ln_prod + no_prod + ln_inc_{income}"
    y = "ln_exports ~ "
    return {
        "(1)": fit(f"{y}cert + ln_price + ln_prod + ln_inc_nominal_annual | {STATE_FE}", obs, "hetero"),
        "(2)": fit(f"{y}cert + ln_price + {rest} | {STATE_FE}", obs, state),
        "(3)": fit(f"{y}cert + ln_price + {rest} | {PAIR_FE}", obs, pair),
        "(4)": fit(f"{y}cert + {rest} | {PAIR_FE}", obs, pair),
        "(5)": fit(f"{y}cert_lag + {rest} | {PAIR_FE}", obs.dropna(subset=["cert_lag"]), pair),
        "(6)": fit(f"{y}ln1_cert + {rest} | {PAIR_FE}", obs, pair),
        "(7)": fit(f"{y}cert + any_cert + {rest} | {PAIR_FE}", obs, pair),
        "(8)": fit(f"exports_usd ~ cert + {rest} | {PAIR_FE}", df, pair, ppml=True),
    }


def table5(obs: pd.DataFrame, income: str = PUBLISHED_INCOME) -> dict:
    """Certification coefficient under alternative measures and samples."""
    def both(cert: str, income: str, data: pd.DataFrame) -> dict:
        ctrl = f"ln_prod + no_prod + ln_inc_{income}"
        a = fit(f"ln_exports ~ {cert} + ln_price + {ctrl} | {STATE_FE}", data, {"CRV1": "state"})
        b = fit(f"ln_exports ~ {cert} + {ctrl} | {PAIR_FE}", data, {"CRV1": "pair"})
        return {k: {"coef": m["coef"][cert], "se": m["se"][cert], "p": m["p"][cert], "n": m["n"]}
                for k, m in {"between": a, "within": b}.items()}

    certified = obs[obs.groupby("pair")["cert"].transform("max") > 0]
    out = {
        "main": both("cert", income, obs),
        "income_ppp": both("cert", "ppp_fixed", obs),
        "income_real": both("cert", "real_fixed", obs),
        "sample_2018_2021": both("cert", income, obs[obs["year"] <= 2021]),
        "cert_from_lists": both("cert_from_lists", income, obs),
        "cert_recoded_2022": both("cert_recoded_2022", income, obs),
        "certified_pairs": both("cert", income, certified),
    }
    del out["certified_pairs"]["between"]  # not reported in the article
    return out


def wild_cluster_bootstrap(data: pd.DataFrame, controls: list[str], fe: list[str], cluster: str,
                           reps: int = 9999, seed: int = 42) -> float:
    """Restricted wild cluster bootstrap p-value for H0: beta(cert) = 0, Webb weights."""
    dummies = pd.get_dummies(data[fe].astype(str)).astype(float).values
    z = np.column_stack([data[controls].values.astype(float), dummies])
    q, _ = np.linalg.qr(z)

    def residual(v: np.ndarray) -> np.ndarray:
        return v - q @ (q.T @ v)

    y, x = residual(data["ln_exports"].values), residual(data["cert"].values.astype(float))
    g = pd.factorize(data[cluster])[0]
    n_g, xx = g.max() + 1, x @ x

    def t_stat(v: np.ndarray) -> float:
        b = (x @ v) / xx
        score = np.bincount(g, weights=x * (v - x * b), minlength=n_g)
        return b / (np.sqrt(score @ score) / xx)       # the small-sample factor cancels in the comparison

    t0 = abs(t_stat(y))
    rng = np.random.default_rng(seed)
    webb = np.array([-np.sqrt(1.5), -1, -np.sqrt(0.5), np.sqrt(0.5), 1, np.sqrt(1.5)])
    draws = np.array([t_stat(y * rng.choice(webb, n_g)[g]) for _ in range(reps)])
    return float(np.mean(np.abs(draws) >= t0))


def diagnostics(obs: pd.DataFrame, income: str = PUBLISHED_INCOME) -> dict:
    out, inc = {}, f"ln_inc_{income}"
    # Wooldridge test for first-order serial correlation, on consecutive years only
    d = obs[obs.groupby("pair")["year"].diff().fillna(1) == 1].copy()
    base = ["ln_exports", "cert", "ln_prod", "no_prod", inc]
    for v in base:
        d[f"d_{v}"] = d.groupby("pair")[v].diff()
    d = d.dropna(subset=["d_ln_exports"])
    m = pf.feols(f"d_ln_exports ~ d_cert + d_ln_prod + d_no_prod + d_{inc} | year", d, vcov={"CRV1": "pair"})
    d["e"] = m.resid()
    d["e_lag"] = d.groupby("pair")["e"].shift(1)
    d = d.dropna(subset=["e_lag"])
    t = pf.feols("e ~ e_lag", d, vcov={"CRV1": "pair"}).tidy().loc["e_lag"]
    f, g = ((t["Estimate"] + 0.5) / t["Std. Error"]) ** 2, d["pair"].nunique()
    out["wooldridge"] = {"F": float(f), "df": [1, g - 1], "p": float(stats.f.sf(f, 1, g - 1))}
    # Mundlak: are the pair means jointly zero? Rejection favours fixed effects
    k = base[1:]
    mu = obs.copy()
    for v in k:
        mu[f"m_{v}"] = mu.groupby("pair")[v].transform("mean")
    m = pf.feols(f"ln_exports ~ {' + '.join(k)} + {' + '.join('m_' + v for v in k)} | year + fruit", mu, vcov={"CRV1": "pair"})
    names = list(m.coef().index)
    r = np.zeros((len(k), len(names)))
    for i, v in enumerate(k):
        r[i, names.index(f"m_{v}")] = 1
    w = m.wald_test(R=r)
    out["mundlak"] = {"stat": float(w.stat), "df": len(k), "p": float(w.pvalue)}
    x = pd.concat([obs[["cert", "ln_price", "ln_prod", "no_prod", inc]],
                   pd.get_dummies(obs["fruit"], drop_first=True).astype(float)], axis=1)
    x.insert(0, "const", 1.0)
    out["vif"] = {c: float(variance_inflation_factor(x.values.astype(float), i)) for i, c in enumerate(x.columns[:6]) if c != "const"}
    dev = obs["cert"] - obs.groupby("pair")["cert"].transform("mean")
    within = obs[["ln_inc_real_fixed", "ln_inc_ppp_fixed", "ln_inc_nominal_fixed"]]
    within = (within - within.groupby(obs["pair"]).transform("mean")).corr()
    out["income_within_corr"] = {"real_ppp": float(within.iloc[0, 1]), "real_nominal": float(within.iloc[0, 2]),
                                 "nominal_ppp": float(within.iloc[2, 1])}
    out["variation"] = {"pairs": int(obs["pair"].nunique()), "states": int(obs["state"].nunique()),
                        "pairs_with_change": int((obs.groupby("pair")["cert"].nunique() > 1).sum()),
                        "sd_total": float(obs["cert"].std()), "sd_within": float(dev.std())}
    return out


TEXT = {
    "pt": {
        "rows": {"cert": "Certificação (C)", "cert_lag": "C defasada (t−1)", "ln1_cert": "ln(1 + C)", "any_cert": "C > 0 (binária)",
                 "ln_price": "ln valor unitário", "ln_prod": "ln produção", "no_prod": "Produção nula (Z)",
                 "ln_inc_nominal_annual": "ln renda externa nominal (pesos anuais)",
                 "ln_inc_nominal_fixed": "ln renda externa nominal (pesos fixos)"},
        "var": "Variável", "fe": "Efeitos fixos", "fe1": "estado, fruta, ano", "fe2": "par, ano", "est": "Estimador", "ols": "MQO",
        "se": "Erro-padrão", "ses": ["robusto", "estado"] + ["par"] * 6, "wcb": "p-valor WCB (estado)", "r2": "R² within", "n": "Observações",
        "t4": "Tabela 4 – Certificação e exportações estaduais de frutas, Brasil, 2018–2022",
        "n4": "Variável dependente: ln do valor exportado (US$ FOB); na coluna (8), valor em nível. Erros-padrão entre parênteses. "
              "\\*\\*\\* p < 0,01; \\*\\* p < 0,05; \\* p < 0,10. A coluna (4) é a especificação preferida. WCB = wild cluster bootstrap restrito, "
              "pesos de Webb, 9.999 replicações. O artigo informa 693 observações na coluna (1); o pyfixest descarta uma observação única "
              "de estado (692), sem alterar os coeficientes. A renda externa usa o PIB dos destinos em dólares correntes. "
              "No artigo, o p-valor WCB da coluna (4) é 0,048.",
        "t5": "Tabela 5 – Coeficiente da certificação em especificações alternativas, Brasil",
        "n5": "Erro-padrão entre parênteses, agrupado por estado (EF estado, fruta e ano) ou por par (EF par). \\*\\*\\* p < 0,01; \\*\\* p < 0,05; \\* p < 0,10.",
        "c5": ["Variante", "EF estado, fruta e ano", "EF par estado-fruta e ano"],
        "v5": {"main": "Principal: PIB nominal, pesos fixos (colunas 2 e 4)", "income_ppp": "Renda externa com PIB em PPC", "income_real": "Renda externa com PIB real",
               "sample_2018_2021": "Amostra 2018–2021", "cert_from_lists": "Certificação recalculada das listas",
               "cert_recoded_2022": "Certificação reclassificada pelo produto de 2022", "certified_pairs": "Só os 46 pares com certificação"}},
    "en": {
        "rows": {"cert": "Certification (C)", "cert_lag": "Lagged C (t−1)", "ln1_cert": "ln(1 + C)", "any_cert": "C > 0 (dummy)",
                 "ln_price": "ln unit value", "ln_prod": "ln production", "no_prod": "No recorded production (Z)",
                 "ln_inc_nominal_annual": "ln foreign income, nominal (annual weights)",
                 "ln_inc_nominal_fixed": "ln foreign income, nominal (fixed weights)"},
        "var": "Variable", "fe": "Fixed effects", "fe1": "state, fruit, year", "fe2": "pair, year", "est": "Estimator", "ols": "OLS",
        "se": "Standard errors", "ses": ["robust", "state"] + ["pair"] * 6, "wcb": "WCB p-value (state)", "r2": "Within R²", "n": "Observations",
        "t4": "Table 4 – Certification and state fruit exports, Brazil, 2018–2022",
        "n4": "Dependent variable: ln export value (US$ FOB); in column (8), export value in levels. Standard errors in parentheses. "
              "\\*\\*\\* p < 0.01; \\*\\* p < 0.05; \\* p < 0.10. Column (4) is the preferred specification. WCB = restricted wild cluster bootstrap, "
              "Webb weights, 9,999 replications. The article reports 693 observations in column (1); pyfixest drops one singleton state "
              "observation (692), which leaves the coefficients unchanged. Foreign income uses destination GDP in current US dollars. "
              "In the article, the WCB p-value of column (4) is 0.048.",
        "t5": "Table 5 – Certification coefficient under alternative specifications, Brazil",
        "n5": "Standard errors in parentheses, clustered by state (state, fruit and year FE) or by pair (pair FE). \\*\\*\\* p < 0.01; \\*\\* p < 0.05; \\* p < 0.10.",
        "c5": ["Variant", "State, fruit and year FE", "State-fruit pair and year FE"],
        "v5": {"main": "Main: nominal GDP, fixed weights (columns 2 and 4)", "income_ppp": "Foreign income with PPP GDP", "income_real": "Foreign income with real GDP",
               "sample_2018_2021": "2018–2021 sample", "cert_from_lists": "Certification recomputed from the lists",
               "cert_recoded_2022": "Certification recoded with the 2022 product label", "certified_pairs": "Only the 46 certified pairs"}},
}


def write_tables(r: dict) -> None:
    for lang in LANGS:
        x = TEXT[lang]
        cell = lambda b, s, p: f"{number(b, 4, lang)}{stars(p)} ({number(s, 4, lang)})"
        t4, cols = r["table4"], list(r["table4"])
        rows = [[label] + [cell(t4[c]["coef"][v], t4[c]["se"][v], t4[c]["p"][v]) if v in t4[c]["coef"] else "" for c in cols]
                for v, label in x["rows"].items()]
        rows += [[x["fe"]] + [x["fe1"]] * 2 + [x["fe2"]] * 6, [x["est"]] + [x["ols"]] * 7 + ["PPML"], [x["se"]] + x["ses"],
                 [x["wcb"]] + [number(r["wcb"][c], 3, lang) if c in r["wcb"] else "" for c in cols],
                 [x["r2"]] + [number(t4[c]["r2_within"], 3, lang) for c in cols], [x["n"]] + [str(t4[c]["n"]) for c in cols]]
        save_table(pd.DataFrame(rows, columns=[x["var"], *cols]), "table4_panel_estimates", lang, x["t4"], x["n4"])
        rows = [[label] + [cell(m["coef"], m["se"], m["p"]) if (m := r["table5"][k].get(side)) else "–" for side in ("between", "within")]
                for k, label in x["v5"].items()]
        save_table(pd.DataFrame(rows, columns=x["c5"]), "table5_robustness", lang, x["t5"], x["n5"])


def bootstrap_pair(obs: pd.DataFrame, income: str, reps: int) -> dict:
    """Wild cluster bootstrap p-values, clustered by state, for columns (2) and (4)."""
    multi = obs[obs.groupby("pair")["year"].transform("size") > 1]
    rest = ["ln_prod", "no_prod", f"ln_inc_{income}"]
    return {"(2)": wild_cluster_bootstrap(obs, ["ln_price", *rest], ["state", "year", "fruit"], "state", reps),
            "(4)": wild_cluster_bootstrap(multi, rest, ["pair", "year"], "state", reps)}


def run(reps: int = 9999) -> dict:
    df, obs = prepare()
    return {"table4": table4(df, obs, PUBLISHED_INCOME), "table5": table5(obs),
            "wcb": bootstrap_pair(obs, PUBLISHED_INCOME, reps), "diagnostics": diagnostics(obs)}


if __name__ == "__main__":
    res = run()
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "estimates.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    write_tables(res)
    print(json.dumps(res["wcb"]), json.dumps(res["diagnostics"], indent=1))
