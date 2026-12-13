
import joblib

model = joblib.load("app/ml/asset_failure_model.pkl")
features = joblib.load("app/ml/feature_names.pkl")

print("Model type:", type(model))
print("Feature names:", list(features))
print("Model classes:", model.classes_)
