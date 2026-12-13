
import joblib
import pandas as pd

from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
)

BASE_DIR = Path(__file__).resolve().parent
ML_DIR = BASE_DIR / "app" / "ml"

DATASET_PATH = ML_DIR / "asset_failure_dataset.csv"

# Candidate files: do not overwrite the production model.
MODEL_PATH = ML_DIR / "asset_failure_model_candidate.pkl"
FEATURE_PATH = ML_DIR / "feature_names_candidate.pkl"

FEATURES = [
    "temperature",
    "vibration",
    "pressure",
    "power",
    "runtime_hours",
]

TARGET = "failure"


def main():
    print("Loading dataset...")

    df = pd.read_csv(DATASET_PATH)

    if not all(column in df.columns for column in FEATURES + [TARGET]):
        raise ValueError("Dataset is missing required columns.")

    if df[FEATURES + [TARGET]].isnull().any().any():
        raise ValueError("Dataset contains missing values.")

    X = df[FEATURES]
    y = df[TARGET]

    print("Dataset shape:", df.shape)
    print("Class distribution:")
    print(y.value_counts())

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y,
    )

    print("\nTraining Random Forest classifier...")

    model = RandomForestClassifier(
        n_estimators=150,
        max_depth=12,
        min_samples_split=5,
        random_state=42,
    )

    model.fit(X_train, y_train)

    probabilities = model.predict_proba(X_test)[:, 1]

    # Evaluate at the production threshold.
    threshold = 0.30
    predictions = (probabilities >= threshold).astype(int)

    print("\nCANDIDATE MODEL EVALUATION")
    print("=" * 45)
    print("Threshold:", threshold)
    print("Accuracy:", accuracy_score(y_test, predictions))
    print("Precision:", precision_score(y_test, predictions))
    print("Recall:", recall_score(y_test, predictions))
    print("F1 Score:", f1_score(y_test, predictions))

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, predictions))

    print("\nClassification Report:")
    print(classification_report(y_test, predictions))

    joblib.dump(model, MODEL_PATH)
    joblib.dump(FEATURES, FEATURE_PATH)

    print("\nCandidate model saved:")
    print(MODEL_PATH)

    print("Production model was not modified.")


if __name__ == "__main__":
    main()
