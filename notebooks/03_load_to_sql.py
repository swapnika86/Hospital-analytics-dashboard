"""
Load cleaned data into a SQL database (SQLite for portability -
same SQL logic works on SQL Server / Snowflake / Postgres with minor syntax changes).
"""
import pandas as pd
import sqlite3

df = pd.read_csv("/home/claude/hospital-analytics-dashboard/data/hospital_admissions_clean.csv")

conn = sqlite3.connect("/home/claude/hospital-analytics-dashboard/data/hospital_analytics.db")
df.to_sql("admissions", conn, if_exists="replace", index=False)

conn.execute("CREATE INDEX IF NOT EXISTS idx_dept ON admissions(department);")
conn.execute("CREATE INDEX IF NOT EXISTS idx_month ON admissions(admission_month);")
conn.commit()

cur = conn.execute("SELECT COUNT(*) FROM admissions;")
print(f"Loaded {cur.fetchone()[0]} rows into admissions table (hospital_analytics.db)")

conn.close()
