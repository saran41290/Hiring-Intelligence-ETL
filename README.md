# Hiring Intelligence ETL Automation Platform

## Objective

Automate job data collection,
cleaning,
feature engineering,
monitoring,
and dashboard generation.

---

## Tech Stack

* **Core Engine**: Python 3.12, Pandas, NumPy
* **API Gateway**: FastAPI, Uvicorn (v2.0.0 Asynchronous Task Engine)
* **Concurrent Ingestion**: Python `concurrent.futures.ThreadPoolExecutor`
* **Text Preprocessing**: BeautifulSoup4, HTML Unescape, NLTK, Regular Expressions (`re`)
* **Workflow Automation**: n8n (Schedule Triggers, Polling Loops, Email Notifications)
* **Analytics & Visualization**: Power BI Desktop
* **Monitoring & History**: Automated Key-Value Metrics & Append-Only Execution Logs (CSV)

---

## Architecture

n8n Workflow (Schedule / Manual) ↓ POST /run-etl (FastAPI v2.0.0) ──→ Returns 200 OK & task_id (Status: PENDING) ↓ ↓ GET /etl-status/{task_id} (Polling) Launches BackgroundTask ↓ ↓ Status: SUCCESS / FAILED run_pipeline.py (Master Orchestrator) ↓ ↓ n8n IF Node ETL Pipeline Stages (00 → 04) ├── SUCCESS ──→ Send Email Notification └── FAILED ──→ Send Alert Email Notification ↓ Generated Output Files: - processed_jobs.csv - pipeline_metrics.csv (28 KPIs) - execution_history.csv (Append-only) ↓ Power BI Hiring Intelligence Dashboard

---

---

## ETL Pipeline Stages

1. **`00_load_company_list.py`**: Loads candidate companies from local configuration or GitHub remote repository.
2. **`01_validate_companies.py`**: Validates active Greenhouse API endpoints prior to scraping.
3. **`02_scrape_jobs.py`**: Concurrent job extraction using **5 parallel worker threads** (`ThreadPoolExecutor`) with automatic retry handling.
4. **`03_clean_data.py`**: Removes duplicates, parses UTC timestamps, strips HTML tags, and cleans blank records.
5. **`04_feature_engineering.py`**: Extracts skills, experience levels, salary ranges, employment types, work modes, departments, seniorities, and countries.

## Monitoring

pipeline_metrics.csv

execution_history.csv

---

## Dashboard

Hiring Analytics

ETL Monitoring

---

## Future Improvements

Scheduler

Cloud Deployment

Email Notifications

Containerization

CI/CD
