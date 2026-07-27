"""
Project Configuration
Hiring Intelligence ETL Pipeline
"""

from pathlib import Path


# PROJECT PATHS


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

RAW_DATA_DIR = DATA_DIR / "raw"
CLEAN_DATA_DIR = DATA_DIR / "cleaned"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
LOOKUP_DATA_DIR = DATA_DIR / "lookup"

SCRIPT_DIR = BASE_DIR / "scripts"

REPORT_DIR = BASE_DIR / "reports"

DASHBOARD_DIR = BASE_DIR / "dashboard"

NOTEBOOK_DIR = BASE_DIR / "notebooks"

LOG_DIR = BASE_DIR / "logs"


# INPUT FILES


RAW_JOB_FILE = RAW_DATA_DIR / "jobs_raw.csv"

SKILL_MAPPING_FILE = LOOKUP_DATA_DIR / "skill_mapping.csv"

DEPARTMENT_MAPPING_FILE = LOOKUP_DATA_DIR / "department_mapping.csv"

ROLE_MAPPING_FILE = LOOKUP_DATA_DIR / "role_category_mapping.csv"

CURRENCY_MAPPING_FILE = LOOKUP_DATA_DIR / "currency_mapping.csv"


# INTERMEDIATE OUTPUTS


CLEAN_DATA_FILE = CLEAN_DATA_DIR / "cleaned_jobs.csv"

TRANSFORMED_DATA_FILE = PROCESSED_DATA_DIR / "transformed_jobs.csv"

FEATURE_DATA_FILE = PROCESSED_DATA_DIR / "feature_engineered_jobs.csv"

SALARY_DATA_FILE = PROCESSED_DATA_DIR / "salary_processed_jobs.csv"

SKILL_DATA_FILE = PROCESSED_DATA_DIR / "skill_processed_jobs.csv"


# FINAL DATASET


FINAL_DATASET = PROCESSED_DATA_DIR / "job_market_analysis_final.csv"


# RANDOM SEED


RANDOM_STATE = 42

# GITHUB

USE_GITHUB = False

GITHUB_COMPANY_URL = (
    "https://raw.githubusercontent.com/"
    "saran41290/"
    "Hiring-Intelligence-ETL/main/"
    "config/greenhouse_companies.csv"
)