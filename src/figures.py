"""Figures in Portuguese and English."""
from __future__ import annotations

import json

import matplotlib

matplotlib.use("Agg")
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch

from common import COUNTRIES, FIGURES, GEO, LANGS, RESULTS, load, number
from estimation import prepare

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
SEQUENTIAL = ["#f1f3f5", "#cfe2f9", "#9cc4f2", "#5f9fe8", "#257de0", "#134a8c"]
BINS, BIN_LABELS = [-1, 0, 10, 50, 200, 500, 1e9], ["0", "1–10", "11–50", "51–200", "201–500", "> 500"]

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": GRID, "axes.spines.top": False,
                     "axes.spines.right": False, "svg.hashsalt": "globalgap"})

T = {
    "pt": {
        "f1": "A associação positiva some quando cada par estado-fruta é comparado consigo mesmo",
        "s1": "Variação nas exportações associada a um registro de certificação a mais (%), com IC de 95%. Brasil, 2018–2022",
        "g1": ["Entre pares diferentes (EF de estado, fruta e ano)", "Dentro do mesmo par, ao longo do tempo (EF de par e ano)"],
        "l1": ["Referência (col. 1)", "Produção nula e renda de pesos fixos (col. 2)", "Preferida (col. 4)", "Certificação defasada (col. 5)", "PPML com zeros (col. 8)",
               "Amostra 2018–2021", "Só pares com certificação"],
        "f2": "Quem tem mais certificação exporta mais, mas quem ganhou certificação não exportou mais",
        "p2": ["Entre pares: médias de 2018–2022", "Dentro do par: desvio em relação à própria média"],
        "x2": ["ln(1 + registros), média do par", "Registros, desvio da média do par"], "y2": ["ln exportações (US$), média do par", "ln exportações, desvio da média"],
        "z2": "{n} pontos ficam fora do painel direito, mas entram no cálculo da reta.",
        "f3": "O estoque de certificados cresceu 54% no Brasil e recuou no Chile e na Argentina", "s3": "Registros produtor-fruta válidos em 31 de dezembro (2018 = 100)",
        "f4": "A certificação se concentra em poucos polos exportadores", "s4": "Registros produtor-fruta, soma de 2018 a 2022", "leg4": "Registros"},
    "en": {
        "f1": "The positive link vanishes when each state-fruit pair is compared with itself",
        "s1": "Change in exports associated with one more certification record (%), with 95% CI. Brazil, 2018–2022",
        "g1": ["Across different pairs (state, fruit and year FE)", "Within the same pair, over time (pair and year FE)"],
        "l1": ["Baseline (col. 1)", "Zero production and fixed-weight income (col. 2)", "Preferred (col. 4)", "Lagged certification (col. 5)", "PPML with zeros (col. 8)",
               "2018–2021 sample", "Certified pairs only"],
        "f2": "Pairs with more certification export more, but pairs that gained certification did not",
        "p2": ["Across pairs: 2018–2022 means", "Within pairs: deviation from own mean"],
        "x2": ["ln(1 + records), pair mean", "Records, deviation from pair mean"], "y2": ["ln exports (US$), pair mean", "ln exports, deviation from mean"],
        "z2": "{n} points fall outside the right panel but enter the fitted line.",
        "f3": "The stock of certificates grew 54% in Brazil and shrank in Chile and Argentina", "s3": "Producer-fruit records valid on 31 December (2018 = 100)",
        "f4": "Certification clusters in a few export hubs", "s4": "Producer-fruit records, 2018–2022 total", "leg4": "Records"},
}


def titles(fig, title: str, subtitle: str = "") -> None:
    fig.text(0.02, 0.975, title, fontsize=13, fontweight="bold", va="top", color=INK)
    fig.text(0.02, 0.915, subtitle, fontsize=9.5, va="top", color=MUTED)


def save(fig, lang: str, name: str) -> None:
    folder = FIGURES / lang
    folder.mkdir(parents=True, exist_ok=True)
    fig.savefig(folder / f"{name}.png", dpi=180, facecolor="white")
    plt.close(fig)


def coefficient_plot(r: dict, lang: str) -> None:
    t4, t5, t = r["table4"], r["table5"], T[lang]
    pick = lambda c, v="cert": (t4[c]["coef"][v], t4[c]["se"][v])
    side = lambda k: (t5[k]["within"]["coef"], t5[k]["within"]["se"])
    est = [pick("(1)"), pick("(2)"), pick("(4)"), pick("(5)", "cert_lag"), pick("(8)"), side("sample_2018_2021"), side("certified_pairs")]
    fig, ax = plt.subplots(figsize=(10, 5.6))
    fig.subplots_adjust(left=0.37, right=0.95, top=0.80, bottom=0.17)
    ypos = [0, 1, 2.6, 3.6, 4.6, 5.6, 6.6]
    ax.axvline(0, color=MUTED, lw=1.2)
    pct = lambda b: 100 * (np.exp(b) - 1)
    for i, ((b, s), y) in enumerate(zip(est, ypos)):
        color = BLUE if i < 2 else ORANGE
        lo, hi = pct(b - 1.96 * s), pct(b + 1.96 * s)
        ax.plot([lo, hi], [y, y], color=color, lw=2, solid_capstyle="round")
        ax.plot(pct(b), y, "o", ms=9, color=color, mec="white", mew=1.5)
        sign = "+" if round(pct(b), 1) > 0 else ""
        ax.text(9.6, y, f"{sign}{number(pct(b), 1, lang)}%", va="center", ha="right", fontsize=10.5, fontweight="bold")
    ax.set_yticks(ypos, t["l1"], color=INK)
    ax.invert_yaxis()
    ax.set_xlim(-6.5, 9.8)
    ax.set_xticks(range(-6, 9, 2))
    ax.xaxis.set_major_formatter(lambda v, _: f"{number(v, 0, lang)}%")
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    ax.spines[["left", "bottom"]].set_visible(False)
    handles = [plt.Line2D([], [], marker="o", color=c, lw=2, ms=7, label=l) for c, l in zip((BLUE, ORANGE), t["g1"])]
    fig.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.01, 0.0), ncol=1, frameon=False, fontsize=9.5)
    titles(fig, t["f1"], t["s1"])
    save(fig, lang, "fig1_certification_effect")


def between_within(lang: str, limit: float = 30) -> None:
    _, obs = prepare()
    t = T[lang]
    means = obs.groupby("pair")[["cert", "ln_exports"]].mean()
    dev = obs[["cert", "ln_exports"]] - obs.groupby("pair")[["cert", "ln_exports"]].transform("mean")
    dev = dev[obs.groupby("pair")["cert"].transform("nunique") > 1]
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    fig.subplots_adjust(left=0.08, right=0.98, top=0.78, bottom=0.17, wspace=0.22)
    panels = [(np.log1p(means["cert"]), means["ln_exports"], BLUE), (dev["cert"], dev["ln_exports"], ORANGE)]
    hidden = int((dev["cert"].abs() > limit).sum())
    for i, (ax, (x, y, color)) in enumerate(zip(axes, panels)):
        ax.scatter(x, y, s=46, color=color, alpha=0.6, edgecolor="white", linewidth=0.8)
        slope, intercept = np.polyfit(x, y, 1)
        lo, hi = (x.min(), x.max()) if i == 0 else (-limit, limit)
        ax.plot([lo, hi], [intercept + slope * lo, intercept + slope * hi], color=INK, lw=1.8)
        ax.set_title(t["p2"][i], loc="left", fontsize=10.5, color=INK)
        ax.set_xlabel(t["x2"][i])
        ax.set_ylabel(t["y2"][i])
        ax.xaxis.set_major_formatter(lambda v, _: number(v, 0, lang))
        ax.yaxis.set_major_locator(plt.MultipleLocator(5 if i == 0 else 2))
        ax.yaxis.set_major_formatter(lambda v, _: number(v, 0, lang))
        ax.grid(color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(length=0)
    axes[1].set_xlim(-limit * 1.05, limit * 1.05)
    if hidden:
        fig.text(0.02, 0.025, t["z2"].format(n=hidden), fontsize=8.5, color=MUTED)
    titles(fig, t["f2"])
    save(fig, lang, "fig2_between_within")


def trend(lang: str) -> None:
    df = load("producer_summary").pivot(index="year", columns="country", values="certified_records")
    index = 100 * df / df.iloc[0]
    t = T[lang]
    fig, ax = plt.subplots(figsize=(10, 4.8))
    fig.subplots_adjust(left=0.06, right=0.84, top=0.80, bottom=0.10)
    ax.axhline(100, color=MUTED, lw=1)
    for country, color in {"Brazil": BLUE, "Argentina": ORANGE, "Chile": AQUA}.items():
        y = index[country]
        ax.plot(y.index, y, color=color, lw=2.2, marker="o", ms=8, mec="white", mew=1.5)
        change = y.iloc[-1] - 100
        ax.text(2022.08, y.iloc[-1] + {"Argentina": 1.5, "Chile": -1.5}.get(country, 0),
                f"{COUNTRIES[lang][country]}  {'+' if change > 0 else ''}{number(change, 1, lang)}%", va="center", fontsize=10.5)
    ax.set_xticks(df.index)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    ax.spines["left"].set_visible(False)
    titles(fig, t["f3"], t["s3"])
    save(fig, lang, "fig3_certification_trend")


def maps(lang: str) -> None:
    cert = load("certification_by_unit").groupby(["country", "unit_code"])["certified_records"].sum()
    t = T[lang]
    fig, axes = plt.subplots(1, 3, figsize=(11, 6.8), gridspec_kw={"width_ratios": [1.9, 1.05, 0.75]})
    fig.subplots_adjust(left=0.02, right=0.98, top=0.83, bottom=0.10, wspace=0.05)
    offset = {"RN": (3.4, 0.9), "PB": (3.4, 0.0), "PE": (4.8, -0.9), "CE": (0, 0), "SE": (3.2, -1.2), "RJ": (3.4, -1.4), "ES": (3.2, 0)}
    for ax, country in zip(axes, ["Brazil", "Argentina", "Chile"]):
        g = gpd.read_file(GEO / f"{country.lower()}.geojson")
        g["v"] = g["unit_code"].map(cert[country]).fillna(0)
        cls = pd.cut(g["v"], BINS, labels=False).astype(int)
        g.plot(ax=ax, color=[SEQUENTIAL[c] for c in cls], edgecolor="#9a9a9a", linewidth=0.4)
        for code, v in cert[country].nlargest(5).items():
            shape = g.loc[g["unit_code"] == code, "geometry"].iloc[0]
            p = shape.representative_point()
            label = f"{code} {number(v, 0, lang, True)}"
            if country == "Chile":
                order = sorted(cert[country].nlargest(5).index, key=lambda c: -g.loc[g["unit_code"] == c, "geometry"].iloc[0].centroid.y)
                xy, ha = (-65.0, -29.0 - 2.3 * order.index(code)), "left"
            elif country == "Brazil" and code in offset:
                xy, ha = (p.x + offset[code][0], p.y + offset[code][1]), "left"
            elif code in ("TM", "NQ"):
                xy, ha = (-74.0, p.y + 1), "right"
            elif code == "SP":
                xy, ha = (-45.0, -28.0), "left"
            else:
                xy, ha = None, "center"
            if xy:
                ax.annotate(label, (p.x, p.y), xytext=xy, ha=ha, va="center", fontsize=9,
                            arrowprops={"arrowstyle": "-", "lw": 0.7, "color": MUTED, "shrinkA": 1, "shrinkB": 0})
            else:
                ax.text(p.x, p.y, label.replace(" ", "\n"), ha="center", va="center", fontsize=9, color="white" if v > 200 else INK)
        ax.set_title(COUNTRIES[lang][country], fontsize=11.5, color=INK)
        ax.set_aspect(1 / np.cos(np.deg2rad(np.mean(ax.get_ylim()))))
        ax.margins(x=0.12)
        ax.set_axis_off()
    axes[0].set_xlim(-74.5, -28.5)
    axes[1].set_xlim(-79, -53)
    axes[2].set_xlim(-77, -58)
    fig.legend(handles=[Patch(facecolor=c, edgecolor="#9a9a9a", lw=0.5, label=l) for c, l in zip(SEQUENTIAL, BIN_LABELS)],
               title=t["leg4"], loc="lower center", ncol=6, frameon=False, fontsize=9.5, title_fontsize=9.5)
    titles(fig, t["f4"], t["s4"])
    save(fig, lang, "fig4_certification_maps")


def main() -> None:
    r = json.loads((RESULTS / "estimates.json").read_text(encoding="utf-8"))
    for lang in LANGS:
        coefficient_plot(r, lang)
        between_within(lang)
        trend(lang)
        maps(lang)


if __name__ == "__main__":
    main()
