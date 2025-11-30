import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_squared_error
from sklearn.preprocessing import OrdinalEncoder
import joblib
from pathlib import Path

DATA_PATH = Path("data/yield_training_data.csv")
MODEL_PATH = Path("data/yield_model.pkl")

def main():
    if not DATA_PATH.exists():
        print(f"Training data not found at {DATA_PATH}. Please populate it first.")
        return

    df = pd.read_csv(DATA_PATH)
    required_cols = [
        "seasonal_rain_mm",
        "avg_sm_pct_fc",
        "et_fraction",
        "crop",
        "yield_t_ha",
    ]
    for c in required_cols:
        if c not in df.columns:
            raise ValueError(f"Missing required column: {c}")

    X_num = df[["seasonal_rain_mm", "avg_sm_pct_fc", "et_fraction"]].copy()
    enc = OrdinalEncoder()
    X_crop = enc.fit_transform(df[["crop"]])
    X = pd.concat(
        [X_num.reset_index(drop=True),
         pd.DataFrame(X_crop, columns=["crop_encoded"])],
        axis=1,
    )
    y = df["yield_t_ha"].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=None,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    r2 = r2_score(y_test, y_pred)
    rmse = mean_squared_error(y_test, y_pred, squared=False)

    print(f"Validation R²:   {r2:.3f}")
    print(f"Validation RMSE: {rmse:.3f} t/ha")

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {"model": model, "encoder": enc},
        MODEL_PATH
    )
    print(f"Saved trained model to {MODEL_PATH}")

if __name__ == "__main__":
    main()
