import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score
from xgboost import XGBClassifier, XGBRegressor
import xgboost as xgb
import shap
from statsmodels.tsa.arima.model import ARIMA
from scipy.stats import linregress

# Simulate hospital financial/operational data
hospitals = [f"Hosp_{i}" for i in range(1, 51)]
df = pd.DataFrame({
    'hospital': hospitals,
    'average_reimbursement_delay_days': np.random.uniform(45, 180, 50),
    'drug_stockout_days_per_month': np.random.poisson(6, 50),
    'staff_vacancy_rate': np.random.beta(1.5, 4, 50),
    'outpatient_volume_trend': np.random.normal(-2, 5, 50),  # declining?
    'debt_to_revenue_ratio': np.random.uniform(0.5, 3.0, 50),
    'solvency_crisis': np.random.binomial(1, 0.2, 50)  # 20% at risk
})

# Model hospital solvency risk
X = df[['average_reimbursement_delay_days', 'drug_stockout_days_per_month',
        'staff_vacancy_rate', 'outpatient_volume_trend', 'debt_to_revenue_ratio']]
y = df['solvency_crisis']

model = xgb.XGBClassifier()
model.fit(X, y)
df['solvency_risk_score'] = model.predict_proba(X)[:, 1]

# Alert tier
df['alert_level'] = pd.cut(df['solvency_risk_score'], 
                           bins=[0, 0.3, 0.7, 1], 
                           labels=['Green', 'Yellow', 'Red'])

print("High-Risk Hospitals (Red Alert):")
print(df[df['alert_level'] == 'Red'][['hospital', 'solvency_risk_score']])
