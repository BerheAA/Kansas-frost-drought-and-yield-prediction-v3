# Kansas Drought, Frost & Yield Early Warning Dashboard (Small County Dots)

Streamlit-based early warning system for **Kansas**, providing:

- Meteorological drought indicators (SPI-30, SPI-90)
- Root-zone soil moisture (% of field capacity)
- Frost risk (10-day Tmin forecast)
- Growing Degree Days (GDD), heat and freeze statistics
- Simple and ML-based yield forecasting
- County-level overview for Extension
- **Smaller county dots** in all PyDeck maps for a cleaner view

## How to run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Data folder

The `data/` folder contains placeholder CSV files and templates you can replace with real Kansas data:

- climate_fallback.csv
- soil_moisture_fallback.csv
- forecast_fallback.csv
- ssurgo_kansas.csv
- openet_et_ks.csv
- freeze_climatology_ks.csv
- yield_training_data.csv
- yield_model.pkl (created after you train a model)
