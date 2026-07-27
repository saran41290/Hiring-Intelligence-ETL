import time
import pandas as pd
from bs4 import BeautifulSoup
from html import unescape
from config.config import (
    RAW_DATA_DIR,
    CLEAN_DATA_DIR
)

from config.logging_config import logger

def load_raw_jobs():
    """
    Load the raw jobs dataset.
    """

    logger.info("Loading raw jobs dataset...")

    input_file = RAW_DATA_DIR / "raw_jobs.csv"

    df = pd.read_csv(
        input_file,
        encoding="utf-8-sig"
    )

    logger.info(f"Loaded {len(df)} raw jobs.")

    return df

def validate_schema(df):
    """
    Validate that all required columns exist.
    """

    required_columns = [
        "Company",
        "Job_ID",
        "Job_Title",
        "Location",
        "Updated_Date",
        "Job_URL",
        "Description"
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    logger.info("Dataset schema validated successfully.")

    return df

def remove_duplicates(df):
    """
    Remove duplicate jobs based on Job_ID.
    """

    before = len(df)

    df = df.drop_duplicates(
        subset="Job_ID",
        keep="first"
    )

    after = len(df)

    logger.info(
        f"Duplicates Removed : {before - after}"
    )

    return df
def clean_html(text):

    if pd.isna(text):
        return ""
    return BeautifulSoup(text, "html.parser").get_text(" ", strip=True)
def clean_data(df):
    """
    Perform all cleaning operations.

    Parameters
    ----------
    df : pandas.DataFrame

    Returns
    -------
    pandas.DataFrame
    """

    logger.info("Cleaning dataset...")

    
    # Trim whitespace
    

    string_columns = df.select_dtypes(
    include=["object", "string"]
    ).columns

    for column in string_columns:

        df[column] = (
            df[column]
            .fillna("")
            .astype(str)
            .str.strip()
        )
   
    # Convert dates
    df["Updated_Date"] = pd.to_datetime(
    df["Updated_Date"],
    errors="coerce",
    utc=True
    )
    before = len(df)

    df = df.dropna(
    subset=["Updated_Date"]
    )

    logger.info(
    f"Invalid Dates Removed : {before - len(df)}"
    )
    logger.info(f"Rows after date cleaning : {len(df)}")
    
    # Remove HTML tags
    df['Description_text']=df['Description'].copy()
    df["Description_text"] = df["Description_text"].apply(unescape)
    df["Description_text"] = df["Description_text"].apply(clean_html)
    df['Description_clean']=df['Description_text'].copy()
    
    logger.info(f"Rows after description cleaning : {len(df)}")
    # Remove blank critical records
    before = len(df)

    df = df[
    (df["Company"] != "") &
    (df["Job_ID"] != "") &
    (df["Job_Title"] != "") &
    (df["Job_URL"] != "") &
    (df["Description_text"].str.strip() != "")&
    (df["Description_clean"].str.strip() != "")
    ]

    logger.info(
    f"Invalid Records Removed : {before - len(df)}"
    )
    # Reset index
    df.reset_index(
        drop=True,
        inplace=True
    )

    logger.info("Dataset cleaned successfully.")
    logger.info(f"Final cleaned rows : {len(df)}")

    return df
def save_cleaned_jobs(df):
    """
    Save cleaned dataset.

    Parameters
    ----------
    df : pandas.DataFrame

    Returns
    -------
    pathlib.Path
    """

    output_file = (
        CLEAN_DATA_DIR /
        "cleaned_jobs.csv"
    )

    df.to_csv(
        output_file,
        index=False,
        encoding="utf-8-sig"
    )

    logger.info(
        f"Saved {len(df)} cleaned jobs to "
        f"{output_file.name}"
    )

    return output_file
def main():

    start_time = time.time()

    
    logger.info("--" * 10+"STEP 03 : CLEAN DATASET - STARTED"+"--" * 10)
    

    try:

        df = load_raw_jobs()

        df = validate_schema(df)

        df = remove_duplicates(df)
        
        df = clean_data(df)

        output_file = save_cleaned_jobs(df)

        execution_time = round(
            time.time() - start_time,
            2
        )

        
        logger.info("--" * 10+"STEP 03 COMPLETED SUCCESSFULLY"+"-" * 10)
        logger.info(f"Final Rows       : {len(df)}")
        logger.info(f"Output File      : {output_file}")
        logger.info(
            f"Execution Time   : {execution_time} sec"
        )
        

    except Exception as error:

        logger.exception(
            f"STEP 03 FAILED : {error}"
        )

        raise

if __name__ == "__main__":
    main()