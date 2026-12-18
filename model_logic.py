"""House Price Prediction - Ames Housing (AI Mini Project 2, notebook v8).

Prediction logic lifted unchanged from the tested Gradio app (app.py). The
fitted preprocessor is stored inside the same joblib file as the model, so the
two can never come apart: one file, one predict path.
"""

import os

import joblib
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ART = joblib.load(os.path.join(HERE, "model", "house_price_model.joblib"))

MODEL = ART["model"]
FEATURES = ART["features"]
DEFAULTS = ART["defaults"]
VALID = ART["valid_categories"]
RANGES = ART["ranges"]
REF = ART["reference"]
META = ART["meta"]

# The figures the printed report and the slides quote. The app reads them from here
# so a number on screen can never drift from the number in the documents.
REPORT = {
    "test_mae": 15751,        # held-out MAE, 292 Ames houses
    "test_r2": 0.8884,
    "cv_mae_before": 15529,
    "cv_mae_after": 15428,
    "baseline_mae": 59568,    # median baseline on the same 292 houses
    "band_accuracy": 0.853,
    "macro_f1": 0.843,
    # What the saved model file itself records for its own held-out rows, read from the
    # file so the page quotes the artefact and not a remembered number.
    "artifact_test_mae": round(float(META["test_mae"])),
    "artifact_test_r2": float(META["test_r2"]),
}
TOP_DRIVERS = ["total floor area", "overall quality", "bathroom count", "remodelling year",
               "condition rating", "lot area", "garage capacity", "living area", "house age",
               "fireplace quality", "year built", "finished basement area"]

PRICE = np.asarray(REF["SalePrice"], dtype=float)
PEER_DIMS = ["GrLivArea", "OverallQual", "TotalSF", "YearBuilt"]
PEER_MATRIX = np.column_stack([np.asarray(REF[d], dtype=float) for d in PEER_DIMS])
PEER_MEAN = PEER_MATRIX.mean(axis=0)
PEER_STD = PEER_MATRIX.std(axis=0)

# --------------------------------------------------------------------- the form
CORE = [
    dict(col="Neighborhood", widget="cat", label="Neighbourhood", value="CollgCr",
         help="Ames, Iowa. Type any value: an unknown one falls back to the usual neighbourhood."),
    dict(col="OverallQual", widget="slider", label="Overall material and finish quality",
         lo=1, hi=10, step=1, value=6),
    dict(col="GrLivArea", widget="num", label="Living area above grade (sq ft)", value=1500),
    dict(col="YearBuilt", widget="num", label="Year built", value=1994),
    dict(col="TotalBsmtSF", widget="num", label="Total basement area (sq ft)", value=900),
    dict(col="FullBath", widget="slider", label="Full bathrooms above grade", lo=0, hi=4, step=1, value=2),
    dict(col="HalfBath", widget="slider", label="Half bathrooms above grade", lo=0, hi=3, step=1, value=1),
    dict(col="GarageCars", widget="slider", label="Garage capacity (cars)", lo=0, hi=4, step=1, value=2),
    dict(col="LotArea", widget="num", label="Lot size (sq ft)", value=9600),
    dict(col="KitchenQual", widget="cat", label="Kitchen quality", value="Gd"),
    dict(col="ExterQual", widget="cat", label="Exterior material quality", value="Gd"),
    dict(col="CentralAir", widget="cat", label="Central air conditioning", value="Y"),
    dict(col="Fireplaces", widget="slider", label="Fireplaces", lo=0, hi=4, step=1, value=1),
    dict(col="OverallCond", widget="slider", label="Overall condition rating", lo=1, hi=10, step=1, value=5),
]

MORE = [
    dict(col="2ndFlrSF", widget="num", label="Second floor area, part of the living area (sq ft)", value=600),
    dict(col="YearRemodAdd", widget="num", label="Year of remodelling", value=2005),
    dict(col="HouseStyle", widget="cat", label="House style", value="2Story"),
    dict(col="MSZoning", widget="cat", label="Zoning classification", value="RL"),
    dict(col="BldgType", widget="cat", label="Building type", value="1Fam"),
    dict(col="BsmtQual", widget="cat", label="Basement height quality", value="Gd"),
    dict(col="BsmtExposure", widget="cat", label="Basement walkout or garden level", value="No"),
    dict(col="BsmtFinType1", widget="cat", label="Basement finished area rating", value="GLQ"),
    dict(col="BsmtFinSF1", widget="num", label="Finished basement area, type 1 (sq ft)", value=500),
    dict(col="BsmtUnfSF", widget="num", label="Unfinished basement area (sq ft)", value=400),
    dict(col="BsmtFullBath", widget="slider", label="Basement full bathrooms", lo=0, hi=3, step=1, value=1),
    dict(col="BsmtHalfBath", widget="slider", label="Basement half bathrooms", lo=0, hi=2, step=1, value=0),
    dict(col="GarageType", widget="cat", label="Garage type", value="Attchd"),
    dict(col="GarageFinish", widget="cat", label="Garage interior finish", value="RFn"),
    dict(col="GarageArea", widget="num", label="Garage area (sq ft)", value=480),
    dict(col="GarageYrBlt", widget="num", label="Year the garage was built", value=1994),
    dict(col="FireplaceQu", widget="cat", label="Fireplace quality", value="Gd"),
    dict(col="HeatingQC", widget="cat", label="Heating quality and condition", value="Ex"),
    dict(col="Electrical", widget="cat", label="Electrical system", value="SBrkr"),
    dict(col="MasVnrType", widget="cat", label="Masonry veneer type", value="None"),
    dict(col="MasVnrArea", widget="num", label="Masonry veneer area (sq ft)", value=0),
    dict(col="Foundation", widget="cat", label="Foundation type", value="PConc"),
    dict(col="BedroomAbvGr", widget="slider", label="Bedrooms above grade", lo=0, hi=8, step=1, value=3),
    dict(col="TotRmsAbvGrd", widget="slider", label="Total rooms above grade", lo=2, hi=14, step=1, value=7),
    dict(col="WoodDeckSF", widget="num", label="Wood deck area (sq ft)", value=120),
    dict(col="OpenPorchSF", widget="num", label="Open porch area (sq ft)", value=40),
    dict(col="PoolArea", widget="num", label="Pool area (sq ft)", value=0),
    dict(col="YrSold", widget="num", label="Year sold", value=2010),
    dict(col="MoSold", widget="slider", label="Month sold", lo=1, hi=12, step=1, value=6),
    dict(col="SaleCondition", widget="cat", label="Sale condition", value="Normal"),
]

FORM = CORE + MORE
CORE_COLS = {f["col"] for f in CORE}
FORM_COLS = [f["col"] for f in FORM]
ASKED = set(FORM_COLS) | {"TotalSF", "HouseAge", "TotalBath"}
HELD = [c for c in FEATURES if c not in ASKED]

LABEL = {f["col"]: f["label"] for f in FORM}
for _c in ("TotalSF", "HouseAge", "TotalBath"):
    LABEL.setdefault(_c, _c)
FRIENDLY = {
    "TotalSF": "total floor area (basement + living)",
    "HouseAge": "age at sale",
    "TotalBath": "bathrooms, half baths counted as 0.5",
}


def _blank(v):
    if v is None:
        return True
    if isinstance(v, float) and np.isnan(v):
        return True
    if isinstance(v, str) and not v.strip():
        return True
    return False


def _fmt(v):
    if isinstance(v, str):
        return v
    if v is None:
        return "not specified"
    return f"{v:,.0f}" if abs(v - round(v)) < 1e-9 else f"{v:,.2f}"


def build_row(values):
    """Turn what the person filled in into a complete 79-field row.

    Anything blank, unreadable or unseen falls back to the dataset's typical
    value and is reported, never raised.
    """
    row = {c: DEFAULTS[c] for c in FEATURES}
    held = {c: DEFAULTS[c] for c in HELD}
    notes = []
    for col, v in zip(FORM_COLS, values):
        default = DEFAULTS[col]
        is_cat = isinstance(default, str)
        if _blank(v):
            row[col] = default
            held[col] = default
            if col in ("GrLivArea", "OverallQual"):
                notes.append(f"You left {LABEL[col]} empty, so it was set to the dataset's typical "
                             f"value ({_fmt(default)}).")
            continue
        if is_cat:
            text = str(v).strip()
            if text not in VALID.get(col, []):
                row[col] = default
                held[col] = default
                notes.append(f"\"{text}\" is not a value the model was trained on for {LABEL[col]}, "
                             f"so it used the usual one ({default}).")
            else:
                row[col] = text
            continue
        try:
            f = float(v)
        except (TypeError, ValueError):
            row[col] = default
            held[col] = default
            notes.append(f"{LABEL[col]} was not a number, so it used the typical value ({_fmt(default)}).")
            continue
        if not np.isfinite(f):
            row[col] = default
            held[col] = default
            continue
        lo, hi = RANGES.get(col, [None, None])
        if lo is not None and (f < lo or f > hi):
            notes.append(f"{LABEL[col]} = {f:,.0f} is outside the range in the training data "
                         f"({lo:,.0f} to {hi:,.0f}). The model does not extrapolate, so treat this "
                         f"price as a rough bound, not a measurement.")
        row[col] = f

    living = float(row["GrLivArea"])
    second = float(row["2ndFlrSF"])
    if second > living:
        notes.append("The second floor was larger than the whole living area, so the second floor "
                     "was ignored and the living area was treated as ground floor only.")
        second = 0.0
        row["2ndFlrSF"] = 0.0
    if living < 0:
        living = 0.0
        row["GrLivArea"] = 0.0
    row["1stFlrSF"] = living - second
    row["TotalSF"] = float(row["TotalBsmtSF"]) + living
    row["HouseAge"] = max(0.0, float(row["YrSold"]) - float(row["YearBuilt"]))
    row["TotalBath"] = (float(row["FullBath"]) + 0.5 * float(row["HalfBath"])
                        + float(row["BsmtFullBath"]) + 0.5 * float(row["BsmtHalfBath"]))
    return row, held, notes


def peers(row, k=12):
    q = np.array([row[d] for d in PEER_DIMS], dtype=float)
    z = (PEER_MATRIX - PEER_MEAN) / PEER_STD
    d = np.sqrt(((z - (q - PEER_MEAN) / PEER_STD) ** 2).sum(axis=1))
    idx = np.argsort(d)[:k]
    prices = PRICE[idx]
    return float(prices.min()), float(np.median(prices)), float(prices.max())


def price(values):
    """The estimate for one set of form values, without the reporting around it."""
    row, _held, _notes = build_row(values)
    frame = pd.DataFrame([{c: row[c] for c in FEATURES}])
    return float(MODEL.predict(frame)[0])


def field_effects(values):
    """How far the estimate moves when one field sweeps its whole allowed range.

    Every other field stays at the values passed in, so the answer is the one a
    visitor is really asking for: does touching this single field change anything?
    """
    values = list(values)
    out = []
    for i, spec in enumerate(FORM):
        col = spec["col"]
        if spec["widget"] == "cat":
            candidates = VALID.get(col, [])
        else:
            lo, hi = RANGES.get(col, [None, None])
            if lo is None:
                continue
            candidates = sorted({float(lo), (lo + hi) / 2.0, float(hi), float(spec["value"])})
        prices = []
        for candidate in candidates:
            trial = list(values)
            trial[i] = candidate
            try:
                prices.append(price(trial))
            except Exception:
                continue
        if not prices:
            continue
        out.append({"col": col, "label": spec["label"],
                    "section": "core" if col in CORE_COLS else "more",
                    "effect": max(prices) - min(prices),
                    "low": min(prices), "high": max(prices), "n_tried": len(prices)})
    out.sort(key=lambda d: d["effect"], reverse=True)
    return out


def estimate(*values):
    try:
        row, held, notes = build_row(values)
        value = price(values)
    except Exception as exc:  # never show a stack trace to a visitor
        return (f"### Could not estimate\n\nThat input could not be read ({type(exc).__name__}). "
                f"Check the numbers and try again.", "", "")

    living = float(row["GrLivArea"]) or 1.0
    per_sqft = value / living
    lo, med, hi = peers(row)

    if value < lo:
        verdict = f"below every comparable sale in the data (lowest ${lo:,.0f})"
    elif value > hi:
        verdict = f"above every comparable sale in the data (highest ${hi:,.0f})"
    else:
        verdict = f"inside that range, {abs(value / med - 1) * 100:,.0f}% " + ("above" if value >= med else "below") + " the middle"

    headline = (
        f"## ${value:,.0f}\n"
        f"about ${per_sqft:,.0f} per sq ft of living area\n\n"
        f"**Sanity check.** The 12 closest houses in the training data (living area, quality, total "
        f"floor area, age) sold for ${lo:,.0f} to ${hi:,.0f}, middle value ${med:,.0f}. "
        f"This estimate is {verdict}.\n\n"
        f"*The notebook in the report scored ${REPORT['test_mae']:,.0f} MAE "
        f"(R² {REPORT['test_r2']:.2f}) on its 292 held-out houses.*\n\n"
        f"*This page runs the saved model file from that project; the file records "
        f"${REPORT['artifact_test_mae']:,.0f} MAE (R² {REPORT['artifact_test_r2']:.2f}) "
        f"on the held-out houses of its own build.*"
    )

    if notes:
        warn = "**Read this before you quote the number**\n\n" + "\n".join(f"- {n}" for n in notes)
    else:
        warn = ""

    rows_html = []
    items = list(held.items())
    for i in range(0, len(items), 2):
        pair = items[i:i + 2]
        cells = []
        for col, val in pair:
            cells += [FRIENDLY.get(col, LABEL.get(col, col)), _fmt(val)]
        while len(cells) < 4:
            cells += ["", ""]
        rows_html.append("| " + " | ".join(cells) + " |")
    table = ("| field | value used | field | value used |\n|---|---|---|---|\n" + "\n".join(rows_html))
    assumed = (
        f"**{len(items)} of the {len(FEATURES)} fields the model reads were not set on the form.** "
        f"They use the dataset's typical value, listed here so nothing is hidden:\n\n{table}"
    )
    return headline, warn, assumed
