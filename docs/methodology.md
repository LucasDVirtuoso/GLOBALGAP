# Method

[Português](metodologia.md)

## The idea

There are two explanations for certification and exports moving together:

1. **Catalyst:** the certificate opens markets, and exports grow after it.
2. **Self-selection:** those who already export seek the certificate, so the link exists even without an effect.

The panel helps to tell them apart. If the first holds, a state-fruit pair should export more **after** it gains certified producers. If only the second holds, the difference shows up across pairs but not within them.

## Specifications

The baseline compares different states and fruits:

$$\ln x_{ift} = \alpha_i + \gamma_f + \lambda_t + \beta_1 C_{ift} + \beta_2 \ln P_{ift} + \beta_3 \ln Q_{ift} + \beta_4 Z_{ift} + \beta_5 \ln Y^{*}_{ift} + \varepsilon_{ift}$$

The preferred one compares each pair with itself:

$$\ln x_{ift} = \alpha_{if} + \lambda_t + \beta_1 C_{ift} + \beta_3 \ln Q_{ift} + \beta_4 Z_{ift} + \beta_5 \ln \bar{Y}^{*}_{ift} + \varepsilon_{ift}$$

| Symbol | Meaning |
|:--|:--|
| $x$ | Export value (US$ FOB) |
| $C$ | Certification records on 31 December |
| $P$ | Unit value (US$/kg), left out of the preferred model because it is computed from $x$ |
| $Q$, $Z$ | Production and an indicator for no recorded production |
| $Y^{*}$ | Destination GDP in current US$, weighted by each destination's share in the pair's exports |

## Choices that matter

- **Fixed weights for foreign income.** Using each destination's share over 2018–2022 keeps the variable from moving just because the export mix changed.
- **Income measure.** The main estimates use GDP in current dollars. Table 5 repeats the exercise with real and PPP GDP, and the reading on certification is the same.
- **Zeros with PPML.** Logs drop the 112 cases without exports. Poisson pseudo-maximum likelihood keeps them.
- **Clustered errors.** By pair or by state. With only 22 or 23 states, inference is backed by a wild cluster bootstrap with Webb weights.
- **Diagnostics.** The Wooldridge test points to serial correlation, which supports clustered errors. The Mundlak test favours fixed effects.

## What the method does not solve

Fixed effects remove what is permanent in each pair, but not shocks that move certification and exports together. A causal effect would need an instrumental variable or a difference-in-differences design around first adoptions.
