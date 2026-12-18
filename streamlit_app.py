"""House Price Prediction - Ames Housing (AI Mini Project 2, notebook v8).

Streamlit port of the tested Gradio app. Same model file, same 44 form fields,
same defaults, same prediction logic (see model_logic.py).

Every figure shown on the page is read from model_logic.REPORT, so the screen
and the printed report cannot disagree.
"""

import base64
import os
import re

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

import model_logic as M

st.set_page_config(
    page_title="AmesValue · House Price Prediction",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Force Western/English digits (0-9) and LTR layout even on Arabic OS/browser locales.
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        html, body, [data-testid="stAppViewContainer"], .stApp {
            direction: ltr !important;
            unicode-bidi: embed;
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
            font-variant-numeric: lining-nums tabular-nums;
            background-color: #F4F6FA;
        }
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2.75rem;
            max-width: 1280px;
        }
        header[data-testid="stHeader"] {
            background: transparent;
        }
        .hero-card {
            position: relative;
            overflow: hidden;
            background:
                radial-gradient(circle at 86% 24%, rgba(251, 191, 36, 0.20) 0%, transparent 38%),
                radial-gradient(circle at 75% 75%, rgba(56, 189, 248, 0.22) 0%, transparent 45%),
                linear-gradient(135deg, #070B16 0%, #101D3D 52%, #0F4C81 100%);
            color: #F8FAFC;
            padding: 2rem 2.3rem;
            border-radius: 24px;
            margin-bottom: 1.75rem;
            border: 1px solid rgba(148, 163, 184, 0.24);
            box-shadow: 0 24px 52px rgba(7, 11, 22, 0.24);
        }
        .hero-layout {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 2rem;
            flex-wrap: wrap;
        }
        .hero-copy {
            flex: 1 1 480px;
        }
        .hero-showcase {
            flex: 0 0 auto;
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 0.55rem;
        }
        @keyframes houseGlow {
            0%, 100% {
                box-shadow: 0 0 24px rgba(251, 191, 36, 0.38), 0 0 48px rgba(56, 189, 248, 0.22), 0 14px 32px rgba(7, 11, 22, 0.55);
                border-color: rgba(253, 230, 138, 0.68);
                transform: translateY(0px);
            }
            50% {
                box-shadow: 0 0 38px rgba(251, 191, 36, 0.68), 0 0 64px rgba(56, 189, 248, 0.38), 0 18px 38px rgba(7, 11, 22, 0.62);
                border-color: rgba(253, 224, 71, 0.95);
                transform: translateY(-2px);
            }
        }
        .hero-icon-box {
            width: 184px;
            height: 184px;
            border-radius: 22px;
            overflow: hidden;
            background: #0F172A;
            border: 2.5px solid rgba(253, 230, 138, 0.72);
            display: flex;
            align-items: center;
            justify-content: center;
            animation: houseGlow 3.4s ease-in-out infinite;
        }
        .hero-icon-img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }
        .hero-caption {
            font-size: 0.74rem;
            font-weight: 600;
            color: #E2E8F0;
            background: rgba(15, 23, 42, 0.62);
            border: 1px solid rgba(148, 163, 184, 0.28);
            padding: 0.22rem 0.75rem;
            border-radius: 999px;
            letter-spacing: 0.03em;
        }
        @media (max-width: 760px) {
            .hero-layout {
                flex-direction: column-reverse;
                align-items: flex-start;
                gap: 1.25rem;
            }
            .hero-showcase {
                width: 100%;
            }
            .hero-icon-box {
                width: 148px;
                height: 148px;
            }
        }
        .hero-eyebrow {
            display: inline-block;
            font-size: 0.7rem;
            font-weight: 700;
            letter-spacing: 0.14em;
            text-transform: uppercase;
            color: #7DD3FC;
            background: rgba(125, 211, 252, 0.12);
            border: 1px solid rgba(125, 211, 252, 0.28);
            padding: 0.22rem 0.68rem;
            border-radius: 999px;
            margin-bottom: 0.35rem;
        }
        .hero-card h1 {
            margin: 0;
            font-size: 2.15rem;
            font-weight: 800;
            color: #FFFFFF;
            letter-spacing: -0.03em;
            line-height: 1.12;
        }
        .hero-card p {
            margin: 0 0 1.2rem 0;
            color: #CBD5E1;
            font-size: 0.98rem;
            line-height: 1.6;
            max-width: 780px;
        }
        .badge-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.55rem;
        }
        .badge {
            background: rgba(255, 255, 255, 0.10);
            backdrop-filter: blur(6px);
            border: 1px solid rgba(255, 255, 255, 0.18);
            color: #F8FAFC;
            padding: 0.34rem 0.85rem;
            border-radius: 999px;
            font-size: 0.79rem;
            font-weight: 600;
        }
        .pane-title {
            font-size: 1.15rem;
            font-weight: 800;
            color: #0F172A;
            letter-spacing: -0.015em;
            margin: 0 0 0.25rem 0;
        }
        .pane-sub {
            font-size: 0.83rem;
            color: #64748B;
            margin: 0 0 0.65rem 0;
        }
        .section-tag {
            display: flex;
            align-items: center;
            gap: 0.4rem;
            font-size: 0.73rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            color: #1D4ED8;
            margin: 0.85rem 0 0.45rem 0;
            padding-bottom: 0.35rem;
            border-bottom: 1px solid #E2E8F0;
        }
        .price-banner {
            background:
                radial-gradient(circle at 95% 15%, rgba(37, 99, 235, 0.08) 0%, transparent 50%),
                linear-gradient(135deg, #FFFFFF 0%, #F0F7FF 100%);
            border: 1px solid #BFDBFE;
            border-left: 6px solid #2563EB;
            border-radius: 16px;
            padding: 1.55rem 1.75rem;
            margin-bottom: 1rem;
            box-shadow: 0 10px 28px rgba(37, 99, 235, 0.09);
        }
        .price-top {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin-bottom: 0.45rem;
        }
        .price-label {
            font-size: 0.75rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.11em;
            color: #1D4ED8;
        }
        .band-pill {
            padding: 0.26rem 0.82rem;
            border-radius: 999px;
            font-size: 0.76rem;
            font-weight: 700;
            letter-spacing: 0.01em;
        }
        .band-low { background: #FEF3C7; color: #92400E; border: 1px solid #FDE68A; }
        .band-med { background: #DBEAFE; color: #1E40AF; border: 1px solid #BFDBFE; }
        .band-high { background: #DCFCE7; color: #166534; border: 1px solid #BBF7D0; }
        .price-value {
            font-size: 2.95rem;
            font-weight: 800;
            color: #0B132B;
            line-height: 1.06;
            letter-spacing: -0.03em;
            font-variant-numeric: lining-nums tabular-nums;
        }
        .price-sub {
            font-size: 0.95rem;
            color: #475569;
            margin-top: 0.45rem;
            font-weight: 600;
        }
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 0.8rem;
            margin-bottom: 1rem;
        }
        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-top: 3px solid #CBD5E1;
            border-radius: 14px;
            padding: 0.95rem 1.05rem;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
        }
        .kpi-card.kpi-med {
            border-top-color: #2563EB;
        }
        .kpi-title {
            font-size: 0.7rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #64748B;
            margin-bottom: 0.25rem;
        }
        .kpi-num {
            font-size: 1.28rem;
            font-weight: 800;
            color: #0F172A;
            font-variant-numeric: lining-nums tabular-nums;
        }
        .range-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 1.1rem 1.3rem;
            margin-bottom: 1rem;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
        }
        .range-header {
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            flex-wrap: wrap;
            gap: 0.4rem;
            margin-bottom: 0.25rem;
        }
        .range-track {
            position: relative;
            height: 11px;
            background: #E2E8F0;
            border-radius: 999px;
            margin: 0.8rem 0 0.5rem 0;
        }
        .range-fill {
            position: absolute;
            top: 0;
            left: 0;
            height: 100%;
            background: linear-gradient(90deg, #60A5FA, #2563EB);
            border-radius: 999px;
        }
        .range-dot {
            position: absolute;
            top: -4.5px;
            width: 20px;
            height: 20px;
            background: #1D4ED8;
            border: 3px solid #FFFFFF;
            border-radius: 50%;
            box-shadow: 0 2px 8px rgba(29, 78, 216, 0.45);
            transform: translateX(-50%);
        }
        .range-labels {
            display: flex;
            justify-content: space-between;
            font-size: 0.77rem;
            color: #64748B;
            font-weight: 600;
            font-variant-numeric: lining-nums tabular-nums;
        }
        .driver-box {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 1rem 1.25rem;
            margin-top: 0.5rem;
        }
        .driver-title {
            font-size: 0.82rem;
            font-weight: 700;
            color: #0F172A;
            margin-bottom: 0.5rem;
        }
        .driver-chip {
            display: inline-block;
            background: #F8FAFC;
            border: 1px solid #CBD5E1;
            color: #1E293B;
            padding: 0.26rem 0.72rem;
            border-radius: 999px;
            font-size: 0.77rem;
            font-weight: 600;
            margin: 0.2rem 0.25rem 0.2rem 0;
        }
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #FFFFFF;
            border-radius: 16px;
            border-color: #E2E8F0;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.03);
        }
        div[data-testid="stExpander"] {
            background-color: #FFFFFF;
            border-radius: 14px;
            border: 1px solid #E2E8F0;
        }
        div.stButton > button[kind="secondary"] {
            border-radius: 11px;
            font-weight: 600;
            font-size: 0.82rem;
            border: 1px solid #CBD5E1;
            background-color: #FFFFFF;
            color: #0F172A;
            transition: all 0.18s ease;
        }
        div.stButton > button[kind="secondary"]:hover {
            border-color: #2563EB;
            color: #1D4ED8;
            background-color: #EFF6FF;
            transform: translateY(-1px);
            box-shadow: 0 4px 12px rgba(37, 99, 235, 0.12);
        }
        div.stButton > button[kind="primary"] {
            border-radius: 12px;
            font-weight: 700;
            padding-top: 0.7rem;
            padding-bottom: 0.7rem;
            background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%);
            border: none;
            box-shadow: 0 8px 20px rgba(37, 99, 235, 0.28);
            transition: all 0.18s ease;
        }
        div.stButton > button[kind="primary"]:hover {
            transform: translateY(-1px);
            box-shadow: 0 10px 24px rgba(37, 99, 235, 0.36);
        }
        .driver-chip:hover {
            border-color: #93C5FD;
            background: #EFF6FF;
            color: #1D4ED8;
        }
        input, select, textarea {
            direction: ltr !important;
            font-variant-numeric: lining-nums tabular-nums !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# Numbers must read 1,500 and $182,936 on every device. The CSS above already
# forces left-to-right; this adds a phone summary strip and pins the page
# language, blocks machine translation and forces the browser's number
# formatter to en-US, so no locale can turn the digits Arabic.
st.markdown(
    """
    <style>
        .mobile-price { display: none; }
        @media (max-width: 700px) {
            .mobile-price {
                display: flex; flex-wrap: wrap; align-items: center;
                gap: 0.35rem 0.75rem; background: #FFFFFF; border: 1px solid #BFDBFE;
                border-left: 6px solid #2563EB; border-radius: 14px;
                padding: 0.85rem 1rem; margin-bottom: 0.75rem;
                max-width: 100%; box-sizing: border-box;
            }
            .mp-label { flex: 0 1 auto; font-size: 0.7rem; font-weight: 700;
                        text-transform: uppercase; letter-spacing: 0.08em;
                        color: #1D4ED8; line-height: 1.2; }
            .mp-value { flex: 0 0 auto; font-size: 1.6rem; font-weight: 800;
                        color: #0F172A; font-variant-numeric: lining-nums tabular-nums; }
            .mp-pill { flex: 0 1 auto; max-width: 100%; font-size: 0.66rem;
                       font-weight: 700; padding: 0.22rem 0.55rem; border-radius: 999px;
                       white-space: normal; overflow-wrap: break-word; text-align: center; }
        }
        @media (max-width: 430px) {
            /* the pill gets its own line, so no label can run off the card */
            .mp-pill { flex: 1 1 100%; margin-top: 0.1rem; }
            .mp-label { flex: 1 1 auto; }
            .mp-value { font-size: 1.45rem; }
        }
    </style>
    """,
    unsafe_allow_html=True,
)

DIGITS_JS = """
<script>
(function () {
  try {
    var P = window.parent, d = P.document;
    d.documentElement.setAttribute('lang', 'en');
    d.documentElement.setAttribute('dir', 'ltr');
    d.documentElement.setAttribute('translate', 'no');
    if (!d.querySelector('meta[name="google"][content="notranslate"]')) {
      var m = d.createElement('meta');
      m.setAttribute('name', 'google');
      m.setAttribute('content', 'notranslate');
      (d.head || d.documentElement).appendChild(m);
    }
    if (!P.__latinDigits) {
      P.__latinDigits = true;
      var NF = P.Intl.NumberFormat;
      function EnNF(locales, options) {
        return new NF(locales === undefined ? 'en-US' : locales, options);
      }
      EnNF.prototype = NF.prototype;
      EnNF.supportedLocalesOf = NF.supportedLocalesOf;
      P.Intl.NumberFormat = EnNF;
      var TLS = P.Number.prototype.toLocaleString;
      P.Number.prototype.toLocaleString = function (l, o) {
        return TLS.call(this, l === undefined ? 'en-US' : l, o);
      };
    }
  } catch (e) {}
})();
</script>
"""

try:
    st.iframe(DIGITS_JS, height=0)
except Exception:  # older Streamlit without st.iframe
    components.html(DIGITS_JS, height=0)


@st.cache_data(show_spinner=False)
def _default_effects(values):
    """One sweep per field, cached: the numbers do not change between visitors."""
    return M.field_effects(values)


DEFAULT_VALUES = tuple(f["value"] for f in M.FORM)
EFFECTS = _default_effects(DEFAULT_VALUES)
EFFECT_BY_COL = {d["col"]: d["effect"] for d in EFFECTS}


def _help_for(spec):
    """The field's own help plus what the model actually does with it."""
    base = spec.get("help", "")
    effect = EFFECT_BY_COL.get(spec["col"])
    if effect is None:
        return base
    if effect < 1:
        tail = "At the default house this field moves the estimate by nothing at all."
    elif effect < 1000:
        tail = (f"At the default house this field moves the estimate by about ${effect:,.0f} over its "
                f"whole range, which is inside the model's average error.")
    else:
        tail = f"At the default house this field moves the estimate by up to ${effect:,.0f}."
    return (base + " " + tail).strip()


def _show(v):
    if isinstance(v, str):
        return v
    try:
        f = float(v)
    except (TypeError, ValueError):
        return str(v)
    return f"{f:,.0f}" if abs(f - round(f)) < 1e-9 else f"{f:,.2f}"


def change_note(previous, current, old_price, new_price):
    """One line that says what the last edit did, in dollars."""
    moved = [(M.FORM_COLS[i], previous[i], current[i]) for i in range(len(current))
             if str(previous[i]) != str(current[i])]
    if not moved:
        return ""
    delta = new_price - old_price
    if len(moved) == 1:
        col, old, new = moved[0]
        label = M.LABEL[col]
        if not str(new).strip():
            return (f"**{label}** was left empty, so the dataset's typical value "
                    f"({_show(M.DEFAULTS[col])}) was used. The estimate is ${new_price:,.0f}.")
        if abs(delta) < 1:
            return (f"**{label}** {_show(old)} to {_show(new)}: **no change**. No tree in this model "
                    f"splits on that value for a house like this, so the estimate stays at "
                    f"${new_price:,.0f}.")
        return (f"**{label}** {_show(old)} to {_show(new)}: the estimate moved "
                f"**{'up' if delta > 0 else 'down'} ${abs(delta):,.0f}**.")
    names = ", ".join(M.LABEL[c] for c, _, _ in moved[:4])
    if len(moved) > 4:
        names += f" and {len(moved) - 4} more"
    if abs(delta) < 1:
        return f"**{len(moved)} fields changed** ({names}): **no change** to the estimate."
    return (f"**{len(moved)} fields changed** ({names}): the estimate moved "
            f"**{'up' if delta > 0 else 'down'} ${abs(delta):,.0f}**.")


def widget(spec):
    col = spec["col"]
    key = f"field_{col}"
    help_text = _help_for(spec)
    label = spec["label"]
    if EFFECT_BY_COL.get(col, 1) < 1:
        label += " (no effect on the estimate)"
    if spec["widget"] == "cat":
        if col == "Neighborhood":
            return st.text_input(label, value=spec["value"], help=help_text, key=key)
        options = M.VALID[col]
        index = options.index(spec["value"]) if spec["value"] in options else 0
        return st.selectbox(label, options=options, index=index, help=help_text, key=key)
    if spec["widget"] == "slider":
        options = list(range(spec["lo"], spec["hi"] + 1, spec["step"]))
        index = options.index(spec["value"]) if spec["value"] in options else 0
        return st.selectbox(label, options=options, index=index, help=help_text, key=key)
    return st.text_input(label, value=str(int(round(spec["value"]))), help=help_text, key=key)


def _hero_house_html():
    img_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "hero_house.jpg")
    if os.path.exists(img_path):
        with open(img_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        return f'<img class="hero-icon-img" src="data:image/jpeg;base64,{b64}" alt="Illuminated Ames home"/>'
    return (
        '<svg width="40" height="40" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">'
        '<path d="M4.5 18.5L20 5.5L35.5 18.5" stroke="#7DD3FC" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
        '<path d="M8.5 15.8V32.5C8.5 33.6 9.4 34.5 10.5 34.5H29.5C30.6 34.5 31.5 33.6 31.5 32.5V15.8" stroke="#FFF" stroke-width="2.4" stroke-linecap="round"/>'
        '<rect x="12" y="17.5" width="5" height="4" rx="1.2" fill="#FDE68A"/>'
        '<rect x="23" y="17.5" width="5" height="4" rx="1.2" fill="#FDE68A"/>'
        '</svg>'
    )


st.markdown(
    f"""
    <div class="hero-card notranslate" translate="no">
        <div class="hero-layout">
            <div class="hero-copy">
                <div class="hero-eyebrow">Ames, Iowa · Residential Valuation Engine</div>
                <h1>AmesValue — House Price Prediction</h1>
                <p>Ames Housing, 1,460 sales. Gradient Boosting on {len(M.FEATURES)} features, log target,
                notebook 5-fold cross-validated MAE ${M.REPORT['cv_mae_after']:,}. Fill in what you know and leave the rest at defaults.</p>
                <div class="badge-row">
                    <span class="badge">Gradient Boosting · 400 trees · depth 3</span>
                    <span class="badge">{len(M.FEATURES)} features ({len(M.FORM)} on form)</span>
                    <span class="badge">Notebook test R² {M.REPORT['test_r2']:.2f}</span>
                    <span class="badge">Notebook test MAE ${M.REPORT['test_mae']:,}</span>
                </div>
            </div>
            <div class="hero-showcase">
                <div class="hero-icon-box">{_hero_house_html()}</div>
                <div class="hero-caption">🏡 1,460 Verified Ames Sales</div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

top_slot = st.container()

left, right = st.columns([5, 6], gap="large")

CORE_GROUPS = [
    ("📍 Location & Size", {"Neighborhood", "LotArea", "GrLivArea", "TotalBsmtSF", "YearBuilt"}),
    ("🛁 Rooms & Garage", {"FullBath", "HalfBath", "GarageCars", "Fireplaces"}),
    ("⭐ Quality & Features", {"OverallQual", "OverallCond", "KitchenQual", "ExterQual", "CentralAir"}),
]

PRESETS = {
    "Suburban (CollgCr)": {},
    "Luxury (NridgHt)": {
        "Neighborhood": "NridgHt", "OverallQual": 9, "GrLivArea": 3200, "2ndFlrSF": 1600,
        "YearBuilt": 2005, "YearRemodAdd": 2005, "TotalBsmtSF": 1600, "BsmtFinSF1": 1200,
        "BsmtUnfSF": 400, "FullBath": 3, "HalfBath": 1, "Fireplaces": 2, "GarageCars": 3,
        "GarageArea": 750, "GarageYrBlt": 2005, "LotArea": 18000, "KitchenQual": "Ex",
        "ExterQual": "Ex", "BsmtQual": "Ex", "BsmtExposure": "Gd", "FireplaceQu": "Ex",
        "GarageFinish": "Fin", "MasVnrType": "Stone", "MasVnrArea": 400, "OverallCond": 6,
        "BedroomAbvGr": 4, "TotRmsAbvGrd": 10, "WoodDeckSF": 200, "OpenPorchSF": 60, "MoSold": 5,
    },
    "Starter (OldTown)": {
        "Neighborhood": "OldTown", "OverallQual": 4, "GrLivArea": 950, "2ndFlrSF": 0,
        "HouseStyle": "1Story", "YearBuilt": 1948, "YearRemodAdd": 1975, "TotalBsmtSF": 700,
        "BsmtFinType1": "Unf", "BsmtFinSF1": 0, "BsmtUnfSF": 700, "FullBath": 1, "HalfBath": 0,
        "BsmtFullBath": 0, "BsmtHalfBath": 0, "CentralAir": "N", "Electrical": "FuseF",
        "Fireplaces": 0, "FireplaceQu": "None", "GarageCars": 1, "GarageType": "Detchd",
        "GarageArea": 300, "GarageYrBlt": 1948, "GarageFinish": "Unf", "LotArea": 5000,
        "KitchenQual": "TA", "ExterQual": "TA", "BsmtQual": "Fa", "BsmtExposure": "No",
        "HeatingQC": "TA", "Foundation": "BrkTil", "BedroomAbvGr": 2, "TotRmsAbvGrd": 5,
        "WoodDeckSF": 0, "OpenPorchSF": 30, "MoSold": 4, "YrSold": 2009, "OverallCond": 6,
    },
}


def apply_preset(overrides):
    for spec in M.FORM:
        col = spec["col"]
        val = overrides.get(col, spec["value"])
        if spec["widget"] == "num":
            val = str(int(round(val)))
        st.session_state[f"field_{col}"] = val


values_by_col = {}
with left:
    st.markdown('<div class="pane-title">Property details</div><div class="pane-sub">Load a benchmark home or customise the specs below</div>', unsafe_allow_html=True)
    p_cols = st.columns(3)
    for idx, (label, overrides) in enumerate(PRESETS.items()):
        p_cols[idx].button(
            label,
            key=f"preset_{idx}",
            on_click=apply_preset,
            args=(overrides,),
            use_container_width=True,
        )
    with st.container(border=True):
        for group_title, group_cols in CORE_GROUPS:
            st.markdown(f'<div class="section-tag">{group_title}</div>', unsafe_allow_html=True)
            for spec in M.CORE:
                if spec["col"] in group_cols:
                    values_by_col[spec["col"]] = widget(spec)

    with st.expander("More detail (optional — 30 additional fields)", expanded=False):
        st.caption("Every field in this section reaches the model. How far each one moves the "
                   "estimate is in the table at the bottom of the page.")
        for spec in M.MORE:
            values_by_col[spec["col"]] = widget(spec)

    st.button("Estimate the price", type="primary", use_container_width=True)

values = [values_by_col[spec["col"]] for spec in M.FORM]

previous_values = st.session_state.get("previous_values")
try:
    current_price = M.price(values)
except Exception:
    current_price = None
note = ""
if previous_values and len(previous_values) == len(values) and current_price is not None:
    try:
        note = change_note(previous_values, values, M.price(previous_values), current_price)
    except Exception:
        note = ""
st.session_state["previous_values"] = list(values)

with right:
    st.markdown('<div class="pane-title">Estimated valuation</div><div class="pane-sub">Live model output compared against the 12 closest Ames sales</div>', unsafe_allow_html=True)
    bad_nums = []
    for spec in M.FORM:
        if spec["widget"] == "num":
            raw_v = str(values_by_col[spec["col"]]).strip()
            try:
                float(raw_v)
            except ValueError:
                bad_nums.append(f'**{spec["label"]}** (`{raw_v or "empty"}`)')
    if bad_nums:
        st.error("Please enter a valid number for: " + ", ".join(bad_nums))
    headline, warn, assumed = M.estimate(*values)

    if warn:
        # straight above the price, never below the cards
        st.warning(warn.replace("$", "\\$"))

    lines = headline.splitlines()
    price_match = re.match(r"^##\s*\$([\d,]+)", lines[0]) if lines else None
    if price_match:
        price_num = float(price_match.group(1).replace(",", ""))
        price_str = f"${price_match.group(1)}"
        sqft_line = lines[1] if len(lines) > 1 else ""
        rest_md = "\n".join(lines[2:]).strip()

        comp_match = re.search(
            r"sold for \$([\d,]+) to \$([\d,]+), middle value \$([\d,]+)",
            headline,
        )
        nb = str(values_by_col.get("Neighborhood", "")).strip()
        if nb and nb not in M.VALID["Neighborhood"]:
            band_cls, band_label = "band-low", "Neighbourhood not recognised"
        elif warn:
            band_cls, band_label = "band-low", "Inputs need checking"
        elif comp_match:
            lo_f = float(comp_match.group(1).replace(",", ""))
            hi_f = float(comp_match.group(2).replace(",", ""))
            if price_num < lo_f:
                band_cls, band_label = "band-med", "Below the 12-peer range"
            elif price_num > hi_f:
                band_cls, band_label = "band-low", "Above the 12-peer range"
            else:
                band_cls, band_label = "band-high", "Inside the 12-peer range"
        else:
            band_cls, band_label = "band-med", ""

        with top_slot:
            st.markdown(
                f'<div class="mobile-price notranslate" translate="no">'
                f'<span class="mp-label">Estimated sale price</span>'
                f'<span class="mp-value">{price_str}</span>'
                f'<span class="mp-pill {band_cls}">{band_label}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

        st.markdown(
            f"""
            <div class="price-banner notranslate" translate="no">
                <div class="price-top">
                    <span class="price-label">Estimated Sale Price</span>
                    <span class="band-pill {band_cls}">{band_label}</span>
                </div>
                <div class="price-value">{price_str}</div>
                <div class="price-sub">{sqft_line}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if note:
            # a pair of $ signs would otherwise be read as a maths formula
            st.markdown(note.replace("$", "\\$"))

        # Track recent distinct valuations for side-by-side comparison
        hist = st.session_state.setdefault("val_history", [])
        entry = {
            "Neighbourhood": nb or "Default",
            "Sq Ft": f"{int(float(values_by_col.get('GrLivArea', 1500))):,}" if not bad_nums else "—",
            "Quality": str(values_by_col.get("OverallQual", 6)),
            "Estimate": price_str,
            "Status": band_label or "—",
        }
        if not hist or hist[0] != entry:
            hist.insert(0, entry)
            del hist[4:]

        tab_peers, tab_defaults, tab_effects = st.tabs([
            "📊 Comparable Peers",
            "📋 Assumed Defaults",
            "🎛️ Feature Sensitivity",
        ])

        with tab_peers:
            # Comparable range numbers were parsed above for the pill and the cards
            if comp_match:
                lo_s, hi_s, med_s = comp_match.group(1), comp_match.group(2), comp_match.group(3)
                lo_f = float(lo_s.replace(",", ""))
                hi_f = float(hi_s.replace(",", ""))
                span = max(hi_f - lo_f, 1.0)
                pct = max(0.0, min(100.0, (price_num - lo_f) / span * 100.0))

                st.markdown(
                    f"""
                    <div class="kpi-grid notranslate" translate="no">
                        <div class="kpi-card">
                            <div class="kpi-title">12-Peer Low</div>
                            <div class="kpi-num">${lo_s}</div>
                        </div>
                        <div class="kpi-card kpi-med">
                            <div class="kpi-title">12-Peer Median</div>
                            <div class="kpi-num">${med_s}</div>
                        </div>
                        <div class="kpi-card">
                            <div class="kpi-title">12-Peer High</div>
                            <div class="kpi-num">${hi_s}</div>
                        </div>
                    </div>
                    <div class="range-card notranslate" translate="no">
                        <div class="range-header">
                            <span class="kpi-title">Where This Estimate Sits vs. 12 Closest Sales</span>
                            <span class="kpi-title" style="color:#1D4ED8;">Blue dot = {price_str}</span>
                        </div>
                        <div class="range-track">
                            <div class="range-fill" style="width: {pct:.1f}%;"></div>
                            <div class="range-dot" style="left: {pct:.1f}%;"></div>
                        </div>
                        <div class="range-labels">
                            <span>Low: ${lo_s}</span>
                            <span>Median: ${med_s}</span>
                            <span>High: ${hi_s}</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            if rest_md:
                with st.container(border=True):
                    # a pair of $ signs would otherwise be read as a maths formula
                    st.markdown(rest_md.replace("$", "\\$"))

            if len(hist) > 1:
                with st.expander("Recent comparisons (this session)", expanded=True):
                    st.dataframe(pd.DataFrame(hist), hide_index=True, use_container_width=True)

        with tab_defaults:
            st.markdown(assumed)

        with tab_effects:
            st.markdown(
                "One field at a time, everything else at its default. The top rows are the levers this "
                "model actually uses; a field at the bottom is one it has learned to ignore, so "
                "changing it will leave the price where it is."
            )
            table = pd.DataFrame([
                {"Section": "main" if d["section"] == "core" else "more detail",
                 "Field": d["label"],
                 "Moves the estimate by": f"${d['effect']:,.0f}"}
                for d in EFFECTS
            ])
            st.dataframe(table, hide_index=True, use_container_width=True)
    else:
        st.markdown(headline)
        with st.expander("Every field that was left at its default", expanded=False):
            st.markdown(assumed)

st.divider()
st.caption(
    "Living area is the above-grade area; the second-floor box splits it into floors. "
    "Total floor area, house age and the bathroom count are derived, exactly as the notebook "
    "derives them. Unknown or out-of-range values are reported above the result, never guessed at silently. "
    f"In the notebook run, read as a price band on the same 292 held-out houses, the model is right "
    f"{M.REPORT['band_accuracy']:.1%} of the time (macro-F1 {M.REPORT['macro_f1']:.3f}); "
    "the confusion matrix is in the notebook."
)
chips = " ".join(f'<span class="driver-chip">{d}</span>' for d in M.TOP_DRIVERS)
st.markdown(
    f'<div class="driver-box notranslate" translate="no"><div class="driver-title">Top SHAP value drivers</div>{chips}</div>',
    unsafe_allow_html=True,
)
