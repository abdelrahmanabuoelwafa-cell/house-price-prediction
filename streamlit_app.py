"""House Price Prediction - Ames Housing (AI Mini Project 2, notebook v8).

Streamlit port of the tested Gradio app. Same model file, same 44 form fields,
same defaults, same output text, same prediction logic (see model_logic.py).
"""

import re
import streamlit as st

import model_logic as M

st.set_page_config(
    page_title="House Price Prediction · Ames Housing",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Force Western/English digits (0-9) and LTR layout even on Arabic OS/browser locales,
# and polish the visual hierarchy without changing any model logic or output text.
st.markdown(
    """
    <style>
        html, body, [data-testid="stAppViewContainer"], .stApp {
            direction: ltr !important;
            unicode-bidi: embed;
            font-variant-numeric: lining-nums tabular-nums;
        }
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2.5rem;
            max-width: 1220px;
        }
        .hero-card {
            background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 100%);
            color: #F8FAFC;
            padding: 1.5rem 1.75rem;
            border-radius: 14px;
            margin-bottom: 1.5rem;
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.12);
        }
        .hero-card h1 {
            margin: 0 0 0.4rem 0;
            font-size: 1.9rem;
            font-weight: 700;
            color: #FFFFFF;
            letter-spacing: -0.02em;
        }
        .hero-card p {
            margin: 0 0 0.9rem 0;
            color: #CBD5E1;
            font-size: 0.98rem;
            line-height: 1.5;
        }
        .badge-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
        }
        .badge {
            background: rgba(255, 255, 255, 0.12);
            border: 1px solid rgba(255, 255, 255, 0.2);
            color: #E2E8F0;
            padding: 0.25rem 0.7rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 500;
        }
        .price-banner {
            background: linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 100%);
            border: 1px solid #BFDBFE;
            border-left: 5px solid #2563EB;
            border-radius: 12px;
            padding: 1.25rem 1.5rem;
            margin-bottom: 1rem;
        }
        .price-label {
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #1D4ED8;
            margin-bottom: 0.25rem;
        }
        .price-value {
            font-size: 2.5rem;
            font-weight: 800;
            color: #0F172A;
            line-height: 1.1;
            font-variant-numeric: lining-nums tabular-nums;
        }
        .price-sub {
            font-size: 0.95rem;
            color: #334155;
            margin-top: 0.35rem;
            font-weight: 500;
        }
        div[data-testid="stExpander"] {
            background-color: #FFFFFF;
            border-radius: 10px;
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


def widget(spec):
    col = spec["col"]
    if spec["widget"] == "cat":
        if col == "Neighborhood":
            return st.text_input(spec["label"], value=spec["value"], help=spec.get("help", ""))
        options = M.VALID[col]
        index = options.index(spec["value"]) if spec["value"] in options else 0
        return st.selectbox(spec["label"], options=options, index=index, help=spec.get("help", ""))
    if spec["widget"] == "slider":
        return st.slider(
            spec["label"],
            min_value=spec["lo"],
            max_value=spec["hi"],
            value=spec["value"],
            step=spec["step"],
        )
    return st.number_input(spec["label"], value=int(round(spec["value"])), step=1, format="%d")


st.markdown(
    """
    <div class="hero-card notranslate" translate="no">
        <h1>🏠 House Price Prediction</h1>
        <p>Ames Housing, 1,460 sales. Gradient Boosting on 79 features, log target,
        5-fold cross-validated MAE about $15,400. Fill in what you know and leave the rest at defaults.</p>
        <div class="badge-row">
            <span class="badge">Gradient Boosting · 400 trees</span>
            <span class="badge">79 Features (44 on form)</span>
            <span class="badge">Test R² 0.89</span>
            <span class="badge">Test MAE ~$15,692</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

left, right = st.columns([4, 5], gap="large")

values = []
with left:
    st.subheader("Property details")
    with st.container(border=True):
        for spec in M.CORE:
            values.append(widget(spec))
    with st.expander("More detail (optional — 30 additional fields)", expanded=False):
        for spec in M.MORE:
            values.append(widget(spec))
    st.button("Estimate the price", type="primary", use_container_width=True)

with right:
    st.subheader("Estimated valuation")
    headline, warn, assumed = M.estimate(*values)

    lines = headline.splitlines()
    price_match = re.match(r"^##\s*(\$[\d,]+)", lines[0]) if lines else None
    if price_match:
        price_str = price_match.group(1)
        sqft_line = lines[1] if len(lines) > 1 else ""
        rest_md = "\n".join(lines[2:]).strip()
        st.markdown(
            f"""
            <div class="price-banner notranslate" translate="no">
                <div class="price-label">Estimated Sale Price</div>
                <div class="price-value">{price_str}</div>
                <div class="price-sub">{sqft_line}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if rest_md:
            with st.container(border=True):
                st.markdown(rest_md)
    else:
        st.markdown(headline)

    if warn:
        st.warning(warn)

    with st.expander("Every field that was left at its default", expanded=True):
        st.markdown(assumed)

st.divider()
st.caption(
    "Living area is the above-grade area; the second-floor box splits it into floors. "
    "Total floor area, house age and the bathroom count are derived, exactly as the notebook "
    "derives them. Unknown or out-of-range values are reported above the result, never guessed at silently."
)
st.markdown(
    "The notebook's SHAP analysis puts **"
    + ", ".join(M.TOP_DRIVERS[:-1])
    + "** and **"
    + M.TOP_DRIVERS[-1]
    + "** at the top. Every one of them is on this form or derived from it."
)
