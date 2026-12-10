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
