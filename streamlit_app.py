"""House Price Prediction - Ames Housing (AI Mini Project 2, notebook v8).

Streamlit port of the tested Gradio app. Same model file, same 44 form fields,
same defaults, same output text, same prediction logic (see model_logic.py).
"""

import re
import streamlit as st
import streamlit.components.v1 as components

import model_logic as M

st.set_page_config(
    page_title="House Price Prediction · Ames Housing",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Force Western/English digits (0-9) and LTR layout even on Arabic OS/browser locales.
st.markdown(
    """
    <style>
        html, body, [data-testid="stAppViewContainer"], .stApp {
            direction: ltr !important;
            unicode-bidi: embed;
            font-variant-numeric: lining-nums tabular-nums;
            background-color: #F1F5F9;
        }
        .block-container {
            padding-top: 1.75rem;
            padding-bottom: 2.5rem;
            max-width: 1260px;
        }
        .hero-card {
            background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 55%, #2563EB 100%);
            color: #F8FAFC;
            padding: 1.75rem 2rem;
            border-radius: 16px;
            margin-bottom: 1.5rem;
            box-shadow: 0 12px 30px rgba(15, 23, 42, 0.14);
        }
        .hero-eyebrow {
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            color: #93C5FD;
            margin-bottom: 0.35rem;
        }
        .hero-card h1 {
            margin: 0 0 0.45rem 0;
            font-size: 2.05rem;
            font-weight: 800;
            color: #FFFFFF;
            letter-spacing: -0.025em;
        }
        .hero-card p {
            margin: 0 0 1rem 0;
            color: #E2E8F0;
            font-size: 0.98rem;
            line-height: 1.55;
            max-width: 820px;
        }
        .badge-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
        }
        .badge {
            background: rgba(255, 255, 255, 0.14);
            border: 1px solid rgba(255, 255, 255, 0.22);
            color: #F8FAFC;
            padding: 0.3rem 0.8rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 600;
        }
        .section-tag {
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.09em;
            color: #2563EB;
            margin: 0.65rem 0 0.35rem 0;
            padding-bottom: 0.25rem;
            border-bottom: 1px solid #E2E8F0;
        }
        .price-banner {
            background: linear-gradient(135deg, #FFFFFF 0%, #EFF6FF 100%);
            border: 1px solid #BFDBFE;
            border-left: 6px solid #2563EB;
            border-radius: 14px;
            padding: 1.4rem 1.6rem;
            margin-bottom: 1rem;
            box-shadow: 0 6px 20px rgba(37, 99, 235, 0.08);
        }
        .price-top {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin-bottom: 0.35rem;
        }
        .price-label {
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.09em;
            color: #1D4ED8;
        }
        .band-pill {
            padding: 0.22rem 0.75rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
        }
        .band-low { background: #FEF3C7; color: #92400E; border: 1px solid #FDE68A; }
        .band-med { background: #DBEAFE; color: #1E40AF; border: 1px solid #BFDBFE; }
        .band-high { background: #DCFCE7; color: #166534; border: 1px solid #BBF7D0; }
        .price-value {
            font-size: 2.75rem;
            font-weight: 800;
            color: #0F172A;
            line-height: 1.08;
            letter-spacing: -0.02em;
            font-variant-numeric: lining-nums tabular-nums;
        }
        .price-sub {
            font-size: 0.96rem;
            color: #475569;
            margin-top: 0.4rem;
            font-weight: 500;
        }
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 0.75rem;
            margin-bottom: 1rem;
        }
        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 0.85rem 1rem;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        }
        .kpi-title {
            font-size: 0.72rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #64748B;
            margin-bottom: 0.2rem;
        }
        .kpi-num {
            font-size: 1.2rem;
            font-weight: 700;
            color: #0F172A;
            font-variant-numeric: lining-nums tabular-nums;
        }
        .range-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 1rem 1.25rem;
            margin-bottom: 1rem;
        }
        .range-header {
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            margin-bottom: 0.25rem;
        }
        .range-track {
            position: relative;
            height: 10px;
            background: #E2E8F0;
            border-radius: 999px;
            margin: 0.75rem 0 0.45rem 0;
        }
        .range-fill {
            position: absolute;
            top: 0;
            left: 0;
            height: 100%;
            background: linear-gradient(90deg, #93C5FD, #2563EB);
            border-radius: 999px;
        }
        .range-dot {
            position: absolute;
            top: -4px;
            width: 18px;
            height: 18px;
            background: #1D4ED8;
            border: 3px solid #FFFFFF;
            border-radius: 50%;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.3);
            transform: translateX(-50%);
        }
        .range-labels {
            display: flex;
            justify-content: space-between;
            font-size: 0.76rem;
            color: #64748B;
            font-weight: 600;
            font-variant-numeric: lining-nums tabular-nums;
        }
        .driver-chip {
            display: inline-block;
            background: #FFFFFF;
            border: 1px solid #CBD5E1;
            color: #334155;
            padding: 0.22rem 0.65rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 500;
            margin: 0.18rem 0.2rem 0.18rem 0;
        }
        div[data-testid="stExpander"] {
            background-color: #FFFFFF;
            border-radius: 12px;
            border: 1px solid #E2E8F0;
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


def widget(spec):
    col = spec["col"]
    key = f"field_{col}"
    if spec["widget"] == "cat":
        if col == "Neighborhood":
            return st.text_input(spec["label"], value=spec["value"], help=spec.get("help", ""), key=key)
        options = M.VALID[col]
        index = options.index(spec["value"]) if spec["value"] in options else 0
        return st.selectbox(spec["label"], options=options, index=index, help=spec.get("help", ""), key=key)
    if spec["widget"] == "slider":
        options = list(range(spec["lo"], spec["hi"] + 1, spec["step"]))
        index = options.index(spec["value"]) if spec["value"] in options else 0
        return st.selectbox(spec["label"], options=options, index=index, key=key)
    return st.text_input(spec["label"], value=str(int(round(spec["value"]))), key=key)


st.markdown(
    """
    <div class="hero-card notranslate" translate="no">
        <div class="hero-eyebrow">AI Mini Project 2 · Ames Housing Valuation</div>
        <h1>🏠 House Price Prediction</h1>
        <p>Ames Housing, 1,460 sales. Gradient Boosting on 82 features, log target,
        5-fold cross-validated MAE about $15,400. Fill in what you know and leave the rest at defaults.</p>
        <div class="badge-row">
            <span class="badge">Gradient Boosting · 400 trees</span>
            <span class="badge">82 features (44 on form)</span>
            <span class="badge">Test R² 0.89</span>
            <span class="badge">Test MAE ~$15,692</span>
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
    st.subheader("Property details")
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
        for spec in M.MORE:
            values_by_col[spec["col"]] = widget(spec)

    st.button("Estimate the price", type="primary", use_container_width=True)

values = [values_by_col[spec["col"]] for spec in M.FORM]

with right:
    st.subheader("Estimated valuation")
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
                    <div class="kpi-card">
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
    else:
        st.markdown(headline)

    with st.expander("Every field that was left at its default", expanded=False):
        st.markdown(assumed)

st.divider()
st.caption(
    "Living area is the above-grade area; the second-floor box splits it into floors. "
    "Total floor area, house age and the bathroom count are derived, exactly as the notebook "
    "derives them. Unknown or out-of-range values are reported above the result, never guessed at silently."
)
chips = " ".join(f'<span class="driver-chip">{d}</span>' for d in M.TOP_DRIVERS)
st.markdown(
    f'<div class="notranslate" translate="no"><strong>Top SHAP value drivers:</strong><br>{chips}</div>',
    unsafe_allow_html=True,
)
