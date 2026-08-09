"""
Execute the KPI SQL queries against the database and export results
as JSON so they can power the interactive dashboard.
"""
import sqlite3
import pandas as pd
import json

conn = sqlite3.connect("/home/claude/hospital-analytics-dashboard/data/hospital_analytics.db")

def q(sql):
    return pd.read_sql_query(sql, conn)

monthly_volume = q("""
    SELECT admission_month, COUNT(*) AS patient_volume
    FROM admissions GROUP BY admission_month ORDER BY admission_month;
""")

readmission_by_dept = q("""
    SELECT department, COUNT(*) AS total_admissions,
           SUM(CASE WHEN readmitted_30d = 1 THEN 1 ELSE 0 END) AS readmissions,
           ROUND(100.0 * SUM(CASE WHEN readmitted_30d = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS readmission_rate_pct
    FROM admissions GROUP BY department ORDER BY readmission_rate_pct DESC;
""")

los_by_dept = q("""
    SELECT department, ROUND(AVG(length_of_stay), 2) AS avg_los_days
    FROM admissions GROUP BY department ORDER BY avg_los_days DESC;
""")

charges_by_insurance = q("""
    SELECT insurance_type, COUNT(*) AS admissions,
           ROUND(SUM(total_charge), 2) AS total_charges,
           ROUND(AVG(total_charge), 2) AS avg_charge_per_admission
    FROM admissions GROUP BY insurance_type ORDER BY total_charges DESC;
""")

top_diagnoses = q("""
    SELECT diagnosis, department, COUNT(*) AS cases, ROUND(AVG(length_of_stay), 2) AS avg_los
    FROM admissions GROUP BY diagnosis, department ORDER BY avg_los DESC LIMIT 10;
""")

overall = q("""
    SELECT
        COUNT(*) AS total_admissions,
        ROUND(AVG(length_of_stay), 2) AS avg_los,
        ROUND(100.0 * SUM(CASE WHEN readmitted_30d = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS overall_readmission_rate,
        ROUND(SUM(total_charge), 2) AS total_charges
    FROM admissions;
""")

output = {
    "kpi_summary": overall.to_dict(orient="records")[0],
    "monthly_volume": monthly_volume.to_dict(orient="records"),
    "readmission_by_dept": readmission_by_dept.to_dict(orient="records"),
    "los_by_dept": los_by_dept.to_dict(orient="records"),
    "charges_by_insurance": charges_by_insurance.to_dict(orient="records"),
    "top_diagnoses": top_diagnoses.to_dict(orient="records"),
}

with open("/home/claude/hospital-analytics-dashboard/dashboard/kpi_data.json", "w") as f:
    json.dump(output, f, indent=2)

print("KPI summary:", output["kpi_summary"])
print("\nExported dashboard/kpi_data.json")
conn.close()
