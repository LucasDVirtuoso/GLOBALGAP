"""Tables 1 to 3: certification stock, territorial concentration and correlations."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy import stats

from common import COUNTRIES, LANGS, RESULTS, load, number, save_table, stars

ORDER = ["Argentina", "Brazil", "Chile"]


def concentration(values: pd.Series) -> dict:
    share = values / values.sum()
    n, ranked = len(share), np.sort(share)
    return {"hhi": float((share**2).sum() * 10_000), "top3": float(share.nlargest(3).sum() * 100),
            "gini": float((2 * np.arange(1, n + 1) - n - 1) @ ranked / n)}


def concentration_by_country(cert: pd.DataFrame, exports: pd.DataFrame) -> dict:
    out = {}
    for country in ORDER:
        c = cert[cert["country"] == country].groupby("unit_code")["certified_records"].sum()
        x = exports[exports["country"] == country].groupby("unit_code")["exports_usd"].sum()
        units = c.index.union(x.index)   # units with exports or certification in the period
        out[country] = {"units_exporting": len(x), "units_certified": len(c),
                        "records": concentration(c.reindex(units, fill_value=0)),
                        "exports": concentration(x.reindex(units, fill_value=0))}
    return out


def correlations(cert: pd.DataFrame, exports: pd.DataFrame) -> dict:
    df = exports.merge(cert, on=["country", "unit_code", "unit_name", "fruit", "year"], how="left")
    df["certified_records"] = df["certified_records"].fillna(0)
    out = {}
    for (country, year), g in df[df["exports_usd"] > 0].groupby(["country", "year"]):
        p, s = stats.pearsonr(g["certified_records"], g["exports_usd"]), stats.spearmanr(g["certified_records"], g["exports_usd"])
        out[f"{country}_{year}"] = {"n": len(g), "pearson": float(p[0]), "pearson_p": float(p[1]),
                                    "spearman": float(s[0]), "spearman_p": float(s[1])}
    return out


TEXT = {
    "pt": {
        "t1": "Tabela 1 – Produtores sob certificação GLOBALG.A.P. IFA FV nas frutas da amostra, 2018–2022",
        "c1": ["País", "Ano", "Registros", "Produtores", "Novos produtores"],
        "n1": "Registros = pares produtor-fruta com certificado válido em 31 de dezembro (estoque). Produtores = produtores distintos. "
              "Novos = primeira aparição na lista. Produtores distintos no período: 291 na Argentina, 609 no Brasil e 2.312 no Chile.",
        "t2": "Tabela 2 – Concentração territorial dos registros e das exportações, 2018–2022",
        "ind": "Indicador", "i2": ["Unidades com exportação", "Unidades com registro", "Três maiores: % dos registros", "Três maiores: % das exportações",
                                   "HHI, registros", "HHI, exportações", "Gini locacional, registros", "Gini locacional, exportações"],
        "n2": "HHI = soma dos quadrados das participações × 10.000. Unidades com exportação ou registro no período.",
        "t3": "Tabela 3 – Correlação entre registros de certificação e exportações, por par unidade subnacional-fruta",
        "c3": ["País", "Ano", "n", "Pearson", "Spearman"], "n3": "\\*\\*\\* p < 0,01; \\*\\* p < 0,05; \\* p < 0,10. Correlações entre níveis refletem sobretudo diferenças de porte."},
    "en": {
        "t1": "Table 1 – Producers under GLOBALG.A.P. IFA FV certification, sample fruits, 2018–2022",
        "c1": ["Country", "Year", "Records", "Producers", "New producers"],
        "n1": "Records = producer-fruit pairs with a certificate valid on 31 December (stock). Producers = distinct producers. "
              "New = first appearance in the list. Distinct producers over the period: 291 in Argentina, 609 in Brazil and 2,312 in Chile.",
        "t2": "Table 2 – Territorial concentration of records and exports, 2018–2022",
        "ind": "Indicator", "i2": ["Units with exports", "Units with records", "Top three: % of records", "Top three: % of exports",
                                   "HHI, records", "HHI, exports", "Locational Gini, records", "Locational Gini, exports"],
        "n2": "HHI = sum of squared shares × 10,000. Units with exports or records in the period.",
        "t3": "Table 3 – Correlation between certification records and exports, by subnational unit-fruit pair",
        "c3": ["Country", "Year", "n", "Pearson", "Spearman"], "n3": "\\*\\*\\* p < 0.01; \\*\\* p < 0.05; \\* p < 0.10. Correlations in levels mostly reflect differences in size."},
}


def run() -> dict:
    cert, exports = load("certification_by_unit"), load("exports_by_unit")
    return {"concentration": concentration_by_country(cert, exports), "correlations": correlations(cert, exports)}


def write_tables(r: dict) -> None:
    summary = load("producer_summary")
    for lang in LANGS:
        x, names = TEXT[lang], COUNTRIES[lang]
        rows = [[names[s.country], s.year, number(s.certified_records, 0, lang, True), number(s.producers, 0, lang, True),
                 "–" if pd.isna(s.new_producers) else str(int(s.new_producers))] for s in summary.itertuples()]
        save_table(pd.DataFrame(rows, columns=x["c1"]), "table1_certified_producers", lang, x["t1"], x["n1"])
        c = r["concentration"]
        get = [lambda d: str(d["units_exporting"]), lambda d: str(d["units_certified"])]
        get += [lambda d, k=k: number(d[k]["top3"], 1, lang) for k in ("records", "exports")]
        get += [lambda d, k=k: number(d[k]["hhi"], 0, lang, True) for k in ("records", "exports")]
        get += [lambda d, k=k: number(d[k]["gini"], 2, lang) for k in ("records", "exports")]
        rows = [[label] + [g(c[k]) for k in ORDER] for label, g in zip(x["i2"], get)]
        save_table(pd.DataFrame(rows, columns=[x["ind"]] + [names[k] for k in ORDER]), "table2_concentration", lang, x["t2"], x["n2"])
        rows = []
        for key, v in r["correlations"].items():
            country, year = key.split("_")
            rows.append([names[country], year, v["n"], number(v["pearson"], 3, lang) + stars(v["pearson_p"]),
                         number(v["spearman"], 3, lang) + stars(v["spearman_p"])])
        save_table(pd.DataFrame(rows, columns=x["c3"]), "table3_correlations", lang, x["t3"], x["n3"])


if __name__ == "__main__":
    res = run()
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "descriptives.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    write_tables(res)
