"""Shared paths, labels and helpers."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
GEO = ROOT / "data" / "geo"
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"
LANGS = ("pt", "en")

COUNTRIES = {"pt": {"Argentina": "Argentina", "Brazil": "Brasil", "Chile": "Chile"},
             "en": {"Argentina": "Argentina", "Brazil": "Brazil", "Chile": "Chile"}}


def load(name: str) -> pd.DataFrame:
    # "NA" is not a missing value here, so pandas must not convert unit codes
    return pd.read_csv(DATA / f"{name}.csv", keep_default_na=False, na_values=[""])


def stars(p: float) -> str:
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else ""


def number(x: float, digits: int, lang: str, thousands: bool = False) -> str:
    """Format a number with the decimal and thousands marks of the language."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "–"
    text = f"{x:,.{digits}f}" if thousands else f"{x:.{digits}f}"
    if lang == "pt":
        text = text.replace(",", "§").replace(".", ",").replace("§", ".")
    return text.replace("-", "−")


def save_table(df: pd.DataFrame, name: str, lang: str, title: str, note: str) -> None:
    """Write a table as CSV (for reuse) and Markdown (to read on GitHub)."""
    folder = RESULTS / lang
    folder.mkdir(parents=True, exist_ok=True)
    df.to_csv(folder / f"{name}.csv", index=False)
    head = "| " + " | ".join(df.columns) + " |"
    rule = "|" + "|".join([":--"] + ["--:"] * (df.shape[1] - 1)) + "|"
    # Escape asterisks: Markdown would read significance stars as bold
    rows = ["| " + " | ".join(str(v).replace("*", "\\*") for v in r) + " |" for r in df.itertuples(index=False)]
    (folder / f"{name}.md").write_text(f"# {title}\n\n" + "\n".join([head, rule, *rows]) + f"\n\n{note}\n", encoding="utf-8")
