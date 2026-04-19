import pandas as pd
import joblib
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error

df = pd.read_csv("data/train.csv")

# Convert date
df['Date'] = pd.to_datetime(df['Date'], dayfirst=True)

# Feature engineering
df['day'] = df['Date'].dt.day
df['month'] = df['Date'].dt.month

# Lag + rolling
df['lag1'] = df['Weekly_Sales'].shift(1)
df['rolling_mean'] = df['Weekly_Sales'].rolling(3).mean()

df = df.dropna()

# Features (MORE POWERFUL NOW 🔥)
X = df[['Store','Holiday_Flag','Temperature','Fuel_Price','CPI','Unemployment',
        'day','month','lag1','rolling_mean']]

y = df['Weekly_Sales']

model = XGBRegressor()
model.fit(X, y)

# Evaluation
pred = model.predict(X)
print("MAE:", mean_absolute_error(y, pred))

joblib.dump(model, "model.pkl")

print("Model trained!")