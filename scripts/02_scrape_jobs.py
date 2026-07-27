# required imports
import time

import pandas as pd
import requests

from config.config import (
    LOOKUP_DATA_DIR,
    RAW_DATA_DIR
)


from config.logging_config import logger

# Constants used
API_URL = "https://boards-api.greenhouse.io/v1/boards/{}/jobs?content=true"

TIMEOUT = 20

MAX_RETRIES = 3

def load_validated_companies():
    """
    Load the validated Greenhouse company list.    
    1. Read validated_greenhouse_companies.csv.
    2. Validate required columns.
    3. Remove duplicate companies.
    4. Remove blank company names.
    5. Return a clean dataframe.

    Returns a pandas.DataFrame containing validated company names.
    """

    logger.info("Reading validated company list...")

    input_file = LOOKUP_DATA_DIR / "validated_greenhouse_companies.csv"

    # Read input CSV
    company_df = pd.read_csv(input_file)

    # Validate schema
    required_columns = ["company"]

    missing_columns = [
        column
        for column in required_columns
        if column not in company_df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Remove duplicate companies
    company_df = company_df.drop_duplicates()

    # Remove blank company names
    company_df = company_df.dropna(subset=["company"])

    company_df["company"] = (
        company_df["company"]
        .astype(str)
        .str.strip()
    )

    logger.info(
        f"Loaded {len(company_df)} validated companies."
    )

    return company_df

def fetch_company_jobs(company):
    """
    Fetch all published jobs for a single Greenhouse company.
    1. Build the Greenhouse API URL with input board token
    2. Send an HTTP GET request.
    3. Retry temporary failures.
    4. Validate the response.
    5. Extract the jobs list.
    6. Return the raw jobs.
    Returns
    list  of job dictionaries returned by the API.
    Returns an empty list if no jobs are found or the request fails.
    """

    # Build Greenhouse API URL
    url = API_URL.format(company)
   
    # Retry API call in case of temporary failures
    for attempt in range(MAX_RETRIES):

        try:

            logger.info(f"Fetching jobs for '{company}'...")

            response = requests.get(
                url,
                timeout=TIMEOUT
            )

            # Request successful
            if response.status_code == 200:

                data = response.json()

                jobs = data.get("jobs", [])

                logger.info(
                    f"{company} : {len(jobs)} jobs collected."
                )

                # Be polite to the API server
                time.sleep(1)

                return jobs

            # Company board not found
            elif response.status_code == 404:

                logger.warning(
                    f"{company} : Board not found."
                )

                return []

            # Unexpected HTTP response
            else:

                logger.warning(
                    f"{company} : HTTP {response.status_code}"
                )

                return []

        except requests.RequestException as error:

            logger.warning(
                f"{company} : Retry "
                f"{attempt + 1}/{MAX_RETRIES} failed "
                f"({error})"
            )

            # Wait before retrying
            time.sleep(2)

    logger.error(
        f"{company} : Failed after {MAX_RETRIES} retries."
    )

    return []
def scrape_jobs(company_df):
    """
    Scrape jobs for all validated Greenhouse companies input company_df
    1. Iterate through each validated company.
    2. Fetch all jobs for that company.
    3. Extract required fields from each job.
    4. Append each job to a master list.
    5. Convert the list into a DataFrame.
    6. Return the DataFrame.
    Returns pandas.DataFrame containing all scraped jobs.
    """

    logger.info("Starting job scraping...")

    all_jobs = []
    
    running_total = 0

    total_companies = len(company_df)

    for index, company in enumerate(company_df["company"], start=1):

        logger.info(
            f"Processing company "
            f"{index}/{total_companies} : {company}"
        )

        # Fetch all jobs for the current company
        jobs = fetch_company_jobs(company)

        # Skip companies with no published jobs
        if not jobs:
            continue
        
        # Update running total
        running_total += len(jobs)

        logger.info(f"{company}: {len(jobs)} jobs | Running Total: {running_total}")
       
        
        # Extract required fields from every job
        for job in jobs:

            all_jobs.append({

                "Company": company,

                "Job_ID": job.get("id"),

                "Job_Title": job.get("title"),

                "Location": (
                    job.get("location", {})
                    .get("name")
                ),

                "Updated_Date": job.get("updated_at"),

                "Job_URL": job.get("absolute_url"),

                "Description": job.get("content")

            })

    # Convert the collected jobs into a DataFrame
    raw_jobs_df = pd.DataFrame(all_jobs)

    logger.info(
        f"Total jobs collected : {len(raw_jobs_df)}"
    )

    logger.info(
        f"Total companies processed : {total_companies}"
    )

    return raw_jobs_df

def save_raw_jobs(raw_jobs_df):
    """
    Save the scraped jobs dataset to the raw data folder.
    1. Create the output file path.
    2. Save the DataFrame as a CSV file.
    3. Log the save operation.
    4. Return the output file path.
    Returns  pathlib.Path to the saved CSV file.
    """

    logger.info("Saving raw jobs dataset...")

    output_file = RAW_DATA_DIR / "raw_jobs.csv"

    # Save the DataFrame as a CSV file
    raw_jobs_df.to_csv(
        output_file,
        index=False,
        encoding="utf-8-sig"
    )

    logger.info(
        f"Saved {len(raw_jobs_df)} jobs to "
        f"'{output_file.name}'."
    )

    return output_file

def main():
    """
    Execute the job scraping ETL pipeline.

    Workflow
    --------
    1. Start execution timer.
    2. Load validated companies.
    3. Scrape jobs from Greenhouse.
    4. Save the raw jobs dataset.
    5. Log execution summary.
    """

    start_time = time.time()

   
    logger.info("--"*10+"STEP 02 : SCRAPE JOBS - STARTED"+"--"*10)
   
    try:

        # Load validated companies
        company_df = load_validated_companies()

        # Scrape jobs
        raw_jobs_df = scrape_jobs(company_df)

        # Save raw dataset
        output_file = save_raw_jobs(raw_jobs_df)

        execution_time = round(
            time.time() - start_time,
            2
        )

       
        logger.info("--"*10+"STEP 02 COMPLETED SUCCESSFULLY"+"--"*10)
        logger.info(f"Companies Processed : {len(company_df)}")
        logger.info(f"Jobs Scraped        : {len(raw_jobs_df)}")
        logger.info(f"Output File         : {output_file}")
        logger.info(f"Execution Time      : {execution_time} seconds")
       

    except Exception as error:

        logger.exception(
            f"STEP 02 FAILED : {error}"
        )

        raise

if __name__ == "__main__":
    main()