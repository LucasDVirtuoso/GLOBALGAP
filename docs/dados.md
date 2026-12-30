# Dados

[English](data.md)

## Fontes

| Tema | Fonte | Uso |
|:--|:--|:--|
| Certificação | GLOBALG.A.P., listas de produtores sob certificação no padrão IFA FV em 31 de dezembro, obtidas junto à organização | Número de registros produtor-fruta |
| Exportações, Brasil | Comex Stat (MDIC) | Valor FOB, peso e país de destino |
| Exportações, Chile | ODEPA | Valor e peso por região |
| Exportações, Argentina | INDEC, setor Origen Provincial de las Exportaciones (OPEX) | Valor e peso por província |
| Produção, Brasil | IBGE, Produção Agrícola Municipal (PAM) | Quantidade produzida |
| PIB dos destinos | Banco Mundial, World Development Indicators | Renda externa |
| Malhas territoriais | IBGE (Brasil) e arquivos públicos da Argentina e do Chile, simplificados | Mapas |

## Privacidade

As listas da GLOBALG.A.P. trazem nome, número GGN e município de cada produtor, e muitos são pessoas físicas. Por isso:

- nenhum dado individual está neste repositório;
- as bases públicas têm só contagens por unidade subnacional, fruta e ano;
- `src/build_public_data.py` documenta o tratamento, mas exige os arquivos originais, que devem ser pedidos à [GLOBALG.A.P.](https://www.globalgap.org/)

## `panel_brazil.csv`

Uma linha por estado, fruta e ano: 161 pares × 5 anos = 805 linhas, das quais 693 têm exportação.

| Coluna | Significado |
|:--|:--|
| `state_code`, `state`, `region` | Sigla, estado e grande região |
| `fruit` | `apple` maçã, `avocado` abacate, `grape` uva, `lemon_lime` limão e lima, `mango` manga, `melon` melão, `papaya` mamão, `watermelon` melancia |
| `year` | Ano, de 2018 a 2022 |
| `exports_usd`, `exports_kg` | Exportações em US$ FOB correntes e em kg (0 = sem exportação) |
| `certified_records` | Registros produtor-fruta com certificado válido em 31 de dezembro |
| `cert_from_lists` | Registros recalculados diretamente das listas |
| `cert_recoded_2022` | Registros com o produto de 2022 do mesmo produtor |
| `production_t` | Produção em toneladas (0 = a PAM não registra produção) |
| `income_real_fixed` | PIB dos destinos em US$ constantes de 2015, com pesos fixos de 2018–2022 |
| `income_ppp_fixed` | PIB dos destinos em PPC, dólares internacionais constantes de 2021, com pesos fixos |
| `income_nominal_fixed` | PIB dos destinos em US$ correntes, com pesos fixos |
| `income_nominal_annual` | PIB dos destinos em US$ correntes, com pesos de cada ano (vazio sem exportação) |

## Outras bases

- `certification_by_unit.csv`: registros por país, unidade subnacional, fruta e ano.
- `exports_by_unit.csv`: exportações por país, unidade subnacional, fruta e ano, sem fluxos de origem indeterminada.
- `producer_summary.csv`: total de registros, produtores distintos e novos produtores por país e ano.

## Cuidado com a classificação das frutas

Entre as listas de 2021 e 2022, a classificação do produto certificado mudou. Até 2021, um produtor mantém o mesmo produto de um ano para o outro em pelo menos 95% dos casos. Entre 2021 e 2022, essa proporção cai para 65% no Brasil e 79% no Chile. As colunas `cert_from_lists` e `cert_recoded_2022` existem para testar se isso afeta os resultados.
