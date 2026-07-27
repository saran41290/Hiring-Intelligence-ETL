from pathlib import Path
from datetime import datetime
import pandas as pd


def generate_pipeline_metrics(
    execution_time,
    pipeline_status,
    processed_file,
    total_scripts,
    successful_scripts,
    failed_scripts,
):
    processed_file = Path(processed_file).resolve()

    # Default values in case file is missing/empty/pipeline failed early
    jobs_count = 0
    cols_count = 0
    companies_count = 0
    countries_count = 0
    regions_count = 0
    departments_count = 0
    role_cats_count = 0
    emp_types_count = 0

    remote_jobs = 0
    hybrid_jobs = 0
    onsite_jobs = 0

    avg_salary = 0.0
    salary_available_count = 0
    missing_salary_count = 0
    avg_experience = 0.0
    avg_skill_count = 0.0
    duplicate_jobs = 0

    top_company = "N/A"
    top_country = "N/A"
    top_department = "N/A"
    top_role_category = "N/A"

    # Process metrics if processed file exists and is not empty
    if processed_file.exists() and processed_file.stat().st_size > 0:
        try:
            df = pd.read_csv(processed_file)

            if not df.empty:
                jobs_count = len(df)
                cols_count = len(df.columns)

                companies_count = df["Company"].nunique() if "Company" in df else 0
                countries_count = df["Country"].nunique() if "Country" in df else 0
                regions_count = df["Region"].nunique() if "Region" in df else 0
                departments_count = df["Department"].nunique() if "Department" in df else 0
                role_cats_count = df["Role_Category"].nunique() if "Role_Category" in df else 0
                emp_types_count = df["Employment_Type"].nunique() if "Employment_Type" in df else 0

                if "Work_Mode" in df:
                    remote_jobs = (df["Work_Mode"] == "Remote").sum()
                    hybrid_jobs = (df["Work_Mode"] == "Hybrid").sum()
                    onsite_jobs = (df["Work_Mode"] == "Onsite").sum()

                if "Salary_Available" in df:
                    salary_avail_series = df["Salary_Available"].astype(str).str.strip().str.lower()
                    salary_available_count = (salary_avail_series == "yes").sum()
                    missing_salary_count = (salary_avail_series == "no").sum()

                if "Salary_Avg" in df:
                    avg_salary = round(pd.to_numeric(df["Salary_Avg"], errors="coerce").mean(), 2)
                    if pd.isna(avg_salary):
                        avg_salary = 0.0

                if "Experience_Years" in df:
                    avg_experience = round(pd.to_numeric(df["Experience_Years"], errors="coerce").mean(), 2)
                    if pd.isna(avg_experience):
                        avg_experience = 0.0

                if "Skill_Count" in df:
                    avg_skill_count = round(pd.to_numeric(df["Skill_Count"], errors="coerce").mean(), 2)
                    if pd.isna(avg_skill_count):
                        avg_skill_count = 0.0

                if "Job_ID" in df:
                    duplicate_jobs = df["Job_ID"].duplicated().sum()

                # Safe Top Value extraction
                if "Company" in df and not df["Company"].dropna().empty:
                    top_company = df["Company"].value_counts().idxmax()
                if "Country" in df and not df["Country"].dropna().empty:
                    top_country = df["Country"].value_counts().idxmax()
                if "Department" in df and not df["Department"].dropna().empty:
                    top_department = df["Department"].value_counts().idxmax()
                if "Role_Category" in df and not df["Role_Category"].dropna().empty:
                    top_role_category = df["Role_Category"].value_counts().idxmax()

        except Exception as e:
            print(f"Warning: Failed to parse processed dataset for metrics: {e}")

    # Build metric tuples
    metrics = [
        ["Run Timestamp", datetime.now().strftime("%Y-%m-%d %H:%M:%S")],
        ["Pipeline Status", pipeline_status],
        ["Execution Time (sec)", round(execution_time, 2)],
        ["Total Scripts", total_scripts],
        ["Successful Scripts", successful_scripts],
        ["Failed Scripts", failed_scripts],
        ["Jobs Processed", jobs_count],
        ["Columns", cols_count],
        ["Companies", companies_count],
        ["Countries", countries_count],
        ["Regions", regions_count],
        ["Departments", departments_count],
        ["Role Categories", role_cats_count],
        ["Employment Types", emp_types_count],
        ["Remote Jobs", remote_jobs],
        ["Hybrid Jobs", hybrid_jobs],
        ["Onsite Jobs", onsite_jobs],
        ["Average Salary (USD)", avg_salary],
        ["Salary Available", salary_available_count],
        ["Missing Salary", missing_salary_count],
        ["Average Experience", avg_experience],
        ["Average Skill Count", avg_skill_count],
        ["Duplicate Jobs", duplicate_jobs],
        ["Top Hiring Company", top_company],
        ["Top Country", top_country],
        ["Top Department", top_department],
        ["Top Role Category", top_role_category],
        ["Generated Dataset", processed_file.name],
    ]

    metrics_df = pd.DataFrame(metrics, columns=["Metric", "Value"])

    # Determine monitoring directory safely
    project_root = processed_file.parents[2] if len(processed_file.parents) > 2 else processed_file.parent
    output = project_root / "monitoring" / "pipeline_metrics.csv"
    output.parent.mkdir(parents=True, exist_ok=True)

    metrics_df.to_csv(output, index=False)
    print(f"\nPipeline metrics saved to {output}")
