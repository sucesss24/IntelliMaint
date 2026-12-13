# Random Forest Classifier Evaluation Report

## 1. Model Information

- Algorithm: Random Forest Classifier
- Number of estimators: 150
- Maximum depth: 12
- Minimum samples split: 5
- Random state: 42
- Input features: 5
- Dataset size: 10,000 records
- Training samples: 8,000
- Testing samples: 2,000
- Dataset type: Synthetic sensor data

## 2. Input Features

1. Temperature
2. Vibration
3. Pressure
4. Power
5. Runtime hours

Target variable: Failure (0 = Normal, 1 = Failure)

## 3. Performance Metrics

| Metric | Score |
|---|---:|
| Accuracy | 70.15% |
| Precision | 60.41% |
| Recall | 49.58% |
| F1-score | 54.46% |

## 4. Confusion Matrix

| Actual / Predicted | Normal | Failure |
|---|---:|---:|
| Normal | 1046 | 234 |
| Failure | 363 | 357 |

## 5. Feature Importance

| Feature | Importance |
|---|---:|
| Temperature | 0.2478 |
| Vibration | 0.2358 |
| Power | 0.2140 |
| Pressure | 0.1835 |
| Runtime hours | 0.1188 |

## 6. Limitations

The classifier was trained and evaluated using synthetically generated sensor data. Its reported performance does not establish real-world industrial equipment failure prediction accuracy.

Further validation using actual industrial sensor readings and failure records is required before operational deployment.

The failure-class recall indicates that the current model misses a significant proportion of simulated failures. Further model improvement is recommended.
