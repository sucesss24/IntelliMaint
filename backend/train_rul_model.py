
from pathlib import Path



import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

# Save models in the existing ML directory
ML_DIR = Path(__file__).resolve().parent / "app" / "ml"
ML_DIR.mkdir(parents=True, exist_ok=True)

RANDOM_STATE = 42
SAMPLES = 10000

# Reproducible synthetic sensor dataset
rng = np.random.default_rng(RANDOM_STATE)

temperature = rng.uniform(35, 110, SAMPLES)
vibration = rng.uniform(0.1, 12, SAMPLES)
pressure = rng.uniform(70, 150, SAMPLES)
power = rng.uniform(3, 25, SAMPLES)
runtime_hours = rng.uniform(100, 15000, SAMPLES)

# Illustrative synthetic degradation score
temperature_stress = np.maximum(temperature - 60, 0) / 50
vibration_stress = vibration / 12
pressure_stress = np.abs(pressure - 110) / 50
power_stress = np.maximum(power - 10, 0) / 15
runtime_stress = runtime_hours / 15000

degradation = (
    0.25 * temperature_stress
    + 0.30 * vibration_stress
    + 0.15 * pressure_stress
    + 0.10 * power_stress
    + 0.20 * runtime_stress
)

# Synthetic remaining useful life in hours
noise = rng.normal(0, 100, SAMPLES)

rul_hours = np.clip(
    5000 * (1 - degradation) + noise,
    24,
    5000
)

X = pd.DataFrame({
    "temperature": temperature,
    "vibration": vibration,
    "pressure": pressure,
    "power": power,
    "runtime_hours": runtime_hours
})

y = rul_hours

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=RANDOM_STATE
)

model = RandomForestRegressor(
    n_estimators=200,
    max_depth=16,
    min_samples_leaf=3,
    random_state=RANDOM_STATE,
    n_jobs=-1
)

model.fit(X_train, y_train)

predictions = model.predict(X_test)

mae = mean_absolute_error(y_test, predictions)
r2 = r2_score(y_test, predictions)

joblib.dump(model, ML_DIR / "asset_rul_model.pkl")
joblib.dump(list(X.columns), ML_DIR / "rul_feature_names.pkl")

print("RUL model training completed.")
print(f"Training samples: {len(X_train)}")
print(f"Testing samples: {len(X_test)}")
print(f"Mean Absolute Error: {mae:.2f} hours")
print(f"R2 Score: {r2:.4f}")
print(f"Model saved to: {ML_DIR}")
print("IMPORTANT: Metrics are based on synthetic data.")
