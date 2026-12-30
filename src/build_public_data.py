"""Build the public, aggregated datasets in ``data/`` from the raw sources.

This script documents the data pipeline. It needs the raw files, which are NOT
distributed: the GLOBALG.A.P. lists identify individual producers (name, GGN and
municipality). Everything written to ``data/`` is aggregated by subnational unit,
fruit and year, so nobody needs this script to reproduce the article.

Usage: python src/build_public_data.py --raw /path/to/raw --out data
"""
from __future__ import annotations

import argparse
import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

YEARS = range(2018, 2023)
FRUIT_PT = {
    "abacate": "avocado", "limao": "lemon_lime", "limao_e_lima": "lemon_lime", "maca": "apple",
    "mamao": "papaya", "manga": "mango", "melancia": "watermelon", "melao": "melon", "uva": "grape",
}
FRUIT_GG = {
    "Avocado": "avocado", "Lemon": "lemon_lime", "Lime": "lemon_lime", "Apple": "apple", "Papaya": "papaya",
    "Mango": "mango", "Watermelon": "watermelon", "Melon": "melon", "Grape (table)": "grape",
}
STATES = {
    "acre": ("AC", "Acre"), "alagoas": ("AL", "Alagoas"), "amapa": ("AP", "Amapá"), "amazonas": ("AM", "Amazonas"),
    "bahia": ("BA", "Bahia"), "ceara": ("CE", "Ceará"), "distrito federal": ("DF", "Distrito Federal"),
    "espirito santo": ("ES", "Espírito Santo"), "goias": ("GO", "Goiás"), "maranhao": ("MA", "Maranhão"),
    "mato grosso": ("MT", "Mato Grosso"), "mato grosso do sul": ("MS", "Mato Grosso do Sul"),
    "minas gerais": ("MG", "Minas Gerais"), "para": ("PA", "Pará"), "paraiba": ("PB", "Paraíba"),
    "parana": ("PR", "Paraná"), "pernambuco": ("PE", "Pernambuco"), "piaui": ("PI", "Piauí"),
    "rio de janeiro": ("RJ", "Rio de Janeiro"), "rio grande do norte": ("RN", "Rio Grande do Norte"),
    "rio grande do sul": ("RS", "Rio Grande do Sul"), "rondonia": ("RO", "Rondônia"), "roraima": ("RR", "Roraima"),
    "santa catarina": ("SC", "Santa Catarina"), "sao paulo": ("SP", "São Paulo"), "sergipe": ("SE", "Sergipe"),
    "tocantins": ("TO", "Tocantins"),
}
PROVINCES = {
    "buenos aires": ("BA", "Buenos Aires"), "catamarca": ("CT", "Catamarca"), "cordoba": ("CB", "Córdoba"),
    "corrientes": ("CR", "Corrientes"), "entre rios": ("ER", "Entre Ríos"), "formosa": ("FO", "Formosa"),
    "jujuy": ("JY", "Jujuy"), "mendoza": ("MZ", "Mendoza"), "misiones": ("MN", "Misiones"),
    "neuquen": ("NQ", "Neuquén"), "rio negro": ("RN", "Río Negro"), "salta": ("SA", "Salta"),
    "san juan": ("SJ", "San Juan"), "santa fe": ("SF", "Santa Fe"), "tucuman": ("TM", "Tucumán"),
}
REGIONS = {
    "taracapa i": ("I", "Tarapacá"), "antofagasta ii": ("II", "Antofagasta"), "atacama iii": ("III", "Atacama"),
    "coquimbo iv": ("IV", "Coquimbo"), "valparaiso v": ("V", "Valparaíso"), "ohiggins vi": ("VI", "O'Higgins"),
    "maule vii": ("VII", "Maule"), "biobio viii": ("VIII", "Biobío"), "la araucania ix": ("IX", "La Araucanía"),
    "los lagos x": ("X", "Los Lagos"), "aysen xi": ("XI", "Aysén"), "magallanes xii": ("XII", "Magallanes"),
    "metropolitana": ("RM", "Metropolitana de Santiago"), "los rios xiv": ("XIV", "Los Ríos"),
    "arica y parinacota xv": ("XV", "Arica y Parinacota"), "nuble xvi": ("XVI", "Ñuble"),
}
UNITS = {"brasil": STATES, "argentina": PROVINCES, "chile": REGIONS}
COUNTRY = {"brasil": "Brazil", "argentina": "Argentina", "chile": "Chile"}
FIXES = {"cordova": "cordoba", "aisen xi": "aysen xi"}
UNASSIGNED = ["indeterminado", "mercaderia extranjera nacionalizada"]

# Destination names in Comex Stat that do not match the World Bank country list
ISO_MANUAL = {
    "Belarus": "BLR", "Bósnia-Herzegovina": "BIH", "Cayman Ilhas": "CYM", "Congo": "COG", "Coreia do Norte": "PRK",
    "Coreia do Sul": "KOR", "Coveite (Kuweit)": "KWT", "Egito": "EGY", "Eslovaquia": "SVK", "Estados Unidos": "USA",
    "Faroe Ilhas": "FRO", "Hong Kong": "HKG", "Ira": "IRN", "Kiribati": "KIR", "Marshall Ilhas": "MHL",
    "Paises Baixos (Holanda)": "NLD", "Russia": "RUS", "Singapura": "SGP", "Suazilandia": "SWZ",
    "Tcheca Republica": "CZE", "Togo": "TGO", "Turcas e Caicos Ilhas": "TCA", "Virgens Ilhas (Americanas)": "VIR",
}
N_DESTINATIONS = 143


def ascii_lower(value) -> str:
    text = unicodedata.normalize("NFKD", str(value)).encode("ascii", "ignore").decode().lower().strip()
    return FIXES.get(text, text)


def letters_only(value) -> str:
    return re.sub(r"[^a-z ]", "", ascii_lower(value)).strip()


def certification_counts(raw: Path) -> pd.DataFrame:
    """Producer-fruit records valid on 31 December, by unit, fruit and year."""
    sheets = pd.read_excel(raw / "Globalgap/gg_paises.xlsx", sheet_name=list(UNITS))
    out = []
    for key, df in sheets.items():
        df = df.assign(country=COUNTRY[key], unit=df["uf"].map(ascii_lower), fruit=df["fruta"].map(FRUIT_GG))
        df["unit_code"] = df["unit"].map(lambda u: UNITS[key][u][0])
        df["unit_name"] = df["unit"].map(lambda u: UNITS[key][u][1])
        out.append(df)
    df = pd.concat(out).rename(columns={"ano": "year", "count": "certified_records"})
    cols = ["country", "unit_code", "unit_name", "fruit", "year"]
    return df.groupby(cols, as_index=False)["certified_records"].sum()


def subnational_exports(raw: Path) -> pd.DataFrame:
    """Exports by unit, fruit and year; flows without a known origin are dropped."""
    df = pd.read_excel(raw / "UNIFICADO.xlsx", sheet_name="base")
    df["unit"] = df["uf"].map(ascii_lower)
    df = df[~df["unit"].isin(UNASSIGNED)].copy()
    df["fruit"] = df["fruta"].map(FRUIT_PT)
    df["unit_code"] = [UNITS[c][u][0] for c, u in zip(df["pais"], df["unit"])]
    df["unit_name"] = [UNITS[c][u][1] for c, u in zip(df["pais"], df["unit"])]
    df["country"] = df["pais"].map(COUNTRY)
    df = df.rename(columns={"ano": "year", "exp_usd": "exports_usd", "exp_kg": "exports_kg"})
    cols = ["country", "unit_code", "unit_name", "fruit", "year"]
    df = df.groupby(cols, as_index=False)[["exports_usd", "exports_kg"]].sum()
    return df.round({"exports_usd": 2, "exports_kg": 2})


def producer_summary(raw: Path, certification: pd.DataFrame) -> pd.DataFrame:
    """Table 1: stock of records, distinct producers and first-time producers (no identifiers kept)."""
    path = raw / "Globalgap/dados_tratados/organizados/gg_unificado.xlsx"
    df = pd.read_excel(path, sheet_name="principal")
    df["country"] = df["pais"].replace({"Brasil": "Brazil"})
    df = df[df["ano"].isin(YEARS)]
    records = certification.groupby(["country", "year"])["certified_records"].sum()
    rows = []
    for country, g in df.groupby("country"):
        first = g.groupby("ggn")["ano"].min()
        for year in YEARS:
            s = g[g["ano"] == year]
            new = np.nan if year == 2018 else int((first == year).sum())
            rows.append((country, year, int(records[country, year]), s["ggn"].nunique(), new, g["ggn"].nunique()))
    cols = ["country", "year", "certified_records", "producers", "new_producers", "distinct_producers_2018_2022"]
    return pd.DataFrame(rows, columns=cols).astype({"new_producers": "Int64"})


def pam_production(raw: Path) -> pd.DataFrame:
    """Quantity produced (tonnes) by state, fruit and year from IBGE/PAM."""
    rows = []
    for name in ["Lavoura Permanente", "Lavoura Temporária"]:
        df = pd.read_csv(raw / f"Produção Agrícola/Dados Brutos/BRASIL/Produção Agrícola - {name}.csv", dtype=str)
        current = None
        for _, r in df.iterrows():
            if pd.isna(r["Localidade"]):
                if isinstance(r["Nome"], str) and "." not in str(r["Posição"]):
                    current = ascii_lower(r["Nome"])
                continue
            if current in FRUIT_PT and r["Nome"] == "Quantidade produzida":
                for y in YEARS:
                    v = r[str(y)]
                    v = 0.0 if pd.isna(v) or v in ("-", "..", "...") else float(v)
                    rows.append((ascii_lower(r["Localidade"]), FRUIT_PT[current], y, v))
    return pd.DataFrame(rows, columns=["state", "fruit", "year", "production_t"]).drop_duplicates(["state", "fruit", "year"])


def foreign_income(raw: Path) -> pd.DataFrame:
    """Destination GDP weighted by each pair's fixed 2018-2022 export shares."""
    folder = raw / "PIB Nominal dos parceiros comerciais"
    old = pd.read_excel(folder / "PIB_paises/world_bak_gdp_usd.xlsx", sheet_name="Data")
    iso = dict(zip(old["Unnamed: 3"].map(letters_only), old["Country Code"]))
    wb = pd.read_csv(folder / "PIB_paises/wb_gdp_real_ppc_nominal_2018_2022.csv", sep=";")
    flows = pd.read_excel(folder / "base_ponderacao.xlsx", sheet_name=0)
    start = list(flows.columns).index("exp_USD") + 1
    names = list(flows.columns[start:start + N_DESTINATIONS])
    code = {n: ISO_MANUAL.get(n, iso.get(letters_only(n))) for n in names}
    keys = [flows["uf"].map(letters_only), flows["fruta"].map(FRUIT_PT)]
    totals = flows[names].astype(float).fillna(0).groupby(keys).sum()
    totals.index.names = ["state", "fruit"]

    series = {"gdp_const2015usd": "income_real_fixed", "gdp_ppp_const2021intl": "income_ppp_fixed",
              "gdp_current_usd": "income_nominal_fixed"}
    out = None
    for col, label in series.items():
        gdp = wb.assign(v=pd.to_numeric(wb[col], errors="coerce")).pivot_table(index="iso3", columns="ano", values="v")
        dest = pd.DataFrame({n: gdp.loc[code[n]] for n in names if code[n] in gdp.index}).T
        dest = dest[dest.notna().all(axis=1)]          # complete series only, so the basket never changes
        w = totals[dest.index]
        w = w.div(w.sum(axis=1), axis=0)
        long = (w @ dest).stack().rename(label)
        long.index.names = ["state", "fruit", "year"]
        out = long.to_frame() if out is None else out.join(long)
    return out.reset_index()


def recoded_certification(raw: Path) -> pd.DataFrame:
    """Counts rebuilt from the lists: original label and the 2022 label of the same producer."""
    path = raw / "Globalgap/dados_tratados/organizados/gg_unificado.xlsx"
    x = pd.read_excel(path, sheet_name="principal")
    x = x[x["pais"] == "Brazil"].assign(fruit=lambda d: d["fruta"].map(FRUIT_GG), state=lambda d: d["uf"].map(ascii_lower))
    label22 = x[x["ano"] == 2022].groupby("ggn")["fruit"].apply(lambda s: sorted(set(s)))
    rows = []
    for (ggn, year, state), d in x.groupby(["ggn", "ano", "state"]):
        fruits = sorted(set(d["fruit"]))
        recoded = label22.get(ggn, fruits) if year < 2022 else fruits
        rows += [(state, f, year, "cert_from_lists") for f in fruits]
        rows += [(state, f, year, "cert_recoded_2022") for f in recoded]
    df = pd.DataFrame(rows, columns=["state", "fruit", "year", "version"])
    return df.groupby(["state", "fruit", "year", "version"]).size().unstack("version", fill_value=0).reset_index()


def brazil_panel(raw: Path, certification: pd.DataFrame) -> pd.DataFrame:
    """Balanced grid of 161 state-fruit pairs x 5 years (693 positive export flows + 112 zeros)."""
    base = pd.read_excel(raw / "BASE_BRASIL.xlsx", sheet_name="sem_indeterminado")
    base["fruit"] = base["fruta"].map(FRUIT_PT)
    base = base.rename(columns={"estado": "state", "regiao": "region", "ano": "year", "exp_fob": "exports_usd",
                                "exp_kg": "exports_kg", "renda_internacional": "income_nominal_annual"})
    base["certified_records"] = base["empresas_gg"].fillna(0)
    pairs = base[["state", "fruit", "region"]].drop_duplicates(["state", "fruit"])
    grid = pairs.merge(pd.DataFrame({"year": list(YEARS)}), how="cross")
    key = ["state", "fruit", "year"]
    df = grid.merge(base[key + ["exports_usd", "exports_kg", "certified_records", "income_nominal_annual",
                                "qte_produzida(ton)"]], on=key, how="left")
    df = df.merge(pam_production(raw), on=key, how="left").merge(foreign_income(raw), on=key, how="left")
    df = df.merge(recoded_certification(raw), on=key, how="left")
    lists = certification[certification["country"] == "Brazil"].assign(
        state=lambda d: d["unit_name"].map(ascii_lower)).rename(columns={"certified_records": "listed"})
    df = df.merge(lists[key + ["listed"]], on=key, how="left")

    observed = df["exports_usd"].notna()
    df["certified_records"] = np.where(observed, df["certified_records"], df["listed"].fillna(0)).astype(int)
    df["production_t"] = df["production_t"].fillna(df["qte_produzida(ton)"]).fillna(0)
    for c in ["exports_usd", "exports_kg", "cert_from_lists", "cert_recoded_2022"]:
        df[c] = df[c].fillna(0).astype("int64")
    df["state_code"] = df["state"].map(lambda s: STATES[s][0])
    df["state"] = df["state"].map(lambda s: STATES[s][1])
    df["production_t"] = df["production_t"].astype("int64")
    for c in [c for c in df.columns if c.startswith("income_")]:
        df[c] = df[c].round(0)
    cols = ["state_code", "state", "region", "fruit", "year", "exports_usd", "exports_kg", "certified_records",
            "cert_from_lists", "cert_recoded_2022", "production_t", "income_real_fixed", "income_ppp_fixed",
            "income_nominal_fixed", "income_nominal_annual"]
    return df[cols].sort_values(["state", "fruit", "year"]).reset_index(drop=True)


def drop_islets(shape, min_area: float = 0.05):
    """Keep the largest polygon and any part above ``min_area`` square degrees."""
    from shapely.geometry import MultiPolygon

    parts = sorted(getattr(shape, "geoms", [shape]), key=lambda s: s.area, reverse=True)
    parts = [s for i, s in enumerate(parts) if s.geom_type == "Polygon" and (i == 0 or s.area > min_area)]
    return MultiPolygon(parts)


def simplified_maps(raw: Path, out: Path) -> None:
    import geopandas as gpd
    from shapely.geometry import box
    from shapely.ops import unary_union

    src = raw / "Shapefiles"
    br = gpd.read_file(src / "BRASIL/BR_UF_2022.shp").to_crs(4326)
    br["unit_code"] = br["SIGLA_UF"]
    ar = gpd.read_file(src / "ARGENTINA/provincia.shp").to_crs(4326)
    codes = {k: v[0] for k, v in PROVINCES.items()} | {
        "ciudad autonoma de buenos aires": "CABA", "san luis": "SL", "la rioja": "LR", "chaco": "CC", "santa cruz": "SC",
        "chubut": "CH", "santiago del estero": "SE", "la pampa": "LP",
        "tierra del fuego, antartida e islas del atlantico sur": "TF"}
    ar["unit_code"] = ar["nam"].map(ascii_lower).map(codes)
    # Mainland and Tierra del Fuego: ocean islands and the Antarctic sector are not drawn
    ar["geometry"] = ar.geometry.make_valid().intersection(
        unary_union([box(-74, -48, -53, -21.5), box(-74, -55.2, -63.5, -48)]))
    cl = gpd.read_file(src / "CHILE/Regional.shp").to_crs(4326)
    cl = cl[cl["codregion"] > 0].copy()
    roman = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI", 7: "VII", 8: "VIII", 9: "IX", 10: "X", 11: "XI",
             12: "XII", 13: "RM", 14: "XIV", 15: "XV", 16: "XVI"}
    cl["unit_code"] = cl["codregion"].map(roman)
    cl["geometry"] = cl.geometry.make_valid().intersection(box(-76, -56, -66, -17))
    for name, g in {"brazil": br, "argentina": ar, "chile": cl}.items():
        g = g[["unit_code", "geometry"]].copy()
        g["geometry"] = g.geometry.simplify(0.03, preserve_topology=True).map(drop_islets)
        path = out / f"{name}.geojson"
        path.unlink(missing_ok=True)
        g[~g.geometry.is_empty].to_file(path, driver="GeoJSON", COORDINATE_PRECISION=3)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--raw", type=Path, required=True)
    p.add_argument("--out", type=Path, default=Path("data"))
    a = p.parse_args()
    processed = a.out / "processed"
    processed.mkdir(parents=True, exist_ok=True)
    (a.out / "geo").mkdir(parents=True, exist_ok=True)
    cert = certification_counts(a.raw)
    cert.to_csv(processed / "certification_by_unit.csv", index=False)
    subnational_exports(a.raw).to_csv(processed / "exports_by_unit.csv", index=False)
    producer_summary(a.raw, cert).to_csv(processed / "producer_summary.csv", index=False)
    brazil_panel(a.raw, cert).to_csv(processed / "panel_brazil.csv", index=False, float_format="%.0f")
    simplified_maps(a.raw, a.out / "geo")


if __name__ == "__main__":
    main()
