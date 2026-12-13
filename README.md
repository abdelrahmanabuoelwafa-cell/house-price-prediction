# House price prediction, Ames Housing

Interactive demo for the AI mini project. A Gradient Boosting model trained on
1,460 Ames, Iowa house sales estimates a sale price from the features that
actually move it: living area, overall quality, year built, basement, bathrooms,
garage, lot size, neighbourhood and the main quality ratings.

- Model: scikit-learn `GradientBoostingRegressor`, 400 trees, depth 3, log target
- Cross-validated MAE: about $15,400; held-out MAE about $15,700 (R^2 0.89)
- 44 fields on the form; the other 35 features the model reads are shown with
  the value each one used, so nothing is hidden.

## Files

- `streamlit_app.py` - the app (entry point)
- `model_logic.py` - feature defaults, row building, prediction, sanity check
- `model/house_price_model.joblib` - the fitted pipeline and model
- `requirements.txt` - pinned versions; the artifact needs scikit-learn 1.7.2

## Run locally

```
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Consistency check

Every number in the report, the slides and the study sheet has to match the
notebook's saved outputs. To check that after any edit:

    pip install python-pptx          # only needed for the slides
    python3 check_consistency.py --notebook House_Price_Prediction_v8_fixed.ipynb \
        --report AI_Mini_Project_2_Report_v9_Corrected.pdf \
        --slides AI_Mini_Project_2_Slides_v9_Corrected.pptx \
        --sheet AI_Mini_Project_2_Study_Sheet_Final.pdf

It reads the metrics out of the .ipynb outputs, then lists (a) any document that
still prints a claim we know is wrong, with the file and page, and (b) any
amount the notebook does not contain, for a human to eyeball. `--strict` exits
non-zero when (a) is not empty, so it can gate a release.
