# Data

[Português](dados.md)

## Sources

| Topic | Source | Use |
|:--|:--|:--|
| Certification | GLOBALG.A.P., lists of producers under IFA FV certification on 31 December, obtained from the organisation | Number of producer-fruit records |
| Exports, Brazil | Comex Stat (MDIC) | FOB value, weight and destination country |
| Exports, Chile | ODEPA | Value and weight by region |
| Exports, Argentina | INDEC, Origen Provincial de las Exportaciones (OPEX) | Value and weight by province |
| Production, Brazil | IBGE, Municipal Agricultural Production (PAM) | Quantity produced |
| Destination GDP | World Bank, World Development Indicators | Foreign income |
| Boundaries | IBGE (Brazil) and public files for Argentina and Chile, simplified | Maps |

## Privacy

The GLOBALG.A.P. lists give the name, GGN number and municipality of each producer, and many are private individuals. For that reason:

- there are no individual records in this repository;
- the public datasets hold only counts by subnational unit, fruit and year;
- `src/build_public_data.py` documents the preparation but needs the original files, which must be requested from [GLOBALG.A.P.](https://www.globalgap.org/)

## `panel_brazil.csv`

One row per state, fruit and year: 161 pairs × 5 years = 805 rows, of which 693 have exports.

| Column | Meaning |
|:--|:--|
| `state_code`, `state`, `region` | Abbreviation, state and macro-region |
| `fruit` | `apple`, `avocado`, `grape`, `lemon_lime`, `mango`, `melon`, `papaya`, `watermelon` |
| `year` | Year, 2018 to 2022 |
| `exports_usd`, `exports_kg` | Exports in current US$ FOB and in kg (0 = no exports) |
| `certified_records` | Producer-fruit records with a certificate valid on 31 December |
| `cert_from_lists` | Records recomputed directly from the lists |
| `cert_recoded_2022` | Records using the same producer's 2022 product |
| `production_t` | Production in tonnes (0 = PAM records no production) |
| `income_real_fixed` | Destination GDP in constant 2015 US$, fixed 2018–2022 weights |
| `income_ppp_fixed` | Destination GDP in PPP, constant 2021 international dollars, fixed weights |
| `income_nominal_fixed` | Destination GDP in current US$, fixed weights |
| `income_nominal_annual` | Destination GDP in current US$, each year's weights (empty without exports) |

## Other datasets

- `certification_by_unit.csv`: records by country, subnational unit, fruit and year.
- `exports_by_unit.csv`: exports by country, subnational unit, fruit and year, excluding flows of unknown origin.
- `producer_summary.csv`: total records, distinct producers and new producers by country and year.

## A caveat on fruit labels

The classification of certified products changed between the 2021 and 2022 lists. Up to 2021, a producer keeps the same product from one year to the next in at least 95% of cases. Between 2021 and 2022 that share falls to 65% in Brazil and 79% in Chile. The columns `cert_from_lists` and `cert_recoded_2022` exist to test whether this affects the results.
