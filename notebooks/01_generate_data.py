"""
Generate synthetic hospital admissions dataset for analytics project.
This mimics the structure of real EHR / hospital operations data
(patient admissions, length of stay, readmissions, revenue cycle)
WITHOUT using any real patient information - fully synthetic.
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

N = 4000  # number of admission records

departments = ["Cardiology", "Orthopedics", "General Surgery", "Neurology",
               "Oncology", "Pediatrics", "Emergency", "Internal Medicine"]
dept_weights = [0.15, 0.14, 0.16, 0.10, 0.09, 0.11, 0.15, 0.10]

insurance_types = ["Medicare", "Medicaid", "Private", "Self-Pay"]
insurance_weights = [0.35, 0.20, 0.38, 0.07]

diagnosis_by_dept = {
    "Cardiology": ["Heart Failure", "Atrial Fibrillation", "Coronary Artery Disease"],
    "Orthopedics": ["Hip Fracture", "Knee Replacement", "Spinal Surgery"],
    "General Surgery": ["Appendectomy", "Gallbladder Removal", "Hernia Repair"],
    "Neurology": ["Stroke", "Seizure Disorder", "Migraine"],
    "Oncology": ["Chemotherapy", "Tumor Resection", "Radiation Treatment"],
    "Pediatrics": ["Pneumonia", "Asthma Exacerbation", "Appendicitis"],
    "Emergency": ["Trauma", "Chest Pain", "Sepsis"],
    "Internal Medicine": ["Diabetes Management", "COPD", "Hypertension"]
}

# Base length-of-stay (days) tendency per department (some depts keep patients longer)
dept_los_mean = {
    "Cardiology": 5.2, "Orthopedics": 4.1, "General Surgery": 3.4,
    "Neurology": 4.8, "Oncology": 6.5, "Pediatrics": 2.9,
    "Emergency": 1.8, "Internal Medicine": 4.3
}

start_date = datetime(2024, 1, 1)
end_date = datetime(2025, 12, 31)
date_range_days = (end_date - start_date).days

records = []
for i in range(N):
    dept = np.random.choice(departments, p=dept_weights)
    diagnosis = np.random.choice(diagnosis_by_dept[dept])
    insurance = np.random.choice(insurance_types, p=insurance_weights)

    admit_offset = np.random.randint(0, date_range_days)
    # Slight seasonal bump in winter months (flu/resp season) for admissions volume
    admission_date = start_date + timedelta(days=admit_offset)

    los_mean = dept_los_mean[dept]
    length_of_stay = max(1, int(np.random.gamma(shape=2.2, scale=los_mean / 2.2)))
    discharge_date = admission_date + timedelta(days=length_of_stay)

    age = int(np.clip(np.random.normal(58, 20), 1, 99))
    gender = np.random.choice(["Male", "Female"])

    # Readmission risk correlates loosely with age, LOS, and department
    base_risk = 0.10
    if age > 65:
        base_risk += 0.05
    if length_of_stay <= 2:
        base_risk += 0.03
    if dept in ["Oncology", "Cardiology", "Internal Medicine"]:
        base_risk += 0.04
    readmitted_30d = np.random.random() < min(base_risk, 0.35)

    # Simple cost model: base cost by dept + per-day cost + noise
    base_cost = {"Cardiology": 8000, "Orthopedics": 9500, "General Surgery": 6000,
                 "Neurology": 7000, "Oncology": 11000, "Pediatrics": 4500,
                 "Emergency": 3000, "Internal Medicine": 5000}[dept]
    daily_cost = base_cost * 0.18
    total_charge = round(base_cost + daily_cost * length_of_stay + np.random.normal(0, 800), 2)
    total_charge = max(total_charge, 500)

    records.append({
        "patient_id": f"P{100000+i}",
        "admission_date": admission_date.strftime("%Y-%m-%d"),
        "discharge_date": discharge_date.strftime("%Y-%m-%d"),
        "department": dept,
        "diagnosis": diagnosis,
        "age": age,
        "gender": gender,
        "insurance_type": insurance,
        "length_of_stay": length_of_stay,
        "readmitted_30d": readmitted_30d,
        "total_charge": total_charge
    })

df = pd.DataFrame(records)

# --- Introduce realistic "messiness" so the cleaning step has real work to do ---
# 1. A few missing insurance values
missing_idx = np.random.choice(df.index, size=25, replace=False)
df.loc[missing_idx, "insurance_type"] = None

# 2. A few duplicate rows (common in real EHR exports from multiple feeds)
dupes = df.sample(15, random_state=1)
df = pd.concat([df, dupes], ignore_index=True)

# 3. Inconsistent gender casing/labels (simulating multi-source EHR data - Epic vs Cerner style)
inconsistent_idx = np.random.choice(df.index, size=40, replace=False)
df.loc[inconsistent_idx, "gender"] = df.loc[inconsistent_idx, "gender"].map(
    {"Male": "M", "Female": "F"}
)

# 4. A few negative/invalid length_of_stay to simulate data entry errors
bad_los_idx = np.random.choice(df.index, size=8, replace=False)
df.loc[bad_los_idx, "length_of_stay"] = -1

df.to_csv("/home/claude/hospital-analytics-dashboard/data/hospital_admissions_raw.csv", index=False)
print(f"Generated {len(df)} raw records (with intentional data quality issues) -> data/hospital_admissions_raw.csv")
print(df.head())
