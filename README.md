# Hiring Intelligence ETL Automation Platform

An end-to-end **Data Analytics and ETL Automation Platform** that automatically collects live job postings from company career websites, transforms raw job data into an analytics-ready dataset, generates hiring intelligence, monitors pipeline executions, and presents business insights through an interactive Power BI dashboard.

The project integrates **Python, FastAPI, n8n, Power BI, REST APIs, Pandas, concurrent processing, monitoring, and Git/GitHub** to demonstrate a complete analytics workflow from data acquisition to business intelligence.

---

## Project Overview

Organizations publish thousands of job openings across their career portals, but this information is distributed across companies and is difficult to analyze collectively.

This project builds an automated hiring intelligence pipeline that:

- Collects live job postings from supported company career endpoints
- Validates companies before extraction
- Cleans and standardizes raw job data
- Extracts analytical features from job descriptions
- Produces an analytics-ready dataset
- Automates pipeline execution through n8n
- Uses asynchronous FastAPI orchestration for long-running ETL jobs
- Tracks current and historical pipeline health
- Generates hiring insights through Power BI

---

## Business Problem

Job-market information is highly fragmented across company career websites.

Manually collecting and analyzing these postings creates several problems:

- Data collection is time-consuming
- Job descriptions contain unstructured text
- Locations and job titles are inconsistent
- Skills and experience requirements are embedded inside descriptions
- Salary information appears in multiple formats and currencies
- Hiring trends are difficult to compare across companies
- Repeating the analysis requires rebuilding the dataset

The project solves this by creating a **repeatable and automated ETL workflow** that converts live job-posting data into structured hiring intelligence.

---

## Project Objectives

The project was designed around six analytical objectives:

1. **Analyze Hiring Trends Across Companies**
2. **Understand Workforce Demand by Role and Department**
3. **Evaluate Required Skills and Experience**
4. **Analyze Compensation and Employment Patterns**
5. **Identify Geographic Hiring Distribution**
6. **Generate Actionable Hiring Insights**

A secondary technical objective was to demonstrate **end-to-end ETL orchestration, automation, monitoring, and reporting**.

---

## Technology Stack

| Category              | Technology                                            |
| --------------------- | ----------------------------------------------------- |
| Programming           | Python 3.12                                           |
| Data Processing       | Pandas, NumPy                                         |
| Concurrent Extraction | ThreadPoolExecutor                                    |
| Data Collection       | Greenhouse Job Board API / supported career endpoints |
| API Orchestration     | FastAPI, Uvicorn                                      |
| Background Processing | FastAPI BackgroundTasks                               |
| Text Processing       | BeautifulSoup4, Regex, NLTK                           |
| Workflow Automation   | n8n                                                   |
| Monitoring            | Pandas, CSV-based metrics                             |
| Visualization         | Power BI Desktop                                      |
| Version Control       | Git, GitHub                                           |
| Development           | VS Code, Jupyter Notebook                             |

---

# System Architecture

```text
                    ┌──────────────────────┐
                    │   Schedule Trigger   │
                    │          or          │
                    │    Manual Trigger    │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │         n8n          │
                    │ Workflow Automation  │
                    └──────────┬───────────┘
                               │
                        POST /run-etl
                               │
                               ▼
                    ┌──────────────────────┐
                    │       FastAPI        │
                    │ Async Orchestration  │
                    └──────────┬───────────┘
                               │
                    Returns Task ID
                               │
                    Background Execution
                               ▼
                    ┌──────────────────────┐
                    │   run_pipeline.py    │
                    └──────────┬───────────┘
                               │
                               ▼
              ┌────────────────────────────────┐
              │          ETL PIPELINE          │
              │                                │
              │  1. Load Companies             │
              │           ↓                    │
              │  2. Validate Companies         │
              │           ↓                    │
              │  3. Scrape Jobs                │
              │           ↓                    │
              │  4. Clean Data                 │
              │           ↓                    │
              │  5. Feature Engineering        │
              └───────────────┬────────────────┘
                              │
                 ┌────────────┴────────────┐
                 │                         │
                 ▼                         ▼
        Analytics-Ready Data       Pipeline Monitoring
                                   │
                                   ├─ pipeline_metrics.csv
                                   └─ execution_history.csv
                 │
                 ▼
          ┌───────────────┐
          │   Power BI    │
          │   Dashboard   │
          └───────────────┘


n8n Status Monitoring:

POST /run-etl
      │
      ▼
Receive task_id
      │
      ▼
     Wait
      │
      ▼
GET /etl-status/{task_id}
      │
      ▼
Check Status
   ┌──┴───────────────┐
   │                  │
RUNNING          SUCCESS / FAILED
   │                  │
   └── Wait & Poll    ▼
                Conditional Branch
                   /          \
              SUCCESS        FAILED
                 │              │
                 ▼              ▼
           Success Email   Failure Email
```

The architecture is intentionally **asynchronous**.

FastAPI immediately returns a unique task ID instead of keeping the n8n HTTP request open while the complete ETL pipeline executes.

n8n subsequently polls the task-status endpoint until execution reaches a terminal state.

---

# ETL Pipeline

The ETL workflow is divided into five independent Python stages.

```text
Company Loading
      ↓
Company Validation
      ↓
Job Scraping
      ↓
Data Cleaning
      ↓
Feature Engineering
      ↓
Analytics-Ready Dataset
```

---

## 1. Company Loading

**Script**

```text
scripts/00_load_company_list.py
```

Responsibilities:

- Loads the configured company list
- Standardizes company identifiers
- Prepares companies for validation
- Separates configuration from extraction logic

---

## 2. Company Validation

**Script**

```text
scripts/01_validate_companies.py
```

Before attempting full extraction, companies are validated against supported career endpoints.

This prevents unnecessary requests to unavailable or invalid job boards.

The validation stage produces a verified list of companies that can proceed to extraction.

---

## 3. Job Scraping

**Script**

```text
scripts/02_scrape_jobs.py
```

The extraction layer collects live job postings from supported company career endpoints.

### Concurrent Extraction

Job extraction uses:

```python
ThreadPoolExecutor(max_workers=5)
```

Multiple companies can therefore be processed concurrently rather than sequentially.

Additional extraction controls include:

- Retry handling
- Courtesy delays
- Request timeout handling
- Per-company error isolation
- Standardized extraction schema
- Extraction summary generation

This significantly improves pipeline performance while maintaining controlled API usage.

---

## 4. Data Cleaning

**Script**

```text
scripts/03_clean_data.py
```

The cleaning stage transforms raw API responses into standardized analytical records.

Major operations include:

- Missing-value handling
- Duplicate detection
- Job ID validation
- Date standardization
- HTML removal
- Text normalization
- Location cleanup
- Job-title normalization
- Invalid-record handling

The resulting dataset becomes the input for feature engineering.

---

## 5. Feature Engineering

**Script**

```text
scripts/04_feature_engineering.py
```

Feature engineering converts unstructured job descriptions into analytical dimensions and measures.

### Skills

Detected skills include:

- Python
- SQL
- Excel
- Power BI
- Tableau
- AWS
- Azure
- GCP
- Docker
- Kubernetes
- Spark
- Hadoop
- Git

A `skill_count` feature measures the number of detected skills associated with each job.

### Experience

Experience requirements are extracted from job descriptions and standardized into:

```text
Entry Level
Mid Level
Senior Level
Leadership
Not Mentioned
```

### Compensation

Salary processing derives:

- Minimum salary
- Maximum salary
- Average salary
- Currency
- Salary availability
- Salary bands
- Normalized salary measures

### Employment Pattern

Derived fields include:

- Employment type
- Work mode
- Department
- Seniority
- Role category

### Geography

Location information is transformed into:

- Country
- Region
- Standardized location

### Education

Education requirements are extracted and classified into categories such as:

```text
PhD
MBA
Master's
Bachelor's
Diploma
Degree Required
Not Mentioned
```

### Time Features

Posting dates generate:

- Posting year
- Posting month
- Posting quarter

### Company Hiring Activity

Company-level job counts are calculated and used to derive hiring intensity:

```text
Very High
High
Medium
Low
```

---

# Data Quality & Validation

Data quality checks are performed throughout the pipeline.

Validation includes:

- Dataset shape validation
- Missing-value analysis
- Missing-value percentages
- Duplicate-row checks
- Duplicate job-ID checks
- Numerical summaries
- Categorical distributions
- Salary validity checks
- Experience validity checks
- Script return-code validation
- Pipeline success/failure validation

Invalid or unrealistic extracted values are converted to missing values rather than being treated as reliable analytical observations.

---

# FastAPI Asynchronous Orchestration

FastAPI provides the orchestration layer between n8n and the Python ETL pipeline.

## Start ETL

```http
POST /run-etl
```

Instead of waiting several minutes for the complete ETL pipeline to finish, FastAPI:

1. Generates a unique task ID
2. Registers the execution
3. Starts the ETL pipeline as a background task
4. Immediately returns the task ID

Example:

```json
{
    "success": true,
    "message": "ETL pipeline triggered in background",
    "task_id": "<uuid>",
    "status": "PENDING",
    "check_status_url": "/etl-status/<task_id>"
}
```

---

## Check ETL Status

```http
GET /etl-status/{task_id}
```

Possible states include:

```text
PENDING
RUNNING
SUCCESS
FAILED
```

The response can include:

- Start time
- End time
- Execution duration
- Total scripts
- Successful scripts
- Failed scripts
- Individual script results

---

## Execution History

```http
GET /etl-history
```

Provides the current API task audit trail.

> Current API task state is maintained in memory and resets when the FastAPI application restarts. Persistent task-state storage is included as a future enhancement.

---

# n8n Workflow Automation

n8n provides the workflow orchestration and scheduling layer.

The workflow supports both:

- **Scheduled execution**
- **Manual execution**

### Workflow

```text
Schedule / Manual Trigger
          ↓
POST /run-etl
          ↓
Receive task_id
          ↓
Wait
          ↓
GET /etl-status/{task_id}
          ↓
Evaluate Status
          ↓
RUNNING? ───── Yes ───→ Wait → Poll Again
          │
          No
          ↓
SUCCESS / FAILED
      ↙         ↘
Success         Failure
Email           Email
```

This approach prevents long-running synchronous HTTP requests and gives n8n visibility into pipeline execution.

---

# Pipeline Monitoring

The project maintains two monitoring datasets.

## `pipeline_metrics.csv`

Represents the **latest pipeline health snapshot**.

Typical metrics include:

- Pipeline status
- Execution runtime
- Successful scripts
- Failed scripts
- Processed jobs
- Company coverage
- Country coverage
- Salary availability
- Missing-value indicators
- Duplicate indicators

It answers:

> **What is the current health of the pipeline?**

---

## `execution_history.csv`

Maintains an **append-only historical record of pipeline executions**.

It supports analysis of:

- Execution dates
- Runtime trends
- Job-volume trends
- Success/failure history
- Company coverage changes
- Pipeline reliability

It answers:

> **How has the pipeline behaved over time?**

---


# Exploratory Data Analysis (Python)

Before developing the Power BI dashboard, **Exploratory Data Analysis (EDA)** was performed using Python to validate the transformed dataset, analyze hiring trends, verify engineered features, and uncover business insights.

Python was primarily used for statistical exploration and feature validation, while Power BI was used to transform the validated findings into an interactive business intelligence dashboard.

The EDA process helped answer the project's six primary business objectives.

---

## 1. Hiring Trends Across Companies

The company-wise hiring distribution identifies organizations with the highest recruitment activity.

<p align="center">
<img src="eda/company_hiring_distribution.png" width="900">
</p>

### Key Insights

- Stripe has the highest hiring volume.
- Hiring activity varies significantly across companies.
- A small number of companies contribute a large percentage of total openings.

---

## 2. Workforce Demand by Department

Department-wise analysis identifies which business functions are actively hiring.

<p align="center">
<img src="eda/department_distribution.png" width="900">
</p>

### Key Insights

- Sales and Engineering account for the largest hiring demand.
- Technical and customer-facing roles dominate the job market.
- Department distribution supports workforce planning analysis.

---

## 3. Experience Level Distribution

Experience requirements extracted from job descriptions were grouped into standardized categories.

<p align="center">
<img src="eda/experience_distribution.png" width="900">
</p>

### Key Insights

- Mid-Level positions dominate hiring.
- Senior-Level positions are also highly represented.
- Entry-Level opportunities represent a comparatively smaller share.

---

## 4. Most Demanded Skills

Skill extraction was performed using regex-based feature engineering on job descriptions.

<p align="center">
<img src="eda/top_skills.png" width="900">
</p>

### Key Insights

- Excel
- AWS
- Python
- SQL
- Azure
- GCP

are among the most frequently requested technical skills.

---

## 5. Salary Distribution

Salary information was extracted wherever compensation data was available.

<p align="center">
<img src="eda/salary_distribution.png" width="900">
</p>

### Key Insights

- Most salaries fall between **$150K–$200K**.
- Leadership positions generally offer higher compensation.
- Salary information is available only for a subset of job postings.

---

## 6. Geographic Hiring Distribution

Hiring demand was analyzed across multiple countries and regions.

<p align="center">
<img src="eda/country_distribution.png" width="900">
</p>

### Key Insights

- Hiring activity spans **45 countries**.
- Global hiring demand is concentrated in a limited number of countries.
- Geographic analysis highlights regional recruitment patterns.

---

## Validation of Power BI Dashboard

The insights identified during Python exploratory analysis were subsequently reproduced in the Power BI dashboard using the same analytics-ready dataset.

Python was primarily used for statistical analysis and feature validation, whereas Power BI provides interactive filtering, cross-dimensional exploration, and executive-level business reporting.

This ensures consistency between the analytical findings and the final dashboard presented to business users.

---

# Power BI Dashboard

The Power BI dashboard transforms the final analytics-ready dataset into interactive hiring intelligence across three analytical pages.

The dashboard supports filtering by dimensions such as **Company, Department, Country, Work Mode, and Posting Year**.

---

## Page 1 — Executive Hiring Overview

This page provides a high-level view of overall hiring activity across companies, departments, locations, and work modes.

<p align="center">
  <img src="notebooks/dashboard1.png" alt="Executive Hiring Overview Dashboard" width="900">
</p>

### Key Insights

- **4,524 job postings** analyzed across **30 companies** and **45 countries**
- Stripe leads hiring volume with approximately **490 job postings**
- **Sales** is the largest department with approximately **1,198 jobs**
- **Engineering** follows with approximately **1,122 jobs**
- Remote opportunities represent approximately **37.82%** of analyzed postings
- June shows the highest represented monthly hiring volume
- Salary information is available for **2,046 jobs (45.23%)**

---

## Page 2 — Talent Analytics

This page analyzes workforce demand based on **skills, experience, seniority, education, and departmental requirements**.

<p align="center">
  <img src="notebooks/dashboard2.png" alt="Talent Analytics Dashboard" width="900">
</p>

### Key Insights

- **Mid-level roles** account for approximately **1,550 jobs**
- **Senior-level roles** account for approximately **1,473 jobs**
- Average extracted experience requirement is approximately **6.7 years**
- Excel, AWS, Python, SQL, Azure, and GCP are among the most frequently detected skills
- Engineering demonstrates strong demand for technical and cloud-related skills
- Education extraction enables comparison of qualification requirements across roles

---

## Page 3 — Compensation & Geographic Insights

This page examines **salary patterns, salary bands, departmental compensation, geographic hiring distribution, and country-level differences**.

<p align="center">
  <img src="notebooks/dashboard3.png" alt="Compensation and Geographic Insights Dashboard" width="900">
</p>

### Key Insights

For job postings containing extractable salary information:

- Average salary is approximately **$195K**
- Median salary is approximately **$189K**
- Displayed salary range is approximately **$11.5K–$520K**
- Executive Leadership has the highest displayed departmental average
- The **$150K–$200K** salary band contains the largest number of salary-reporting jobs
- Geographic analysis highlights differences in hiring volume and compensation across countries

> **Note:** Compensation findings are based only on postings containing extractable salary information and should not be interpreted as representative of all 4,524 jobs.

---

# Project Structure

```text
Hiring-Intelligence-ETL/
│
├── config/
│   ├── __init__.py
│   ├── config.py
│   └── logging_config.py
│
├── dashboard/
│
├── data/
│   ├── cleaned/
│   ├── lookup/
│   ├── processed/
│   └── raw/
│
├── logs/
│
├── monitoring/
│   ├── pipeline_metrics.csv
│   └── execution_history.csv
│
├── n8n/
│
├── notebooks/
│
├── reports/
│
├── scripts/
│   ├── 00_load_company_list.py
│   ├── 01_validate_companies.py
│   ├── 02_scrape_jobs.py
│   ├── 03_clean_data.py
│   └── 04_feature_engineering.py
│
├── utils/
│
├── api.py
├── main.py
├── run_pipeline.py
├── requirements.txt
├── README.md
└── .gitignore
```

---

# How to Run the Project

## 1. Clone Repository

```bash
git clone <YOUR-GITHUB-REPOSITORY-URL>
cd Hiring-Intelligence-ETL
```

---

## 2. Create Virtual Environment

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Run ETL by calling main.py

```bash
python main.py
```

The master pipeline executes:

```text
00_load_company_list.py
        ↓
01_validate_companies.py
        ↓
02_scrape_jobs.py
        ↓
03_clean_data.py
        ↓
04_feature_engineering.py
```

---

## 5. Start FastAPI

```bash
uvicorn api:app --reload
```

The API is then available locally.

Use the FastAPI Swagger interface to test:

```text
POST /run-etl
GET  /etl-status/{task_id}
GET  /etl-history
```

---

## 6. Start n8n

Start your local n8n instance and open/import the Hiring Intelligence ETL workflow.

The workflow can then be executed using:

- Manual Trigger
- Schedule Trigger

For scheduled local execution, the following must remain running:

```text
Computer
   +
FastAPI
   +
n8n
```

---

## 7. Refresh Power BI

After successful ETL completion:

1. Open the Power BI Desktop project
2. Refresh the dataset
3. Validate row counts and refresh status
4. Review updated dashboard insights

---

# Challenges & Solutions

| Challenge                             | Solution                                                  |
| ------------------------------------- | --------------------------------------------------------- |
| Inconsistent HTML job descriptions    | BeautifulSoup and text normalization                      |
| Different role terminology            | Lookup mappings and regex classification                  |
| Different skill terminology           | Skill dictionary and regex extraction                     |
| Ambiguous experience requirements     | Multiple extraction patterns and validity rules           |
| Multiple salary formats               | Salary-range parsing and standardization                  |
| Multiple currencies                   | Currency detection and normalization                      |
| Inconsistent locations                | Location cleaning and geographic mapping                  |
| n8n Execute Command unavailable       | FastAPI integration layer                                 |
| Long-running synchronous HTTP request | Asynchronous background execution with UUID task tracking |
| Need to determine ETL completion      | n8n polling through`/etl-status/{task_id}`              |
| Pipeline failure visibility           | Conditional branches and email alerts                     |
| Current pipeline-health monitoring    | `pipeline_metrics.csv`                                  |
| Historical pipeline monitoring        | `execution_history.csv`                                 |

---

# Limitations

Current limitations include:

- FastAPI task state is stored in memory
- Task state is lost when the API process restarts
- Local scheduling requires the host computer to remain running
- n8n and FastAPI must both remain available for scheduled execution
- External career APIs can change
- Salary analysis is limited to jobs containing extractable salary information
- Text extraction depends on patterns present in job descriptions
- Power BI Desktop refresh remains a local/manual operation

---

# Future Enhancements

### Persistent Task Storage

Move FastAPI task state from memory to:

- SQLite
- PostgreSQL
- Redis

This would preserve task history across API restarts.

### Webhook-Based Completion

Replace periodic n8n polling with webhook/callback-based completion notifications.

### Database-Based Monitoring

Replace CSV monitoring files with persistent database tables for more scalable pipeline observability.

### Dockerization

Containerize:

```text
FastAPI
ETL pipeline
n8n
```

to simplify deployment and environment management.

### Cloud Deployment

Deploy the ETL and API services to cloud infrastructure so scheduled execution does not depend on a local computer remaining online.

### Dynamic Currency Conversion

Integrate a live foreign-exchange API for dynamic salary normalization.

### Automated Power BI Refresh

Move the dashboard to Power BI Service and trigger dataset refresh automatically after successful ETL execution.

### CI/CD

Add automated:

- Unit testing
- Data-quality testing
- Deployment checks
- GitHub Actions

### Advanced Monitoring

Introduce:

- Structured application logs
- Pipeline failure diagnostics
- Alert severity
- Runtime anomaly detection
- Historical performance dashboards

---

# Key Project Outcomes

The project successfully demonstrates:

- Live job-data acquisition
- Concurrent API extraction
- Modular Python ETL development
- Data cleaning and validation
- Extensive feature engineering
- Hiring-market exploratory analysis
- Asynchronous API orchestration
- Workflow automation
- Scheduled ETL execution
- Pipeline monitoring
- Success/failure notifications
- Interactive Power BI reporting
- Git-based project management

---

# Conclusion

The **Hiring Intelligence ETL Automation Platform** demonstrates a complete analytics workflow rather than a standalone analysis notebook.

It integrates:

**Live Data Acquisition → Concurrent Extraction → ETL → Feature Engineering → Asynchronous API Orchestration → n8n Automation → Monitoring → Power BI**

The resulting platform transforms fragmented job-posting information into structured hiring intelligence while providing repeatable execution, monitoring, and business reporting.

The project demonstrates practical skills across **Data Analytics, ETL Development, API Integration, Workflow Automation, Business Intelligence, Data Quality, and Pipeline Monitoring**.

---

## Author

**Saranya D**
Data Analyst

**Core Skills:** Python | SQL | Power BI | Excel | ETL | Data Analysis | REST API | n8n | Git
