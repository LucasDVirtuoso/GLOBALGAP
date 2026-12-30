# Certificação GLOBALG.A.P. e exportações de frutas

**Português** | [English](README.en.md)

[![Reprodução](https://github.com/LucasDVirtuoso/GLOBALGAP/actions/workflows/reproduce.yml/badge.svg)](https://github.com/LucasDVirtuoso/GLOBALGAP/actions/workflows/reproduce.yml)
[![DOI](https://img.shields.io/badge/DOI-10.24302%2Fdrd.v16.5994-257de0)](https://doi.org/10.24302/drd.v16.5994)
![Python](https://img.shields.io/badge/Python-3.13-257de0)

Código e dados do artigo publicado na revista *DRd – Desenvolvimento Regional em debate* (v. 16, p. 846-871, 2026), em coautoria com Talles Girardi de Mendonça (UFSJ).

**A pergunta:** certificar mais produtores faz um estado exportar mais frutas?

**A resposta:** estados e frutas com mais produtores certificados exportam mais, cerca de 4,4% por registro adicional. Mas, quando cada par estado-fruta é comparado consigo mesmo ao longo do tempo, essa associação positiva desaparece. O padrão é compatível com autosseleção: quem já exporta é quem busca o certificado.

É como observar que bairros com mais academias têm moradores mais em forma. Isso não prova que abrir uma academia muda o bairro, porque ela pode ter ido para onde já havia público.

![Efeito estimado da certificação por especificação](figures/pt/fig1_certification_effect.png)

## Resultados em números

| O que se compara | Efeito de um registro a mais | Leitura |
|:--|--:|:--|
| Estados e frutas diferentes | +4,4% a +5,8% | Positivo e significativo a 1% |
| O mesmo par estado-fruta, ano a ano | −1,4% | Negativo, mas frágil: some com defasagem, com zeros (PPML) e só com pares certificados |
| O mesmo par, com os fluxos zerados (PPML) | 0,0% | Nulo |

- **Certificação em alta no Brasil:** o estoque de registros cresceu 54,3% entre 2018 e 2022. No Chile caiu 11,4% e, na Argentina, 5,8%.
- **Concentração alta:** três unidades reúnem 73,0% dos registros no Brasil, 68,5% no Chile e 84,9% na Argentina.
- **Pouca variação no tempo:** só 40 dos 161 pares estado-fruta mudaram de número de registros. Isso limita o que o painel consegue detectar.

Tabelas completas em [`results/pt`](results/pt): [produtores](results/pt/table1_certified_producers.md), [concentração](results/pt/table2_concentration.md), [correlações](results/pt/table3_correlations.md), [painel](results/pt/table4_panel_estimates.md) e [robustez](results/pt/table5_robustness.md).

<details>
<summary><b>Ver os outros gráficos</b></summary>

![Comparação entre pares e dentro dos pares](figures/pt/fig2_between_within.png)
![Evolução do estoque de certificados](figures/pt/fig3_certification_trend.png)
![Mapas da certificação no Brasil, na Argentina e no Chile](figures/pt/fig4_certification_maps.png)

</details>

## O que o projeto demonstra

| Competência | Onde ver |
|:--|:--|
| Integração de bases de três países, com fontes e formatos diferentes | [`src/build_public_data.py`](src/build_public_data.py) |
| Econometria de painel: efeitos fixos, PPML, erros agrupados e wild cluster bootstrap | [`src/estimation.py`](src/estimation.py) |
| Visualização e mapas em Python | [`src/figures.py`](src/figures.py) |
| Testes automáticos que conferem os números publicados | [`tests/`](tests/test_published_results.py) |
| Cuidado com dados de pessoas | [`docs/dados.md`](docs/dados.md) |

## Como reproduzir

```bash
git clone https://github.com/LucasDVirtuoso/GLOBALGAP.git
cd GLOBALGAP
python -m venv .venv && source .venv/bin/activate   # no Windows: .venv\Scripts\activate
pip install -r requirements.txt
python src/run_all.py   # gera tabelas e gráficos
pytest -q               # compara com o artigo
```

Para uma leitura guiada, abra o [notebook em português](notebooks/analise.ipynb).

## Estrutura

```text
data/processed/   bases agregadas, prontas para análise (CSV)
data/geo/         malhas simplificadas para os mapas
src/              tratamento, estimação, tabelas e gráficos
tests/            conferência com os números publicados
results/          tabelas em português (pt) e inglês (en)
figures/          gráficos em português (pt) e inglês (en)
notebooks/        leitura guiada nos dois idiomas
docs/             dados e método
```

## Dados e método

O painel cobre 23 estados, 8 frutas e 5 anos: 693 observações com exportação e 112 combinações sem exportação. As fontes são GLOBALG.A.P., Comex Stat, IBGE, Banco Mundial, ODEPA e INDEC.

As listas originais da GLOBALG.A.P. identificam produtores e **não são distribuídas aqui**. Este repositório traz só contagens por estado, província ou região. Detalhes em [dados](docs/dados.md) e [método](docs/metodologia.md).

## Limites

- Os resultados são **associações, não efeitos causais**.
- O painel é curto, e a certificação é medida em número de registros, não em área ou volume.
- Para Argentina e Chile há apenas estatística descritiva e correlações.

## Como citar

> VIRTUOSO, Lucas Duarte; MENDONÇA, Talles Girardi de. Certificação GLOBALG.A.P. e exportações de frutas: evidências regionais para Brasil, Chile e Argentina (2018–2022). **DRd – Desenvolvimento Regional em debate**, v. 16, p. 846-871, 16 dez. 2026. DOI: https://doi.org/10.24302/drd.v16.5994

## Contato

**Lucas Duarte Virtuoso**, economista e mestrando em Economia na UFU: [LinkedIn](https://www.linkedin.com/in/lucasduartevirtuoso) · [GitHub](https://github.com/LucasDVirtuoso) · [ORCID](https://orcid.org/0009-0004-3900-3767)
