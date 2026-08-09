-- ============================================================
-- Hospital Operations & Patient Outcomes Analytics
-- KPI Queries (SQLite syntax; portable to SQL Server/Snowflake/Postgres)
-- ============================================================

-- 1. Monthly Patient Volume
SELECT
    admission_month,
    COUNT(*) AS patient_volume
FROM admissions
GROUP BY admission_month
ORDER BY admission_month;


-- 2. 30-Day Readmission Rate by Department
SELECT
    department,
    COUNT(*) AS total_admissions,
    SUM(CASE WHEN readmitted_30d = 1 THEN 1 ELSE 0 END) AS readmissions,
    ROUND(100.0 * SUM(CASE WHEN readmitted_30d = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS readmission_rate_pct
FROM admissions
GROUP BY department
ORDER BY readmission_rate_pct DESC;


-- 3. Average Length of Stay (LOS) by Department
SELECT
    department,
    ROUND(AVG(length_of_stay), 2) AS avg_los_days,
    MIN(length_of_stay) AS min_los,
    MAX(length_of_stay) AS max_los
FROM admissions
GROUP BY department
ORDER BY avg_los_days DESC;


-- 4. Revenue Cycle: Total & Average Charges by Insurance Type
SELECT
    insurance_type,
    COUNT(*) AS admissions,
    ROUND(SUM(total_charge), 2) AS total_charges,
    ROUND(AVG(total_charge), 2) AS avg_charge_per_admission
FROM admissions
GROUP BY insurance_type
ORDER BY total_charges DESC;


-- 5. High-Risk Readmission Segment: Age 65+ patients with short stays (<=2 days)
SELECT
    department,
    COUNT(*) AS at_risk_patients,
    ROUND(100.0 * SUM(CASE WHEN readmitted_30d = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS readmission_rate_pct
FROM admissions
WHERE age >= 65 AND length_of_stay <= 2
GROUP BY department
ORDER BY readmission_rate_pct DESC;


-- 6. Month-over-Month Patient Volume Trend with Growth %
WITH monthly AS (
    SELECT admission_month, COUNT(*) AS volume
    FROM admissions
    GROUP BY admission_month
)
SELECT
    admission_month,
    volume,
    ROUND(100.0 * (volume - LAG(volume) OVER (ORDER BY admission_month))
        / LAG(volume) OVER (ORDER BY admission_month), 2) AS mom_growth_pct
FROM monthly
ORDER BY admission_month;


-- 7. Top Diagnoses Driving Length of Stay
SELECT
    diagnosis,
    department,
    COUNT(*) AS cases,
    ROUND(AVG(length_of_stay), 2) AS avg_los
FROM admissions
GROUP BY diagnosis, department
ORDER BY avg_los DESC
LIMIT 10;
