# GLOBALG.A.P. certification and fruit exports

[Português](README.md) | **English**

[![Reproduction](https://github.com/LucasDVirtuoso/GLOBALGAP/actions/workflows/reproduce.yml/badge.svg)](https://github.com/LucasDVirtuoso/GLOBALGAP/actions/workflows/reproduce.yml)
[![DOI](https://img.shields.io/badge/DOI-10.24302%2Fdrd.v16.5994-257de0)](https://doi.org/10.24302/drd.v16.5994)
![Python](https://img.shields.io/badge/Python-3.13-257de0)

Code and data for the article published in *DRd – Desenvolvimento Regional em debate* (v. 16, pp. 846-871, 2026), co-authored with Talles Girardi de Mendonça (UFSJ). The article is in Portuguese, with an English abstract.

**The question:** does certifying more producers make a state export more fruit?

**The answer:** states and fruits with more certified producers do export more, by about 4.4% per additional record. But once each state-fruit pair is compared with itself over time, that positive link disappears. The pattern fits self-selection: producers who already export are the ones who seek the certificate.

It is like noticing that neighbourhoods with more gyms have fitter residents. That does not prove that opening a gym changes the neighbourhood, because the gym may have gone where the customers already were.

![Estimated certification effect by specification](figures/en/fig1_certification_effect.png)

## Results in numbers

| What is compared | Effect of one more record | Reading |
|:--|--:|:--|
| Different states and fruits | +4.4% to +5.8% | Positive, significant at 1% |
| The same state-fruit pair, year by year | −1.4% | Negative but fragile: it fades with a lag, with zero flows (PPML) and with certified pairs only |
| The same pair, including zero flows (PPML) | 0.0% | No effect |

- **Certification rose in Brazil:** the stock of records grew 54.3% between 2018 and 2022. It fell 11.4% in Chile and 5.8% in Argentina.
- **High concentration:** three units hold 73.0% of the records in Brazil, 68.5% in Chile and 84.9% in Argentina.
- **Little change over time:** only 40 of the 161 state-fruit pairs changed their number of records. This limits what the panel can detect.

Full tables in [`results/en`](results/en): [producers](results/en/table1_certified_producers.md), [concentration](results/en/table2_concentration.md), [correlations](results/en/table3_correlations.md), [panel](results/en/table4_panel_estimates.md) and [robustness](results/en/table5_robustness.md).

<details>
<summary><b>See the other charts</b></summary>

![Across-pair and within-pair comparison](figures/en/fig2_between_within.png)
![Stock of certificates over time](figures/en/fig3_certification_trend.png)
![Certification maps for Brazil, Argentina and Chile](figures/en/fig4_certification_maps.png)

</details>

## What this project shows

| Skill | Where to look |
|:--|:--|
| Integrating data from three countries with different sources and formats | [`src/build_public_data.py`](src/build_public_data.py) |
| Panel econometrics: fixed effects, PPML, clustered errors and wild cluster bootstrap | [`src/estimation.py`](src/estimation.py) |
| Charts and maps in Python | [`src/figures.py`](src/figures.py) |
| Automated tests that check the published numbers | [`tests/`](tests/test_published_results.py) |
| Care with personal data | [`docs/data.md`](docs/data.md) |

## How to reproduce

```bash
git clone https://github.com/LucasDVirtuoso/GLOBALGAP.git
cd GLOBALGAP
python -m venv .venv && source .venv/bin/activate   # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
python src/run_all.py   # builds tables and charts
pytest -q               # compares them with the article
```

For a guided read, open the [English notebook](notebooks/analysis.ipynb).

## Structure

```text
data/processed/   aggregated, analysis-ready datasets (CSV)
data/geo/         simplified boundaries for the maps
src/              data preparation, estimation, tables and charts
tests/            checks against the published numbers
results/          tables in Portuguese (pt) and English (en)
figures/          charts in Portuguese (pt) and English (en)
notebooks/        guided read in both languages
docs/             data and method
```

## Data and method

The panel covers 23 states, 8 fruits and 5 years: 693 observations with exports and 112 combinations without. Sources are GLOBALG.A.P., Comex Stat, IBGE, the World Bank, ODEPA and INDEC.

The original GLOBALG.A.P. lists identify producers and are **not distributed here**. This repository holds only counts by state, province or region. See [data](docs/data.md) and [method](docs/methodology.md).

## Limits

- The results are **associations, not causal effects**.
- The panel is short, and certification is measured in number of records, not in area or volume.
- For Argentina and Chile there are only descriptive statistics and correlations.

## How to cite

> VIRTUOSO, Lucas Duarte; MENDONÇA, Talles Girardi de. Certificação GLOBALG.A.P. e exportações de frutas: evidências regionais para Brasil, Chile e Argentina (2018–2022). **DRd – Desenvolvimento Regional em debate**, v. 16, p. 846-871, 16 Dec. 2026. DOI: https://doi.org/10.24302/drd.v16.5994

## Contact

**Lucas Duarte Virtuoso**, economist and master's student in Economics at UFU, Brazil: [LinkedIn](https://www.linkedin.com/in/lucasduartevirtuoso) · [GitHub](https://github.com/LucasDVirtuoso) · [ORCID](https://orcid.org/0009-0004-3900-3767)
