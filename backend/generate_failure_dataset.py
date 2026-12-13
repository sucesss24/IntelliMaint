
import numpy as np
import pandas as pd
from pathlib import Path

np.random.seed(42)

n = 10000

# Generate asset operating conditions
degradation = np.random.beta(2, 2, n)

# Sensor readings
temperature = 45 + degradation * 40 + np.random.normal(0, 3, n)
vibration = 2 + degradation * 12 + np.random.normal(0, 1, n)
pressure = 100 - degradation * 35 + np.random.normal(0, 4, n)
power = 50 + degradation * 30 + np.random.normal(0, 3, n)
runtime_hours = np.random.uniform(100, 20000, n)

# Generate failure-risk probability
risk = (
    0.30 * degradation
    + 0.25 * np.clip((vibration - 5) / 10, 0, 1)
    + 0.20 * np.clip((temperature - 60) / 30, 0, 1)
    + 0.15 * np.clip((100 - pressure) / 50, 0, 1)
    + 0.10 * np.clip((power - 60) / 30, 0, 1)
)

risk = np.clip(risk, 0, 1)

# Generate binary failure labels
failure = np.random.binomial(1, risk)

# Create dataset
df = pd.DataFrame({
    "temperature": temperature,
    "vibration": vibration,
    "pressure": pressure,
    "power": power,
    "runtime_hours": runtime_hours,
    "failure": failure
})

# Save dataset
output_path = Path("app/ml/asset_failure_dataset.csv")
output_path.parent.mkdir(parents=True, exist_ok=True)

df.to_csv(output_path, index=False)

print("Dataset generated successfully!")
print("Dataset shape:", df.shape)
print("Failure distribution:")
print(df["failure"].value_counts())
print("Saved to:", output_path.resolve())
