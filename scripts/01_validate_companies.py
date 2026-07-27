
import time
import pandas as pd
import requests

from config.config import LOOKUP_DATA_DIR
from config.logging_config import logger

# Same endpoint as notebook
API_URL = "https://boards-api.greenhouse.io/v1/boards/{}/jobs"

TIMEOUT = 15


def load_company_list():
    """Read the company list."""
    logger.info("Reading Greenhouse company list...")
    input_file = LOOKUP_DATA_DIR / "greenhouse_companies.csv"
    return pd.read_csv(input_file)


def validate_companies(company_df):
    """
   For each company:
      1. Build URL
      2. Call Greenhouse API
      3. If HTTP 200 -> valid
      4. Otherwise -> invalid
      5. Continue to next company
    """

    valid_companies = []

    for company in company_df["company"]:

        url = API_URL.format(company)

        try:
            response = requests.get(url, timeout=TIMEOUT)

            if response.status_code == 200:
                valid_companies.append(company)
                logger.info(f"✓ {company}")

            else:
                logger.warning(
                    f"✗ {company} (HTTP {response.status_code})"
                )

        except Exception as e:
            logger.warning(f"✗ {company} ({e})")

        # Same pacing as notebook
        time.sleep(1)

    validated_df = pd.DataFrame(
        valid_companies,
        columns=["company"]
    )

    logger.info(
        f"Valid companies: {len(validated_df)}"
    )

    return validated_df


def save_validated_companies(validated_df):
    output_file = (
        LOOKUP_DATA_DIR /
        "validated_greenhouse_companies.csv"
    )

    validated_df.to_csv(
        output_file,
        index=False
    )

    logger.info(f"Saved {len(validated_df)} companies.")

    return output_file


def main():

    
    logger.info("--"*10+"STEP 01 : VALIDATE COMPANIES"+"--"*10)

    company_df = load_company_list()

    validated_df = validate_companies(company_df)

    save_validated_companies(validated_df)

    logger.info("--"*10+"STEP 01 COMPLETED"+"--"*10)


if __name__ == "__main__":
    main()
