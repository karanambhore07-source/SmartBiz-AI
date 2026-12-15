
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

print("=" * 55)
print("SMARTBIZ-AI - RANDOM FOREST MODEL TRAINING")
print("=" * 55)

# Load dataset
df = pd.read_csv(
    "../data/processed/ml_training_dataset.csv"
)

# Define features
X = df[
    [
        "Previous_Revenue",
        "Previous_Total_Quantity",
        "Previous_Total_Transactions",
        "Previous_Total_Customers"
    ]
]

# Define target
y = df["Target_Next_Month_Revenue"]

# Chronological split
split_index = int(len(df) * 0.8)

X_train = X.iloc[:split_index]
X_test = X.iloc[split_index:]

y_train = y.iloc[:split_index]
y_test = y.iloc[split_index:]

# Create model
model = RandomForestRegressor(
    n_estimators=100,
    max_depth=3,
    random_state=42
)

# Train model
model.fit(X_train, y_train)

# Predictions
y_pred = model.predict(X_test)

# Evaluation
mae = mean_absolute_error(y_test, y_pred)
mse = mean_squared_error(y_test, y_pred)
rmse = mse ** 0.5
r2 = r2_score(y_test, y_pred)

print("\nModel Training Completed!")

print("\nModel Performance:")
print("MAE:", round(mae, 2))
print("RMSE:", round(rmse, 2))
print("R2 Score:", round(r2, 4))

print("\nActual vs Predicted Revenue:")

results = pd.DataFrame({
    "Actual_Revenue": y_test.values,
    "Predicted_Revenue": y_pred
})

print(results.round(2).to_string(index=False))

print("\nRandom Forest Model Training Successful!")
