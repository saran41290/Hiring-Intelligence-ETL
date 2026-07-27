
# Hiring Intelligence ETL Automation Platform

## Objective

Automate job data collection,
cleaning,
feature engineering,
monitoring,
and dashboard generation.

---

## Tech Stack

Python

FastAPI

Pandas

BeautifulSoup

SQLite

Power BI

n8n

REST API

---

## Architecture

n8n

↓

FastAPI

↓

run_pipeline.py

↓

5 ETL Scripts

↓

processed_jobs.csv

↓

pipeline_metrics.csv

↓

execution_history.csv

↓

Power BI

---

## ETL Stages

00 Load Companies

01 Validate Companies

02 Scrape Jobs

03 Clean Data

04 Feature Engineering

---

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
