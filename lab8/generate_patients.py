# ---------------------------------------------------------------
# generate_patients.py
# Creates a FAKE (synthetic) patient dataset and saves patients.csv
# No real patient data is used - all numbers are random but realistic.
# ---------------------------------------------------------------

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)   # fixed seed -> same data every run
n = 300                           # number of patients

# ---- Basic demographics ----
age = rng.integers(18, 90, n)                         # whole years 18-89
gender = rng.choice(["Male", "Female"], n)
height_cm = np.round(rng.normal(168, 9, n), 1)        # bell curve, mean 168
bmi = np.round(np.clip(rng.normal(26, 4.5, n), 16, 45), 1)
weight_kg = np.round(bmi * (height_cm / 100) ** 2, 1) # weight = BMI * height^2

# ---- Vitals ----
# These are made to DEPEND on age and BMI (plus random noise),
# so scatter plots show real-looking trends instead of pure noise.
systolic_bp = np.round(95 + 0.55 * age + 0.9 * bmi + rng.normal(0, 8, n)).astype(int)
diastolic_bp = np.round(0.6 * systolic_bp + rng.normal(0, 5, n)).astype(int)
heart_rate = np.round(rng.normal(74, 10, n)).astype(int)
cholesterol = np.round(140 + 0.8 * age + 1.5 * bmi + rng.normal(0, 20, n)).astype(int)
glucose = np.round(75 + 0.25 * age + 1.2 * bmi + rng.normal(0, 12, n)).astype(int)
temperature_c = np.round(rng.normal(36.8, 0.4, n), 1)
smoker = rng.choice(["Yes", "No"], n, p=[0.25, 0.75])  # 25% smokers

# ---- Diagnosis label ----
# Count how many risk factors each patient has (0-5),
# then label: 3+ = High Risk, 2 = Moderate Risk, else Healthy.
risk = (systolic_bp > 140).astype(int) + (cholesterol > 240).astype(int) \
     + (glucose > 125).astype(int) + (bmi > 30).astype(int) + (smoker == "Yes").astype(int)
diagnosis = np.where(risk >= 3, "High Risk", np.where(risk == 2, "Moderate Risk", "Healthy"))

# ---- Put everything into one table and save ----
df = pd.DataFrame({
    "patient_id": [f"P{i:04d}" for i in range(1, n + 1)],   # P0001, P0002 ...
    "age": age,
    "gender": gender,
    "height_cm": height_cm,
    "weight_kg": weight_kg,
    "bmi": bmi,
    "systolic_bp": systolic_bp,
    "diastolic_bp": diastolic_bp,
    "heart_rate": heart_rate,
    "cholesterol": cholesterol,
    "glucose": glucose,
    "temperature_c": temperature_c,
    "smoker": smoker,
    "diagnosis": diagnosis,
})

df.to_csv("patients.csv", index=False)   # index=False -> no extra row-number column
print(df.head())
print(f"\nSaved patients.csv with {len(df)} rows and {df.shape[1]} columns")
