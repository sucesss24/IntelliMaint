
import joblib
import pandas as pd

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

BASE_DIR = Path(__file__).resolve().parent
ML_DIR = BASE_DIR / "app" / "ml"

# Load dataset and existing model
df = pd.read_csv(ML_DIR / "asset_failure_dataset.csv")
model = joblib.load(ML_DIR / "asset_failure_model.pkl")

features = [
    "temperature",
    "vibration",
    "pressure",
    "power",
    "runtime_hours"
]

X = df[features]
y = df["failure"]

# Recreate the original 80:20 split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Evaluate without retraining
y_pred = model.predict(X_test)

from sklearn.base import clone
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_score, recall_score, f1_score

# Keep the original test set untouched.
# Create a validation set from the training data.
X_fit, X_val, y_fit, y_val = train_test_split(
    X_train,
    y_train,
    test_size=0.25,
    random_state=42,
    stratify=y_train
)

# Train a temporary model with the same configuration.
validation_model = clone(model)
validation_model.fit(X_fit, y_fit)

# Get failure probabilities
val_probabilities = validation_model.predict_proba(X_val)[:, 1]

print("\nTHRESHOLD COMPARISON")
print("-" * 65)
print(f"{'Threshold':<12}{'Precision':<15}{'Recall':<15}{'F1 Score':<15}")

for threshold in [0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60]:
    predictions = (val_probabilities >= threshold).astype(int)

    print(
        f"{threshold:<12.2f}"
        f"{precision_score(y_val, predictions):<15.4f}"
        f"{recall_score(y_val, predictions):<15.4f}"
        f"{f1_score(y_val, predictions):<15.4f}"
    )


print("\nMODEL EVALUATION RESULTS")
print("=" * 40)

print("Dataset:", df.shape)
print("Training samples:", len(X_train))
print("Testing samples:", len(X_test))

print("\nAccuracy:", accuracy_score(y_test, y_pred))
print("Precision:", precision_score(y_test, y_pred))
print("Recall:", recall_score(y_test, y_pred))
print("F1 Score:", f1_score(y_test, y_pred))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# Evaluate threshold 0.30 using the original saved model
y_prob = model.predict_proba(X_test)[:, 1]

threshold = 0.30
y_threshold_pred = (y_prob >= threshold).astype(int)

print("\nFINAL THRESHOLD 0.30 TEST RESULTS")
print("=" * 40)

print("Accuracy:", accuracy_score(y_test, y_threshold_pred))
print("Precision:", precision_score(y_test, y_threshold_pred))
print("Recall:", recall_score(y_test, y_threshold_pred))
print("F1 Score:", f1_score(y_test, y_threshold_pred))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_threshold_pred))

# Threshold selection summary
print("\nTHRESHOLD SELECTION SUMMARY")
print("=" * 40)

print("Selected Threshold: 0.30")
print("Reason: Higher failure detection recall.")

print(f"Default Threshold Recall (0.50): {recall_score(y_test, y_pred):.4f}")
print(
    f"Selected Threshold Recall (0.30): "
    f"{recall_score(y_test, y_threshold_pred):.4f}"
)

default_true_positives = sum((y_test == 1) & (y_pred == 1))
threshold_true_positives = sum((y_test == 1) & (y_threshold_pred == 1))

print(
    "Additional actual failures detected:",
    threshold_true_positives - default_true_positives
)

print("\nTrade-off:")
print("- Lower threshold detects more potential failures.")
print("- False positives may increase.")
print("- Maintenance teams should verify flagged assets.")