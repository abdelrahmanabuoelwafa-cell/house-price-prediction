"""AmesValue — House Price Prediction (Ames Housing).

Streamlit port of the tested Gradio app. Same model file, same 44 form fields,
same defaults, same prediction logic (see model_logic.py).

Every figure shown on the page is read from model_logic.REPORT, so the screen
and the printed report cannot disagree.
"""

import base64
import html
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
        @import url('https://fonts.googleapis.com/css2?family=Archivo:wght@400;500;600;700&display=swap');

        html, body, [data-testid="stAppViewContainer"], .stApp {
            direction: ltr !important;
            unicode-bidi: embed;
            font-family: 'Archivo', -apple-system, BlinkMacSystemFont, sans-serif;
            font-variant-numeric: tabular-nums lining-nums;
            background-color: #F4F6F9;
            color: #111A17;
        }
        .block-container {
            padding-top: 0.75rem;
            padding-bottom: 2.5rem;
            max-width: 1320px;
        }
        /* Make the embedded WebGL2 hero iframe full-bleed rounded card */
        iframe[title="streamlit_components_v1.html_v1.html"],
        iframe[title="st.iframe"],
        div[data-testid="stHtml"] iframe {
            width: 100% !important;
            border-radius: 20px;
            box-shadow: 0 20px 44px rgba(11, 20, 38, 0.22);
            border: 1px solid #1E293B;
        }
        /* Hide Streamlit chrome for clean public/LinkedIn demo */
        #MainMenu, footer, [data-testid="stToolbar"] {
            visibility: hidden;
            height: 0;
        }
        header[data-testid="stHeader"] {
            background: transparent;
            height: 0.5rem;
        }
        /* Accessible keyboard focus */
        *:focus-visible {
            outline: 2px solid #2563EB !important;
            outline-offset: 2px !important;
        }
        /* Sticky right result column on desktop so price stays visible while scrolling form */
        @media (min-width: 769px) {
            div[data-testid="stHorizontalBlock"]:has(.sticky-sentinel) > div[data-testid="stColumn"]:nth-of-type(2) {
                position: sticky;
                top: 1rem;
                align-self: flex-start;
                max-height: calc(100vh - 2rem);
                overflow-y: auto;
            }
        }
        /* Hero: Technical 2x2 spec grid + large glowing architectural house */
        .hero-card {
            position: relative;
            overflow: hidden;
            background:
                radial-gradient(circle at 86% 24%, rgba(251, 191, 36, 0.20) 0%, transparent 38%),
                radial-gradient(circle at 75% 75%, rgba(56, 189, 248, 0.22) 0%, transparent 45%),
                linear-gradient(135deg, #070B16 0%, #101D3D 52%, #0F4C81 100%);
            color: #F8FAFC;
            padding: 1.75rem 2rem;
            border-radius: 20px;
            margin-bottom: 1.5rem;
            border: 1px solid rgba(148, 163, 184, 0.24);
            box-shadow: 0 20px 44px rgba(7, 11, 22, 0.22);
        }
        .hero-layout {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 2rem;
            flex-wrap: wrap;
        }
        .hero-copy {
            flex: 1 1 520px;
            min-width: 0;
        }
        .hero-card h1 {
            margin: 0 0 0.4rem 0;
            font-size: 2.1rem;
            font-weight: 700;
            color: #FFFFFF;
            letter-spacing: -0.025em;
            line-height: 1.12;
        }
        .hero-sub {
            margin: 0 0 1.1rem 0;
            color: #CBD5E1;
            font-size: 0.94rem;
            line-height: 1.55;
            max-width: 680px;
        }
        /* 2x2 hairline technical title block */
        .spec-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            border: 1px solid rgba(148, 163, 184, 0.28);
            border-radius: 12px;
            background: rgba(15, 23, 42, 0.45);
            overflow: hidden;
        }
        .spec-cell {
            padding: 0.65rem 0.9rem;
            border-right: 1px solid rgba(148, 163, 184, 0.22);
            border-bottom: 1px solid rgba(148, 163, 184, 0.22);
        }
        .spec-cell:nth-child(2n) { border-right: none; }
        .spec-cell:nth-child(n+3) { border-bottom: none; }
        .spec-k {
            font-size: 0.72rem;
            font-weight: 500;
            color: #93C5FD;
            margin-bottom: 0.15rem;
        }
        .spec-v {
            font-size: 0.92rem;
            font-weight: 600;
            color: #FFFFFF;
            font-variant-numeric: tabular-nums lining-nums;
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
                box-shadow: 0 14px 36px rgba(7, 11, 22, 0.55), 0 0 28px rgba(251, 191, 36, 0.18);
                border-color: rgba(255, 255, 255, 0.24);
            }
            50% {
                box-shadow: 0 18px 42px rgba(7, 11, 22, 0.65), 0 0 42px rgba(251, 191, 36, 0.32);
                border-color: rgba(253, 230, 138, 0.45);
            }
        }
        @media (prefers-reduced-motion: reduce) {
            .hero-icon-box { animation: none !important; }
            .hero-icon-img { transition: none !important; }
        }
        .hero-icon-box {
            width: 300px;
            height: 195px;
            border-radius: 16px;
            overflow: hidden;
            background: #0B132B;
            border: 1px solid rgba(255, 255, 255, 0.24);
            display: flex;
            align-items: center;
            justify-content: center;
            animation: houseGlow 4s ease-in-out infinite;
        }
        .hero-icon-img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            object-position: center;
            display: block;
            transition: transform 0.4s ease;
        }
        .hero-icon-box:hover .hero-icon-img {
            transform: scale(1.03);
        }
        .hero-caption {
            font-size: 0.78rem;
            font-weight: 500;
            color: #CBD5E1;
            letter-spacing: 0.02em;
            text-align: center;
        }
        /* Section headers with 1px hairline rules */
        .pane-title {
            font-size: 1.15rem;
            font-weight: 700;
            color: #111A17;
            letter-spacing: -0.015em;
            margin: 0 0 0.2rem 0;
        }
        .pane-sub {
            font-size: 0.84rem;
            color: #52605B;
            margin: 0 0 0.75rem 0;
        }
        .section-rule {
            font-size: 0.84rem;
            font-weight: 700;
            color: #14503F;
            margin: 1.25rem 0 0.5rem 0;
            padding-bottom: 0.35rem;
            border-bottom: 1px solid #D7DBD3;
        }
        .section-rule:first-of-type {
            margin-top: 0.35rem;
        }
        /* Price readout block */
        .price-banner {
            background: #FFFFFF;
            border: 1px solid #D7DBD3;
            border-left: 5px solid #14503F;
            border-radius: 12px;
            padding: 1.25rem 1.45rem;
            margin-bottom: 0.85rem;
        }
        .price-top {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin-bottom: 0.3rem;
        }
        .price-label {
            font-size: 0.82rem;
            font-weight: 600;
            color: #52605B;
        }
        .band-pill {
            display: inline-block;
            width: fit-content;
            padding: 0.22rem 0.7rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 600;
        }
        .band-low { background: #FDF2ED; color: #9A411E; border: 1px solid #E9B9A6; }
        .band-med { background: #EFF6FF; color: #1E40AF; border: 1px solid #BFDBFE; }
        .band-high { background: #E9F3EF; color: #14503F; border: 1px solid #B7D6CB; }
        .price-value {
            font-size: 3.1rem;
            font-weight: 700;
            color: #111A17;
            line-height: 1.05;
            letter-spacing: -0.03em;
            font-variant-numeric: tabular-nums lining-nums;
        }
        .price-sub {
            font-size: 0.94rem;
            color: #3D4A45;
            margin-top: 0.35rem;
            font-weight: 500;
        }
        .mae-line {
            font-size: 0.82rem;
            color: #52605B;
            margin-top: 0.55rem;
            padding-top: 0.5rem;
            border-top: 1px solid #E6E9E3;
            font-variant-numeric: tabular-nums lining-nums;
        }
        /* Comparable peers single range bar */
        .range-card {
            background: #FFFFFF;
            border: 1px solid #D7DBD3;
            border-radius: 12px;
            padding: 1rem 1.2rem;
            margin-bottom: 0.85rem;
        }
        .range-header {
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            flex-wrap: wrap;
            gap: 0.4rem;
            font-size: 0.82rem;
            font-weight: 600;
            color: #3D4A45;
        }
        .range-track {
            position: relative;
            height: 10px;
            background: #E2E6DF;
            border-radius: 999px;
            margin: 0.85rem 0 0.55rem 0;
        }
        .range-fill {
            position: absolute;
            top: 0;
            left: 0;
            height: 100%;
            background: #14503F;
            border-radius: 999px;
        }
        .range-dot {
            position: absolute;
            top: -5px;
            width: 20px;
            height: 20px;
            background: #14503F;
            border: 3px solid #FFFFFF;
            border-radius: 50%;
            box-shadow: 0 2px 6px rgba(17, 26, 23, 0.35);
            transform: translateX(-50%);
        }
        .range-labels {
            display: flex;
            justify-content: space-between;
            font-size: 0.82rem;
            color: #111A17;
            font-weight: 600;
            font-variant-numeric: tabular-nums lining-nums;
        }
        .range-labels span small {
            color: #52605B;
            font-weight: 500;
        }
        /* Clean hairline tables & sensitivity bars */
        .clean-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 0.84rem;
            background: #FFFFFF;
            border: 1px solid #D7DBD3;
            border-radius: 10px;
            overflow: hidden;
        }
        .clean-table th, .clean-table td {
            padding: 0.48rem 0.7rem;
            border-bottom: 1px solid #E6E9E3;
            text-align: left;
            color: #111A17;
        }
        .clean-table th {
            font-weight: 600;
            color: #52605B;
            background: #F8F9F7;
        }
        .clean-table td.num, .clean-table th.num {
            text-align: right;
            font-variant-numeric: tabular-nums lining-nums;
            font-weight: 600;
        }
        .sens-row {
            padding: 0.45rem 0;
            border-bottom: 1px solid #E6E9E3;
        }
        .sens-row:last-child { border-bottom: none; }
        .sens-top {
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            gap: 0.5rem;
            font-size: 0.84rem;
            margin-bottom: 0.25rem;
        }
        .sens-label { color: #111A17; font-weight: 500; }
        .sens-suffix { color: #64748B; font-size: 0.78rem; font-weight: 400; }
        .sens-val { color: #14503F; font-weight: 700; font-variant-numeric: tabular-nums lining-nums; white-space: nowrap; }
        .sens-track {
            height: 6px;
            background: #E6E9E3;
            border-radius: 999px;
            overflow: hidden;
        }
        .sens-bar {
            height: 100%;
            background: #14503F;
            border-radius: 999px;
        }
        /* Tabs styling */
        button[data-baseweb="tab"] {
            font-size: 0.88rem !important;
            font-weight: 600 !important;
            color: #52605B !important;
        }
        button[data-baseweb="tab"][aria-selected="true"] {
            color: #14503F !important;
        }
        div[data-baseweb="tab-highlight"] {
            background-color: #14503F !important;
            height: 2px !important;
        }
        .driver-box {
            background: #FFFFFF;
            border: 1px solid #D7DBD3;
            border-radius: 12px;
            padding: 0.9rem 1.15rem;
            margin-top: 0.5rem;
        }
        .driver-title {
            font-size: 0.84rem;
            font-weight: 700;
            color: #111A17;
            margin-bottom: 0.45rem;
        }
        .driver-chip {
            display: inline-block;
            background: #F4F6F9;
            border: 1px solid #D7DBD3;
            color: #111A17;
            padding: 0.22rem 0.65rem;
            border-radius: 999px;
            font-size: 0.81rem;
            font-weight: 500;
            margin: 0.18rem 0.22rem 0.18rem 0;
        }
        div.stButton > button[kind="secondary"] {
            border-radius: 8px;
            font-weight: 600;
            font-size: 0.82rem;
            min-height: 40px;
            border: 1px solid #D7DBD3;
            background-color: #FFFFFF;
            color: #111A17;
            white-space: nowrap;
        }
        div.stButton > button[kind="secondary"]:hover {
            border-color: #14503F;
            color: #14503F;
            background-color: #E9F3EF;
        }
        div.stButton > button[kind="primary"] {
            min-height: 48px;
            border-radius: 10px;
            font-weight: 700;
            font-size: 0.94rem;
            background-color: #14503F;
            border: none;
            color: #FFFFFF;
        }
        div.stButton > button[kind="primary"]:hover {
            background-color: #0E3B2E;
        }
        input, select, textarea {
            direction: ltr !important;
            font-variant-numeric: tabular-nums lining-nums !important;
        }
        @media (max-width: 768px) {
            .hero-card { padding: 1.25rem 1.15rem; }
            .hero-layout { flex-direction: column-reverse; align-items: flex-start; gap: 1rem; }
            .hero-showcase { width: 100%; }
            .hero-icon-box { width: 100%; max-width: 340px; height: 190px; }
            .spec-grid { grid-template-columns: 1fr; }
            .spec-cell { border-right: none; }
            .spec-cell:nth-child(n+3) { border-bottom: 1px solid rgba(148, 163, 184, 0.22); }
            .spec-cell:last-child { border-bottom: none; }
            .price-value { font-size: 2.35rem; }
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# Mobile summary strip + force Latin digits on Arabic OS/browser locales.
st.markdown(
    """
    <style>
        .mobile-price { display: none; }
        @media (max-width: 768px) {
            .mobile-price {
                display: flex; flex-wrap: wrap; align-items: center;
                justify-content: space-between;
                gap: 0.4rem 0.75rem; background: #FFFFFF; border: 1px solid #D7DBD3;
                border-left: 5px solid #14503F; border-radius: 12px;
                padding: 0.85rem 1rem; margin-bottom: 0.75rem;
                max-width: 100%; box-sizing: border-box;
            }
            .mp-label { font-size: 0.81rem; font-weight: 600; color: #52605B; }
            .mp-value { font-size: 1.75rem; font-weight: 700; color: #111A17;
                        font-variant-numeric: tabular-nums lining-nums; }
            .mp-pill { display: inline-block; width: fit-content; font-size: 0.78rem;
                       font-weight: 600; padding: 0.2rem 0.6rem; border-radius: 999px; }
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
except Exception:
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
        tail = (
            f"At the default house this field moves the estimate by about ${effect:,.0f} over its "
            f"whole range, which is inside the model's average error."
        )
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
    moved = [
        (M.FORM_COLS[i], previous[i], current[i])
        for i in range(len(current))
        if str(previous[i]) != str(current[i])
    ]
    if not moved:
        return ""
    delta = new_price - old_price
    if len(moved) == 1:
        col, old, new = moved[0]
        label = M.LABEL[col]
        if not str(new).strip():
            return (
                f"**{label}** was left empty, so the dataset's typical value "
                f"({_show(M.DEFAULTS[col])}) was used. The estimate is ${new_price:,.0f}."
            )
        if abs(delta) < 1:
            return (
                f"**{label}** {_show(old)} to {_show(new)}: **no change**. No tree in this model "
                f"splits on that value for a house like this, so the estimate stays at "
                f"${new_price:,.0f}."
            )
        return (
            f"**{label}** {_show(old)} to {_show(new)}: the estimate moved "
            f"**{'up' if delta > 0 else 'down'} ${abs(delta):,.0f}**."
        )
    names = ", ".join(M.LABEL[c] for c, _, _ in moved[:4])
    if len(moved) > 4:
        names += f" and {len(moved) - 4} more"
    if abs(delta) < 1:
        return f"**{len(moved)} fields changed** ({names}): **no change** to the estimate."
    return (
        f"**{len(moved)} fields changed** ({names}): the estimate moved "
        f"**{'up' if delta > 0 else 'down'} ${abs(delta):,.0f}**."
    )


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


LUMEN_HERO_HTML = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{{
  --u:min(calc(100vw/1400),calc(100vh/520));
  --k:1;--k2:1;--dip:0;
  --ink:color-mix(in srgb,#14202f calc((1 - var(--k))*100%),#fff);
  --nav:color-mix(in srgb,#1b2736 calc((1 - var(--k))*100%),#eef1f6);
  --soft:color-mix(in srgb,#1b2736 calc((1 - var(--k))*100%),#dfe5ee);
}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{height:100%;background:#0b1426}}
body{{font-family:"Instrument Sans",system-ui,sans-serif;-webkit-font-smoothing:antialiased;overflow:hidden}}
button{{font:inherit;color:inherit;background:none;border:0;cursor:pointer}}
.hero{{position:relative;height:100vh;min-height:440px;overflow:hidden;isolation:isolate;background:#0b1426}}
.layer,.layer img{{position:absolute;inset:0;width:100%;height:100%}}
.layer img{{display:block;object-fit:cover;object-position:50% 62%}}
.sky img{{filter:blur(calc(7*var(--u)));transform:scale(1.05)}}
#skyN{{opacity:var(--k)}}
.home{{will-change:transform;transform:translate3d(0,var(--sink,0px),0)}}
.home .set{{position:absolute;inset:0;visibility:hidden}}
.home .set.is-on{{visibility:visible}}
.ground{{-webkit-mask-image:linear-gradient(transparent 54%,#000 64%);mask-image:linear-gradient(transparent 54%,#000 64%)}}
.tilt{{position:absolute;inset:0;pointer-events:none;-webkit-backdrop-filter:blur(calc(9*var(--u)));backdrop-filter:blur(calc(9*var(--u)));-webkit-mask-image:linear-gradient(transparent 70%,#000 92%);mask-image:linear-gradient(transparent 70%,#000 92%)}}
#fog{{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}}
.ui{{position:absolute;inset:0;z-index:2;display:flex;flex-direction:column;align-items:center;pointer-events:none}}
.ui button{{pointer-events:auto}}
.bar{{width:100%;display:flex;align-items:center;justify-content:space-between;padding:calc(18*var(--u)) calc(32*var(--u)) 0;color:var(--nav)}}
.logo{{display:flex;align-items:center;gap:calc(9*var(--u));font-size:calc(22*var(--u));font-weight:500;letter-spacing:-.025em;color:var(--ink)}}
.logo svg{{width:calc(32*var(--u));height:calc(32*var(--u));flex:none}}
.stats{{display:flex;gap:calc(24*var(--u));font-size:calc(14*var(--u));font-weight:500;opacity:calc(1 - var(--dip)*.82)}}
.pill-tag{{display:inline-flex;align-items:center;height:calc(36*var(--u));padding:0 calc(18*var(--u));border-radius:99px;font-size:calc(13.5*var(--u));font-weight:500;
  background:color-mix(in srgb,#0d1117 calc((1 - var(--k))*100%),#fff);color:color-mix(in srgb,#fff calc((1 - var(--k))*100%),#0d1117);opacity:calc(1 - var(--dip)*.62)}}
h1{{margin-top:calc(10*var(--u));text-align:center;font-size:calc(44*var(--u));line-height:1.08;font-weight:600;letter-spacing:-.022em;color:#ffffff;
  text-shadow:0 2px 14px rgba(11,20,38,.78),0 0 18px color-mix(in srgb,#22d3ee calc(var(--k)*100%),#38bdf8),0 0 38px color-mix(in srgb,#3b82f6 calc(var(--k)*100%),#0284c7)}}
h1 span{{display:block}}
h1 .l1,h1 .y{{opacity:calc(1 - var(--dip)*.8)}}
h1 i{{font-style:normal;color:color-mix(in srgb,#bae6fd calc((1 - var(--k2))*100%),#7dd3fc);
  text-shadow:0 2px 14px rgba(11,20,38,.82),0 0 16px rgba(56,189,248,.9),0 0 34px rgba(14,165,233,.7)}}
h1 .y{{display:inline}}
.dock{{margin-top:auto;padding-bottom:calc(24*var(--u));display:flex;flex-direction:column;align-items:center}}
.toggle{{position:relative;display:grid;grid-template-columns:1fr 1fr;width:calc(460*var(--u));height:calc(74*var(--u));padding:calc(2*var(--u));border-radius:calc(14*var(--u));overflow:hidden;
  background:rgba(120,132,140,.34);border:1px solid rgba(255,255,255,.2);-webkit-backdrop-filter:blur(calc(14*var(--u)));backdrop-filter:blur(calc(14*var(--u)))}}
.toggle button{{position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:calc(2*var(--u));border-radius:calc(12*var(--u));color:#fff;overflow:hidden}}
.toggle button:before{{content:"";position:absolute;inset:0;border-radius:inherit;background:linear-gradient(160deg,#f7f8dc,#e2ee9f 90%);box-shadow:inset 0 0 calc(16*var(--u)) rgba(255,255,255,.65);opacity:var(--on)}}
.toggle b,.toggle small{{position:relative;color:color-mix(in srgb,#1c2316 calc(var(--on)*100%),#fff)}}
.toggle b{{font-size:calc(19*var(--u));font-weight:500;letter-spacing:-.012em}}
.toggle small{{font-size:calc(13*var(--u));opacity:.78}}
.toggle button:focus-visible{{outline:2px solid #fff;outline-offset:-4px}}
#bm{{--on:calc(1 - var(--k))}}#bn{{--on:var(--k)}}
.cap{{margin-top:calc(14*var(--u));text-align:center;font-size:calc(14.5*var(--u));line-height:1.35;color:var(--soft);padding:0 16px}}
@media (max-width:820px){{
  :root{{--u:1px}}
  .bar{{padding:14px 16px 0}}
  .logo{{font-size:19px}}.logo svg{{width:28px;height:28px}}
  .stats{{display:none}}
  .pill-tag{{height:34px;padding:0 14px;font-size:12.5px}}
  h1{{margin-top:24px;padding:0 16px;font-size:clamp(30px,8.5vw,44px)}}
  .layer img,.home .cut{{object-position:72% 62%!important}}
  .dock{{width:100%;padding:0 16px 18px}}
  .toggle{{width:100%;max-width:400px;height:66px}}
  .toggle b{{font-size:17px}}.toggle small{{font-size:12px}}
  .cap{{font-size:13px;max-width:360px}}
  .cap br{{display:none}}
}}
</style>
</head>
<body>
<main class="hero">
  <div class="layer sky">
    <img id="skyM" alt="" src="https://images.higgs.ai/?default=1&amp;output=webp&amp;url=https%3A%2F%2Fd8j0ntlcm91z4.cloudfront.net%2Fuser_38xzZboKViGWJOttwIXH07lWA1P%2Fhf_20261102_040343_a73684b4-3f71-4613-a843-c8be80fb1211.png&amp;w=1600&amp;q=80">
    <img id="skyN" alt="" src="https://images.higgs.ai/?default=1&amp;output=webp&amp;url=https%3A%2F%2Fd8j0ntlcm91z4.cloudfront.net%2Fuser_38xzZboKViGWJOttwIXH07lWA1P%2Fhf_20261102_040308_f31964ab-ed8e-4ea4-90eb-3226c0859936.png&amp;w=1600&amp;q=80">
  </div>
  <div class="layer home">
    <div class="set" id="setM">
      <div class="layer ground"><img alt="" src="https://images.higgs.ai/?default=1&amp;output=webp&amp;url=https%3A%2F%2Fd8j0ntlcm91z4.cloudfront.net%2Fuser_38xzZboKViGWJOttwIXH07lWA1P%2Fhf_20261102_040259_1be34093-835e-4de4-b3a8-f875e6a74591.png&amp;w=2560&amp;q=85"></div>
      <img class="cut" alt="Ames residential home in soft morning light" src="https://images.higgs.ai/?default=1&amp;output=webp&amp;url=https%3A%2F%2Fd8j0ntlcm91z4.cloudfront.net%2Fuser_38xzZboKViGWJOttwIXH07lWA1P%2Fhf_20261102_040416_e3b05fa4-cc80-4a43-afde-8a0a053933e9.png&amp;w=2560&amp;q=85" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 62%">
    </div>
    <div class="set is-on" id="setN">
      <div class="layer ground"><img alt="" src="https://images.higgs.ai/?default=1&amp;output=webp&amp;url=https%3A%2F%2Fd8j0ntlcm91z4.cloudfront.net%2Fuser_38xzZboKViGWJOttwIXH07lWA1P%2Fhf_20261102_040211_c8fd4865-285e-4c1f-8a37-4bfe0771357b.png&amp;w=2560&amp;q=85"></div>
      <img class="cut" alt="Ames residential home at dusk with warm amber windows" src="https://images.higgs.ai/?default=1&amp;output=webp&amp;url=https%3A%2F%2Fd8j0ntlcm91z4.cloudfront.net%2Fuser_38xzZboKViGWJOttwIXH07lWA1P%2Fhf_20261102_040415_2ab95096-8c39-449f-b36c-17c2813815a4.png&amp;w=2560&amp;q=85" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 62%">
    </div>
  </div>
  <div class="tilt"></div>
  <canvas id="fog" aria-hidden="true"></canvas>
  <div class="ui">
    <header class="bar">
      <div class="logo">
        <svg viewBox="0 0 40 40" aria-hidden="true"><g fill="color-mix(in srgb,#6d8f2a calc((1 - var(--k))*100%),#d8ee8e)"><circle cx="20" cy="20" r="0"/><path id="ray" d="M18.3 3.5h3.4l.9 8.4h-5.2Z"/><use href="#ray" transform="rotate(30 20 20)"/><use href="#ray" transform="rotate(60 20 20)"/><use href="#ray" transform="rotate(90 20 20)"/><use href="#ray" transform="rotate(120 20 20)"/><use href="#ray" transform="rotate(150 20 20)"/><use href="#ray" transform="rotate(180 20 20)"/><use href="#ray" transform="rotate(210 20 20)"/><use href="#ray" transform="rotate(240 20 20)"/><use href="#ray" transform="rotate(270 20 20)"/><use href="#ray" transform="rotate(300 20 20)"/><use href="#ray" transform="rotate(330 20 20)"/></g></svg>
        AmesValue
      </div>
      <div class="stats">
        <span>Ames Housing · 1,460 sales</span>
        <span>Gradient Boosting · 400 trees</span>
        <span>Holdout R² {M.REPORT['test_r2']:.2f}</span>
      </div>
      <div class="pill-tag">CV MAE ${M.REPORT['cv_mae_after']:,}</div>
    </header>
    <h1><span class="l1">AmesValue</span><span><i>House Price</i> <span class="y">Prediction</span></span></h1>
    <div class="dock">
      <div class="toggle" role="group" aria-label="Time of day">
        <button id="bm" aria-pressed="false"><b>Morning</b><small>1,460 Ames Sales</small></button>
        <button id="bn" aria-pressed="true"><b>Night</b><small>{len(M.FEATURES)} Model Features</small></button>
      </div>
      <p class="cap">Gradient Boosting on {len(M.FEATURES)} residential features with log-target scaling.<br>Holdout MAE ${M.REPORT['test_mae']:,} · Enter property details below for an instant estimate.</p>
    </div>
  </div>
</main>
<script>
const root=document.documentElement.style,$=id=>document.getElementById(id);
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const SINK=240,RISE=820,DEPTH=.27;
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const smooth=(a,b,x)=>{{x=clamp((x-a)/(b-a));return x*x*(3-2*x)}};
let night=1,target=1,from=1,start=-1e9,queued=null,swapped=true,k=1;

const cv=$('fog'),gl=cv.getContext('webgl2',{{alpha:true,premultipliedAlpha:true,antialias:false}});
let U={{}};
if(gl){{
  const vs=`#version 300 es
  void main(){{vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0,1);}}`;
  const fs=`#version 300 es
  precision highp float;
  uniform vec2 R;uniform float T,S,K;out vec4 O;
  float h(vec2 p){{p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}}
  float n(vec2 p){{vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
    return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}}
  float fbm(vec2 p){{float a=.5,s=0.;mat2 m=mat2(1.6,1.2,-1.2,1.6);p=mat2(.8,.6,-.6,.8)*p+5.3;for(int i=0;i<5;i++){{s+=a*n(p);p=m*p;a*=.5;}}return s;}}
  void main(){{
    vec2 uv=gl_FragCoord.xy/R;uv.y=1.-uv.y;
    float asp=R.x/R.y;vec2 p=vec2(uv.x*asp,uv.y);
    float t=T*.05;
    vec2 w=vec2(fbm(p*1.3+vec2(t,-t*.6)),fbm(p*1.3+vec2(-t*.8,t)+7.));
    float d=fbm(p*1.9+w*1.7+vec2(t*1.6,-t*1.1+S*.5));
    float e=fbm(p*.9-w+vec2(-t,t*.5)+3.);
    float low=smooth2(.70,1.04,uv.y+(d-.5)*.34);
    float side=smooth2(.2,.0,uv.x+(e-.5)*.28)+smooth2(.8,1.,uv.x+(e-.5)*.28);
    side*=smooth2(.25,.6,uv.y)*.2;
    float wisps=smooth2(.5,.78,d)*smooth2(.22,.5,uv.y)*smooth2(.86,.6,uv.y)*.18;
    float rest=clamp(low+side+wisps,0.,1.);
    float front=1.02-S*.68;
    float rise=smooth2(front-.02,front+.26,uv.y+(d-.5)*.5);
    float haze=S*(.3+.46*d);
    float a=clamp(max(rest,max(rise*.97,haze)),0.,1.);
    vec3 dayA=vec3(.97,.93,.84),dayB=vec3(.79,.78,.71);
    vec3 nitA=vec3(.40,.45,.57),nitB=vec3(.15,.19,.29);
    vec3 c=mix(mix(dayB,dayA,d*1.15),mix(nitB,nitA,d*1.1),K);
    float porch=exp(-dot((uv-vec2(.72,.74))*vec2(1.7,2.6),(uv-vec2(.72,.74))*vec2(1.7,2.6))*3.2);
    c=mix(c,vec3(.86,.55,.27),K*porch*.42*(1.-S));
    O=vec4(c*a,a);
  }}`.replace(/smooth2/g,'smoothstep');
  const sh=(t,s)=>{{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);return o}};
  const pr=gl.createProgram();gl.attachShader(pr,sh(gl.VERTEX_SHADER,vs));gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,fs));
  gl.linkProgram(pr);gl.useProgram(pr);
  for(const u of['R','T','S','K'])U[u]=gl.getUniformLocation(pr,u);
}}
function size(){{
  if(!gl)return;
  const w=Math.round(Math.min(innerWidth,960)),h=Math.round(w*innerHeight/innerWidth);
  if(cv.width!==w||cv.height!==h){{cv.width=w;cv.height=h;gl.viewport(0,0,w,h)}}
}}
addEventListener('resize',size);size();

function show(n){{
  $('setM').classList.toggle('is-on',!n);$('setN').classList.toggle('is-on',!!n);
}}
function pick(n){{
  if(n===target&&queued===null)return;
  $('bm').setAttribute('aria-pressed',!n);$('bn').setAttribute('aria-pressed',!!n);
  if(calm){{target=night=n;k=n;show(n);return}}
  if(animating)queued=n;else begin(n,clock);
}}
let animating=false,clock=0;
function begin(n,now){{target=n;from=k;start=now;swapped=false;animating=true}}
$('bm').onclick=()=>pick(0);$('bn').onclick=()=>pick(1);

function frame(now){{
  clock=now;
  const d=now-start;let y=0,s=0,dip=0,k2=k;
  if(animating){{
    if(d<SINK){{const x=d/SINK;y=x*x*(3-2*x)*DEPTH}}
    else{{
      if(!swapped){{swapped=true;night=target;show(target)}}
      const x=clamp((d-SINK)/RISE);y=Math.pow(1-x,3.4)*DEPTH;
    }}
    s=smooth(0,SINK*.92,d)*(1-smooth(SINK+70,SINK+RISE*.92,d));
    dip=smooth(30,190,d)*(1-smooth(330,720,d));
    k=from+(target-from)*smooth(120,520,d);
    k2=from+(target-from)*smooth(340,760,d);
    if(d>=SINK+RISE){{animating=false;k=k2=target;y=s=dip=0;if(queued!==null&&queued!==target){{const q=queued;queued=null;begin(q,now)}}else queued=null}}
  }}
  root.setProperty('--sink',(y*innerHeight).toFixed(1)+'px');
  root.setProperty('--k',k.toFixed(3));root.setProperty('--k2',k2.toFixed(3));root.setProperty('--dip',dip.toFixed(3));
  if(gl){{gl.uniform2f(U.R,cv.width,cv.height);gl.uniform1f(U.T,now/1000);gl.uniform1f(U.S,s);gl.uniform1f(U.K,k);gl.drawArrays(gl.TRIANGLES,0,3)}}
}}
function loop(t){{frame(t);requestAnimationFrame(loop)}}
requestAnimationFrame(loop);
</script>
</body>
</html>"""

components.html(LUMEN_HERO_HTML, height=470, scrolling=False)

top_slot = st.container()

left, right = st.columns([7, 5], gap="large")

CORE_GROUPS = [
    ("Location & size", ["Neighborhood", "LotArea", "GrLivArea", "TotalBsmtSF", "YearBuilt"]),
    ("Rooms & garage", ["FullBath", "HalfBath", "GarageCars", "Fireplaces"]),
    ("Quality & features", ["OverallQual", "OverallCond", "KitchenQual", "ExterQual", "CentralAir"]),
]
CORE_BY_COL = {s["col"]: s for s in M.CORE}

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
    st.markdown(
        '<div class="pane-title">Property details</div>'
        '<div class="pane-sub">Load a benchmark home or edit fields directly</div>',
        unsafe_allow_html=True,
    )
    p_cols = st.columns(3)
    for idx, (label, overrides) in enumerate(PRESETS.items()):
        p_cols[idx].button(
            label,
            key=f"preset_{idx}",
            on_click=apply_preset,
            args=(overrides,),
            use_container_width=True,
        )

    for group_title, group_cols in CORE_GROUPS:
        st.markdown(f'<div class="section-rule">{group_title}</div>', unsafe_allow_html=True)
        for i in range(0, len(group_cols), 2):
            pair = group_cols[i:i + 2]
            c1, c2 = st.columns(2, gap="medium")
            with c1:
                values_by_col[pair[0]] = widget(CORE_BY_COL[pair[0]])
            if len(pair) > 1:
                with c2:
                    values_by_col[pair[1]] = widget(CORE_BY_COL[pair[1]])

    with st.expander("More detail (optional — 30 additional fields)", expanded=False):
        st.caption(
            "Every field in this section reaches the model. See Feature sensitivity for each field's dollar impact."
        )
        for i in range(0, len(M.MORE), 2):
            pair = M.MORE[i:i + 2]
            c1, c2 = st.columns(2, gap="medium")
            with c1:
                values_by_col[pair[0]["col"]] = widget(pair[0])
            if len(pair) > 1:
                with c2:
                    values_by_col[pair[1]["col"]] = widget(pair[1])

    st.button("Estimate the price", type="primary")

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
    st.markdown('<span class="sticky-sentinel"></span>', unsafe_allow_html=True)
    st.markdown(
        '<div class="pane-title">Estimated valuation</div>'
        '<div class="pane-sub">Live model output compared against the 12 closest Ames sales</div>',
        unsafe_allow_html=True,
    )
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
                band_cls, band_label = "band-low", "Below the 12-peer range"
            elif price_num > hi_f:
                band_cls, band_label = "band-low", "Above the 12-peer range"
            else:
                band_cls, band_label = "band-high", "Inside the 12-peer range"
        else:
            band_cls, band_label = "band-med", ""

        with top_slot:
            st.markdown(
                f'<div class="mobile-price notranslate" translate="no">'
                f'<div><div class="mp-label">Estimated sale price</div>'
                f'<div class="mp-value">{price_str}</div></div>'
                f'<span class="mp-pill {band_cls}">{band_label}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

        st.markdown(
            f"""
            <div class="price-banner notranslate" translate="no">
                <div class="price-top">
                    <span class="price-label">Estimated sale price</span>
                    <span class="band-pill {band_cls}">{band_label}</span>
                </div>
                <div class="price-value">{price_str}</div>
                <div class="price-sub">{sqft_line}</div>
                <div class="mae-line">Holdout MAE ${M.META['test_mae']:,.0f} (notebook) / ${M.REPORT['test_mae']:,} (this build) · R² {M.REPORT['test_r2']:.2f}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if note:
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
            "Comparable peers",
            "Assumed defaults",
            "Feature sensitivity",
        ])

        with tab_peers:
            if comp_match:
                lo_s, hi_s, med_s = comp_match.group(1), comp_match.group(2), comp_match.group(3)
                lo_f = float(lo_s.replace(",", ""))
                hi_f = float(hi_s.replace(",", ""))
                span = max(hi_f - lo_f, 1.0)
                pct = max(0.0, min(100.0, (price_num - lo_f) / span * 100.0))

                st.markdown(
                    f"""
                    <div class="range-card notranslate" translate="no">
                        <div class="range-header">
                            <span>12 closest comparable sales</span>
                            <span style="color:#14503F;">Estimate: {price_str}</span>
                        </div>
                        <div class="range-track">
                            <div class="range-fill" style="width: {pct:.1f}%;"></div>
                            <div class="range-dot" style="left: {pct:.1f}%;"></div>
                        </div>
                        <div class="range-labels">
                            <span><small>Low </small>${lo_s}</span>
                            <span><small>Median </small>${med_s}</span>
                            <span><small>High </small>${hi_s}</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            if len(hist) > 1:
                rows_h = "".join(
                    f"<tr><td>{html.escape(r['Neighbourhood'])}</td>"
                    f"<td class='num'>{html.escape(r['Sq Ft'])}</td>"
                    f"<td class='num'>{html.escape(r['Quality'])}</td>"
                    f"<td class='num'>{html.escape(r['Estimate'])}</td>"
                    f"<td>{html.escape(r['Status'])}</td></tr>"
                    for r in hist
                )
                st.markdown(
                    "<table class='clean-table notranslate' translate='no'>"
                    "<thead><tr><th>Neighbourhood</th><th class='num'>Sq ft</th>"
                    "<th class='num'>Qual</th><th class='num'>Estimate</th><th>Status</th></tr></thead>"
                    f"<tbody>{rows_h}</tbody></table>",
                    unsafe_allow_html=True,
                )

        with tab_defaults:
            # Parse 4-col markdown table from M.estimate into a clean 2-col hairline table
            def_rows = []
            for line in assumed.splitlines():
                if line.startswith("|") and not line.startswith("|---") and not line.startswith("| field"):
                    parts = [p.strip() for p in line.strip("|").split("|")]
                    for j in range(0, len(parts) - 1, 2):
                        if parts[j]:
                            def_rows.append((parts[j], parts[j + 1]))
            rows_d = "".join(
                f"<tr><td>{html.escape(k)}</td><td class='num'>{html.escape(v)}</td></tr>"
                for k, v in def_rows
            )
            st.markdown(
                f"<p style='font-size:0.84rem;color:#52605B;margin-bottom:0.6rem;'>"
                f"{len(def_rows)} of {len(M.FEATURES)} model features were not set on the form and use dataset typical values.</p>"
                "<table class='clean-table notranslate' translate='no'>"
                "<thead><tr><th>Field</th><th class='num'>Value used</th></tr></thead>"
                f"<tbody>{rows_d}</tbody></table>",
                unsafe_allow_html=True,
            )

        with tab_effects:
            max_eff = max((d["effect"] for d in EFFECTS), default=1.0) or 1.0
            bars_html = []
            for d in EFFECTS:
                pct_w = max(0.0, min(100.0, d["effect"] / max_eff * 100.0))
                suffix = " · more detail" if d["section"] != "core" else ""
                bars_html.append(
                    f'<div class="sens-row">'
                    f'<div class="sens-top"><span class="sens-label">{html.escape(d["label"])}'
                    f'<span class="sens-suffix">{suffix}</span></span>'
                    f'<span class="sens-val">${d["effect"]:,.0f}</span></div>'
                    f'<div class="sens-track"><div class="sens-bar" style="width:{pct_w:.1f}%;"></div></div>'
                    f'</div>'
                )
            st.markdown(
                f'<div class="notranslate" translate="no">{"".join(bars_html)}</div>',
                unsafe_allow_html=True,
            )

        with st.expander("How this number is made", expanded=False):
            if rest_md:
                st.markdown(rest_md.replace("$", "\\$"))
            st.caption(
                "Living area is the above-grade area; the second-floor box splits it into floors. "
                "Total floor area, house age and the bathroom count are derived, exactly as the notebook "
                "derives them. Unknown or out-of-range values are reported above the result, never guessed at silently. "
                f"In the notebook run, read as a price band on the same 292 held-out houses, the model is right "
                f"{M.REPORT['band_accuracy']:.1%} of the time (macro-F1 {M.REPORT['macro_f1']:.3f}); "
                "the confusion matrix is in the notebook."
            )
    else:
        st.markdown(headline)
        with st.expander("Every field that was left at its default", expanded=False):
            st.markdown(assumed)

chips = " ".join(f'<span class="driver-chip">{d}</span>' for d in M.TOP_DRIVERS)
st.markdown(
    f'<div class="driver-box notranslate" translate="no"><div class="driver-title">Top SHAP value drivers</div>{chips}</div>',
    unsafe_allow_html=True,
)
