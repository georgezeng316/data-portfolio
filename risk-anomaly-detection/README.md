# Risk & Anomaly Detection System

## Executive Summary

This project developed and evaluated machine learning models to detect fraudulent transactions within the IEEE-CIS Fraud Detection dataset.

The project addressed a highly imbalanced classification problem where fraudulent transactions represented approximately 3.5% of all observations.

Multiple modeling approaches were evaluated, including Logistic Regression, Random Forest, and XGBoost. Random Forest achieved the strongest overall balance between fraud detection capability and model stability, producing a ROC-AUC score of 0.8775.

The project demonstrated how feature engineering, class imbalance mitigation, and threshold tuning can substantially improve risk detection performance.


## Dataset

This project uses the IEEE-CIS Fraud Detection dataset available through Kaggle.

Due to dataset size restrictions, raw data files are not included in this repository.

Dataset:
https://www.kaggle.com/competitions/ieee-fraud-detection


## Models

The trained Random Forest and XGBoost models were serialized and stored for future inference and deployment experiments.


## Model Performance

| Model | Precision | Recall | ROC-AUC |
|---------|---------:|---------:|---------:|
| Baseline Logistic Regression | 0.00 | 0.00 | N/A |
| Threshold-Tuned Logistic Regression | 0.16 | 0.23 | N/A |
| Balanced Logistic Regression | 0.09 | 0.74 | 0.8058 |
| Random Forest | 0.34 | 0.61 | 0.8775 |
| XGBoost | 0.86 | 0.05 | 0.8611 |
| Weighted XGBoost | 0.13 | 0.78 | 0.8751 |


## Key Findings

1. Fraudulent transactions accounted for approximately 3.5% of all observations, creating a highly imbalanced classification problem.

2. Accuracy proved to be an unreliable performance metric. The baseline model achieved 97% accuracy while detecting no fraudulent transactions.

3. Threshold tuning significantly altered model behavior and demonstrated the trade-off between fraud detection coverage and false-positive investigations.

4. Feature engineering produced larger improvements than algorithm changes alone.

5. Address information, transaction amount, email domains, and missing-value indicators emerged as important predictors of risk.

6. Random Forest delivered the strongest overall combination of fraud detection performance and ranking ability.


## Future Work

Potential enhancements include:

- Additional temporal feature engineering from TransactionDT
- Broader use of identity and device variables
- Interaction feature creation
- Hyperparameter optimization
- Ensemble modeling strategies
- Deployment of a risk-scoring dashboard


## Business Implications

Fraud detection systems must balance fraud recall against investigation workload.

The results demonstrate that model thresholds should be selected based on operational objectives rather than relying on default classification settings.

In environments where missed fraud is costly, recall-oriented models may be preferred. In environments where investigation resources are limited, higher-precision thresholds may be more appropriate.


## Visualizations

### Model Performance Comparison

![Model Comparison](reports/model_performance_comparison.png)

### Feature Importance

![Feature Importance](reports/feature_importance.png)

### Precision-Recall Trade-Off

![Threshold Tradeoff](reports/threshold_tradeoff.png)