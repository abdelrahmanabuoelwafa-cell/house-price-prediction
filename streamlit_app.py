"""House Price Prediction - Ames Housing (AI Mini Project 2, notebook v8).

Streamlit port of the tested Gradio app. Same model file, same 44 form fields,
same defaults, same output text, same prediction logic (see model_logic.py).
"""

import streamlit as st

import model_logic as M

st.set_page_config(page_title="House Price Prediction", page_icon="🏠", layout="wide")


def widget(spec):
    col = spec["col"]
    if spec["widget"] == "cat":
        if col == "Neighborhood":
            return st.text_input(spec["label"], value=spec["value"], help=spec.get("help", ""))
        options = M.VALID[col]
        index = options.index(spec["value"]) if spec["value"] in options else 0
        return st.selectbox(spec["label"], options=options, index=index, help=spec.get("help", ""))
    if spec["widget"] == "slider":
        return st.slider(spec["label"], min_value=spec["lo"], max_value=spec["hi"],
                         value=spec["value"], step=spec["step"])
    return st.number_input(spec["label"], value=int(round(spec["value"])), step=1, format="%d")


st.title("House price prediction")
st.markdown(
    "Ames Housing, 1,460 sales. Gradient Boosting on 79 features, log target, "
    "5-fold cross-validated MAE about $15,400. Fill in what you know and leave the rest empty."
)

left, right = st.columns([4, 5], gap="large")

values = []
with left:
    with st.container(border=True):
        for spec in M.CORE:
            values.append(widget(spec))
    with st.expander("More detail (optional)", expanded=False):
        for spec in M.MORE:
            values.append(widget(spec))
    st.button("Estimate the price", type="primary", use_container_width=True)

with right:
    headline, warn, assumed = M.estimate(*values)
    st.markdown(headline)
    if warn:
        st.markdown(warn)
    with st.expander("Every field that was left at its default", expanded=True):
        st.markdown(assumed)

st.divider()
st.markdown(
    "*Living area is the above-grade area; the second-floor box splits it into floors. "
    "Total floor area, house age and the bathroom count are derived, exactly as the notebook "
    "derives them. Unknown or out-of-range values are reported above the result, never guessed "
    "at silently.*"
)
st.markdown(
    "The notebook's SHAP analysis puts " + ", ".join(M.TOP_DRIVERS[:-1]) + " and " + M.TOP_DRIVERS[-1]
    + " at the top. Every one of them is on this form or derived from it."
)
