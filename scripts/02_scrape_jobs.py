import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd
import requests

from config.config import (
    LOOKUP_DATA_DIR,
    RAW_DATA_DIR
)
from config.logging_config import logger

# Constants
API_URL = "https://boards-api.greenhouse.io/v1/boards/{}/jobs?content=true"
TIMEOUT = 20
MAX_RETRIES = 3
MAX_WORKERS = 5  # Number of parallel worker threads (5-10 is safe for Greenhouse API)


def load_validated_companies():
    """
    Load the validated Greenhouse company list.
    """
    logger.info("Reading validated company list...")
    input_file = LOOKUP_DATA_DIR / "validated_greenhouse_companies.csv"

    company_df = pd.read_csv(input_file)

    required_columns = ["company"]
    missing_columns = [col for col in required_columns if col not in company_df.columns]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    company_df = company_df.drop_duplicates()
    company_df = company_df.dropna(subset=["company"])
    company_df["company"] = company_df["company"].astype(str).str.strip()

    logger.info(f"Loaded {len(company_df)} validated companies.")
    return company_df


def fetch_company_jobs(company):
    """
    Fetch all published jobs for a single Greenhouse company.
    Executes inside worker thread.
    """
    url = API_URL.format(company)

    for attempt in range(MAX_RETRIES):
        try:
            logger.info(f"Fetching jobs for '{company}'...")
            response = requests.get(url, timeout=TIMEOUT)

            if response.status_code == 200:
                data = response.json()
                jobs = data.get("jobs", [])
                logger.info(f"✓ {company} : {len(jobs)} jobs collected.")
                
                # Short rate-limit courtesy sleep per thread
                time.sleep(0.2)
                return company, jobs

            elif response.status_code == 404:
                logger.warning(f"✗ {company} : Board not found (HTTP 404).")
                return company, []

            else:
                logger.warning(f"✗ {company} : HTTP {response.status_code}")
                return company, []

        except requests.RequestException as error:
            logger.warning(
                f"{company} : Retry {attempt + 1}/{MAX_RETRIES} failed ({error})"
            )
            time.sleep(1)

    logger.error(f"{company} : Failed after {MAX_RETRIES} retries.")
    return company, []


def scrape_jobs(company_df):
    """
    Scrape jobs concurrently for all validated Greenhouse companies.
    Uses ThreadPoolExecutor to run multiple HTTP requests in parallel.
    """
    logger.info(f"Starting concurrent job scraping using {MAX_WORKERS} worker threads...")

    all_jobs = []
    running_total = 0
    companies = company_df["company"].tolist()
    total_companies = len(companies)
    processed_count = 0

    # ThreadPoolExecutor manages thread lifecycle automatically
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        # Submit all company scraping tasks to the thread pool
        future_to_company = {
            executor.submit(fetch_company_jobs, company): company 
            for company in companies
        }

        # Process results as worker threads complete (out of order completion is fine)
        for future in as_completed(future_to_company):
            processed_count += 1
            company = future_to_company[future]
            
            try:
                comp_name, jobs = future.result()
                
                if jobs:
                    running_total += len(jobs)
                    logger.info(
                        f"[{processed_count}/{total_companies}] {comp_name}: "
                        f"{len(jobs)} jobs | Running Total: {running_total}"
                    )

                    for job in jobs:
                        all_jobs.append({
                            "Company": comp_name,
                            "Job_ID": job.get("id"),
                            "Job_Title": job.get("title"),
                            "Location": job.get("location", {}).get("name"),
                            "Updated_Date": job.get("updated_at"),
                            "Job_URL": job.get("absolute_url"),
                            "Description": job.get("content")
                        })
                else:
                    logger.info(f"[{processed_count}/{total_companies}] {comp_name}: 0 jobs collected.")

            except Exception as exc:
                logger.error(f"Error scraping {company}: {exc}")

    raw_jobs_df = pd.DataFrame(all_jobs)

    logger.info(f"Total jobs collected : {len(raw_jobs_df)}")
    logger.info(f"Total companies processed : {total_companies}")

    return raw_jobs_df


def save_raw_jobs(raw_jobs_df):
    """
    Save scraped jobs dataset to CSV.
    """
    logger.info("Saving raw jobs dataset...")
    output_file = RAW_DATA_DIR / "raw_jobs.csv"
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    raw_jobs_df.to_csv(
        output_file,
        index=False,
        encoding="utf-8-sig"
    )

    logger.info(f"Saved {len(raw_jobs_df)} jobs to '{output_file.name}'.")
    return output_file


def main():
    """
    Main execution pipeline for job scraping.
    """
    start_time = time.time()
    logger.info("--" * 10 + " STEP 02 : SCRAPE JOBS - STARTED " + "--" * 10)

    try:
        company_df = load_validated_companies()
        raw_jobs_df = scrape_jobs(company_df)
        output_file = save_raw_jobs(raw_jobs_df)

        execution_time = round(time.time() - start_time, 2)

        logger.info("--" * 10 + " STEP 02 COMPLETED SUCCESSFULLY " + "--" * 10)
        logger.info(f"Companies Processed : {len(company_df)}")
        logger.info(f"Jobs Scraped        : {len(raw_jobs_df)}")
        logger.info(f"Output File         : {output_file}")
        logger.info(f"Execution Time      : {execution_time} seconds")

    except Exception as error:
        logger.exception(f"STEP 02 FAILED : {error}")
        raise


if __name__ == "__main__":
    main()
