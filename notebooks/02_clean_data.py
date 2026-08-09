"""
Data validation & cleaning pipeline.
Mirrors real-world EHR data cleaning: handling missing values, duplicates,
inconsistent categorical labels (multi-source EHR feeds), and invalid values.
"""
import pandas as pd

df = pd.read_csv("/home/claude/hospital-analytics-dashboard/data/hospital_admissions_raw.csv")
print(f"Raw record count: {len(df)}")

report = {}

# 1. Remove exact duplicate rows (simulating duplicate feed ingestion)
before = len(df)
df = df.drop_duplicates()
report["duplicates_removed"] = before - len(df)

# 2. Standardize gender labels across inconsistent EHR source formats
df["gender"] = df["gender"].replace({"M": "Male", "F": "Female"})

# 3. Handle missing insurance_type -> flag as "Unknown" rather than dropping
report["missing_insurance_filled"] = df["insurance_type"].isna().sum()
df["insurance_type"] = df["insurance_type"].fillna("Unknown")

# 4. Remove/correct invalid length_of_stay (negative values are data entry errors)
before = len(df)
invalid_los = df[df["length_of_stay"] < 0]
report["invalid_los_rows_removed"] = len(invalid_los)
df = df[df["length_of_stay"] >= 0]

# 5. Parse dates
df["admission_date"] = pd.to_datetime(df["admission_date"])
df["discharge_date"] = pd.to_datetime(df["discharge_date"])
df["admission_month"] = df["admission_date"].dt.to_period("M").astype(str)

# 6. Data validation checks (would normally be logged / alerted in production)
validation_errors = []
if (df["length_of_stay"] < 0).any():
    validation_errors.append("Negative length_of_stay values still present")
if (df["age"] < 0).any() or (df["age"] > 120).any():
    validation_errors.append("Age out of plausible range")
if df["total_charge"].isna().any():
    validation_errors.append("Missing total_charge values")

report["validation_errors"] = validation_errors if validation_errors else "None"
report["final_record_count"] = len(df)

df.to_csv("/home/claude/hospital-analytics-dashboard/data/hospital_admissions_clean.csv", index=False)

print("\n=== Data Cleaning Report ===")
for k, v in report.items():
    print(f"{k}: {v}")
