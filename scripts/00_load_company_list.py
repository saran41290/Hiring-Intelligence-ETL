"""
---------------------------------------------------------
Script : 00_generate_company_list.py
Purpose: Generate master Greenhouse company list
Author : Saranya D
---------------------------------------------------------
"""

from pathlib import Path
import pandas as pd
from config.config import (
    LOOKUP_DATA_DIR,
    GITHUB_COMPANY_URL,
    USE_GITHUB
)
from config.logging_config import logger
import time

start = time.time()
def load_company_list():

    local_file = LOOKUP_DATA_DIR / "greenhouse_companies.csv"

    if USE_GITHUB:
        
        logger.info("Loading company list from GitHub...")

        return pd.read_csv(GITHUB_COMPANY_URL)

    if local_file.exists():

        logger.info("Loading company list from local file...")

        return pd.read_csv(local_file)

    logger.warning("Local file not found. Falling back to GitHub.")

    return pd.read_csv(GITHUB_COMPANY_URL)

def save_company_list(df):

    output_file = LOOKUP_DATA_DIR / "greenhouse_companies.csv"

    df.to_csv(
        output_file,
        index=False
    )

    logger.info(
        f"Saved {len(df)} companies to {output_file}"
    )

    return output_file

def main():

    logger.info("--"*10+"STEP 00 : LOAD COMPANY LIST STARTED"+"--"*10)

    company_df = load_company_list()
    logger.info(f"Loaded {len(company_df)} companies")
    company_df = (
    company_df
    .drop_duplicates(subset="company")
    .dropna(subset=["company"])
     )
    
    company_df["company"] = (company_df["company"].str.strip().str.lower())
    logger.info(f"Companies loaded: {len(company_df)}")
    save_company_list(company_df)

    logger.info("--"*10+"STEP 00 : Completed"+"--"*10)

    logger.info(f"Execution Time : {time.time()-start:.2f} seconds")

if __name__ == "__main__":
    main()