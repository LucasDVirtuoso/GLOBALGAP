# Método

[English](methodology.md)

## A ideia

Há duas explicações para certificação e exportação andarem juntas:

1. **Catalisador:** o certificado abre mercados, e as exportações crescem depois dele.
2. **Autosseleção:** quem já exporta busca o certificado, e a associação existe mesmo sem efeito.

O painel ajuda a separar as duas. Se a primeira vale, um par estado-fruta deveria exportar mais **depois** de ganhar produtores certificados. Se só a segunda vale, a diferença aparece entre pares, mas não dentro deles.

## Especificações

A referência compara estados e frutas diferentes:

$$\ln x_{ift} = \alpha_i + \gamma_f + \lambda_t + \beta_1 C_{ift} + \beta_2 \ln P_{ift} + \beta_3 \ln Q_{ift} + \beta_4 Z_{ift} + \beta_5 \ln Y^{*}_{ift} + \varepsilon_{ift}$$

A preferida compara cada par consigo mesmo:

$$\ln x_{ift} = \alpha_{if} + \lambda_t + \beta_1 C_{ift} + \beta_3 \ln Q_{ift} + \beta_4 Z_{ift} + \beta_5 \ln \bar{Y}^{*}_{ift} + \varepsilon_{ift}$$

| Símbolo | Significado |
|:--|:--|
| $x$ | Valor exportado (US$ FOB) |
| $C$ | Registros de certificação em 31 de dezembro |
| $P$ | Valor unitário (US$/kg), fora da preferida por ser calculado a partir de $x$ |
| $Q$, $Z$ | Produção e indicador de produção não registrada |
| $Y^{*}$ | PIB dos destinos em US$ correntes, ponderado pela participação nas exportações do par |

## Escolhas que importam

- **Pesos fixos na renda externa.** Usar a participação de cada destino no acumulado de 2018 a 2022 evita que a variável mude só porque a pauta mudou.
- **Medida de renda.** As estimativas principais usam o PIB em dólares correntes. A Tabela 5 repete o exercício com PIB real e em PPC, e a leitura sobre a certificação é a mesma.
- **Zeros com PPML.** O logaritmo descarta os 112 casos sem exportação. A Pseudo-Máxima Verossimilhança de Poisson os mantém.
- **Erros agrupados.** Por par ou por estado. Como há só 22 ou 23 estados, a inferência é complementada por wild cluster bootstrap com pesos de Webb.
- **Diagnósticos.** O teste de Wooldridge indica autocorrelação serial, o que justifica os erros agrupados. O teste de Mundlak favorece efeitos fixos.

## O que o método não resolve

Efeitos fixos removem o que é permanente em cada par, mas não choques que mudam certificação e exportação ao mesmo tempo. Um efeito causal exigiria variável instrumental ou diferenças em diferenças em torno das primeiras adesões.
