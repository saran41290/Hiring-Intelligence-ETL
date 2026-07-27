"""
Feature Engineering Pipeline
----------------------------
Input  : cleaned_jobs.csv
Output : processed_jobs.csv

This script converts the notebook feature engineering logic into a
production-ready ETL pipeline without changing the business logic.
"""

from __future__ import annotations

import re
import string
import unicodedata
from html import unescape
from pathlib import Path

import numpy as np
import pandas as pd
import nltk

import warnings
warnings.filterwarnings(
    "ignore",
    message="This pattern is interpreted as a regular expression, and has match groups.*"
)


from bs4 import BeautifulSoup
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

from config.config import (
    CLEAN_DATA_DIR,
    LOOKUP_DATA_DIR,
    PROCESSED_DATA_DIR,
)

from config.logging_config import logger


# Download NLTK Resources
try:
    nltk.data.find("corpora/stopwords")
except LookupError:
    nltk.download("stopwords", quiet=True)

try:
    nltk.data.find("corpora/wordnet")
except LookupError:
    nltk.download("wordnet", quiet=True)


# File Paths
INPUT_FILE = CLEAN_DATA_DIR / "cleaned_jobs.csv"

OUTPUT_FILE = PROCESSED_DATA_DIR / "processed_jobs.csv"

SKILL_MAPPING_FILE = LOOKUP_DATA_DIR / "skill_mapping.csv"

CURRENCY_MAPPING_FILE = LOOKUP_DATA_DIR / "currency_mapping.csv"

DEPARTMENT_MAPPING_FILE = LOOKUP_DATA_DIR / "department_mapping.csv"

ROLE_CATEGORY_MAPPING_FILE = LOOKUP_DATA_DIR / "role_category_mapping.csv"

COUNTRY_MAPPING_FILE = LOOKUP_DATA_DIR / "country_mapping.csv"

SENIORITY_MAPPING_FILE = LOOKUP_DATA_DIR / "seniority_mapping.csv"


# NLP Objects
STOPWORDS = set(stopwords.words("english"))

LEMMATIZER = WordNetLemmatizer()


# Common Regex Patterns
URL_PATTERN = re.compile(
    r"http\S+|www\.\S+",
    flags=re.IGNORECASE,
)

EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)

MULTISPACE_PATTERN = re.compile(r"\s+")

NUMBER_PATTERN = re.compile(r"\d+")

PUNCTUATION_TABLE = str.maketrans(
    "",
    "",
    string.punctuation,
)


logger.info("--"*10+"FEATURE ENGINEERING PIPELINE INITIALIZED"+"--"*10)


# Load Cleaned Jobs
def load_cleaned_jobs() -> pd.DataFrame:
    """
    Load cleaned job dataset.

    Returns
    -------
    pd.DataFrame
        Cleaned jobs dataframe.
    """

    logger.info("--" * 10 + "Loading cleaned jobs dataset..." + "--" * 10)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Input file not found:\n{INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    required_columns = [
        "Company",
        "Job_ID",
        "Job_Title",
        "Location",
        "Updated_Date",
        "Job_URL",
        "Description",
        "Description_text",
        "Description_clean",
    ]

    missing = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    logger.info("Rows Loaded    : %d", len(df))
    logger.info("Columns Loaded : %d", len(df.columns))

    # Remove duplicate jobs
    duplicate_count = df.duplicated(subset="Job_ID").sum()

    if duplicate_count > 0:
        logger.warning(
            "Duplicate Job_IDs found: %d. Keeping first occurrence.",
            duplicate_count,
        )

        df = (
            df
            .drop_duplicates(subset="Job_ID")
            .reset_index(drop=True)
        )

    # Parse Updated_Date
    df["Updated_Date"] = pd.to_datetime(
        df["Updated_Date"],
        errors="coerce"
    )

    logger.info("Dataset loaded successfully.")

    return df


# Transform Basic Columns
def transform_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create basic date features.

    Creates
    -------
    Posting_Year
    Posting_Month
    Posting_Quarter
    """

    logger.info("--" * 10 + "Creating date features..." + "--" * 10)

    df["Posting_Year"] = (
        df["Updated_Date"]
        .dt.year
    )

    df["Posting_Month"] = (
        df["Updated_Date"]
        .dt.month_name()
    )

    df["Posting_Quarter"] = (
        "Q"
        + df["Updated_Date"]
            .dt.quarter
            .astype("Int64")
            .astype(str)
    )

    logger.info("Date features created successfully.")

    return df


# Text Preprocessing
def preprocess_text(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean job descriptions.

    Input
    -----
    Description

    Output
    ------
    Description_text
    Description_clean
    """

    logger.info("--" * 10 + "Preprocessing job descriptions..." + "--" * 10)

    def clean_html(text):

        if pd.isna(text):
            return ""

        text = unescape(str(text))

        text = BeautifulSoup(
            text,
            "html.parser"
        ).get_text(separator=" ")

        return text.strip()

    def clean_text(text):

        if pd.isna(text):
            return ""

        text = str(text)

        text = unicodedata.normalize(
            "NFKC",
            text
        )

        text = text.lower()

        text = URL_PATTERN.sub(
            " ",
            text
        )

        text = EMAIL_PATTERN.sub(
            " ",
            text
        )

        text = text.translate(
            PUNCTUATION_TABLE
        )

        text = NUMBER_PATTERN.sub(
            " ",
            text
        )

        text = MULTISPACE_PATTERN.sub(
            " ",
            text
        ).strip()

        words = [
            LEMMATIZER.lemmatize(word)
            for word in text.split()
            if word not in STOPWORDS
        ]

        return " ".join(words)

    # Notebook Logic
    df["Description_text"] = (
        df["Description"]
        .apply(clean_html)
    )

    df["Description_clean"] = (
        df["Description_text"]
        .apply(clean_text)
    )

    logger.info(
        "Descriptions processed : %d",
        len(df)
    )

    logger.info("Text preprocessing completed.")

    return df


# Load Skill Mapping
def load_skill_mapping() -> pd.DataFrame:
    """
    Load skill mapping file.

    Expected Columns
    ----------------
    skill
    regex_pattern
    """

    logger.info("--" * 10 + "Loading skill mapping..." + "--" * 10)

    if not SKILL_MAPPING_FILE.exists():
        raise FileNotFoundError(
            f"Skill mapping file not found:\n{SKILL_MAPPING_FILE}"
        )

    skill_mapping = pd.read_csv(SKILL_MAPPING_FILE)

    required_columns = [
        "skill",
        "regex_pattern"
    ]

    missing = [
        column
        for column in required_columns
        if column not in skill_mapping.columns
    ]

    if missing:
        raise ValueError(
            f"Missing columns in skill mapping: {missing}"
        )

    logger.info(
        "Total Skills Loaded : %d",
        len(skill_mapping)
    )

    return skill_mapping

# Skills Extraction
def extract_skills(
    df: pd.DataFrame,
    skill_mapping: pd.DataFrame
) -> pd.DataFrame:
    """
    Extract skills from job descriptions.

    Creates
    -------
    One binary column per skill

    Skill_Count
    """

    logger.info("--" * 10 + "Extracting skills..." + "--" * 10)

    for _, row in skill_mapping.iterrows():

        skill = row["skill"]

        pattern = row["regex_pattern"]

        df[skill] = (
            df["Description_clean"]
            .str.contains(
                pattern,
                case=False,
                na=False,
                regex=True
            )
            .astype(int)
        )

    skill_columns = skill_mapping["skill"].tolist()

    df["Skill_Count"] = (
        df[skill_columns]
        .sum(axis=1)
    )

    logger.info("Skill extraction completed.")

    return df

# Skill Summary
def generate_skill_summary(
    df: pd.DataFrame,
    skill_mapping: pd.DataFrame
) -> pd.DataFrame:
    """
    Generate skill frequency summary.

    Output
    ------
    skill_frequency.csv
    """

    logger.info("--" * 10 + "Generating skill summary..." + "--" * 10)

    skill_columns = skill_mapping["skill"].tolist()

    skill_summary = (
        df[skill_columns]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    skill_summary.columns = [
        "Skill",
        "Job_Count"
    ]

    output_file = LOOKUP_DATA_DIR / "skill_frequency.csv"

    skill_summary.to_csv(
        output_file,
        index=False
    )

    logger.info(
        "Skill summary saved : %s",
        output_file
    )

    logger.info("Top 10 Skills")

    for _, row in skill_summary.head(10).iterrows():

        logger.info(
            "%-25s %5d",
            row["Skill"],
            row["Job_Count"]
        )

    return skill_summary


# Experience Extraction
def extract_experience(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract experience years from job descriptions.

    Input
    -----
    Description_text

    Output
    ------
    Experience_Years
    """

    logger.info("--" * 10 + "Extracting experience..." + "--" * 10)

    # Check how many descriptions mention experience
    experience_mentions = (
        df["Description_clean"]
        .str.contains(
            "experience",
            case=False,
            na=False
        )
        .sum()
    )

    logger.info(
        "Jobs mentioning 'experience' : %d",
        experience_mentions
    )

    # Experience Extraction (Notebook Logic)
    def extract_experience_years(text):

        text = str(text).lower()

        patterns = [

            # 3 years, 5 years, 7+ years, 10 years
            r"(\d+)\+?\s+years",

            # 2-4 years, 3 - 5 years, 5-8 years
            r"(\d+)\s*-\s*\d+\s+years",

            # Minimum of 5
            r"minimum\s+of\s+(\d+)",

            # At least 6
            r"at\s+least\s+(\d+)",

            # 1 year, 2 year
            r"(\d+)\s+year"
        ]

        for pattern in patterns:

            match = re.search(
                pattern,
                text
            )

            if match:
                return int(match.group(1))

        # No experience found
        return np.nan

    df["Experience_Years"] = (
        df["Description_text"]
        .apply(extract_experience_years)
    )

    # Remove unrealistic values
    df.loc[
        (df["Experience_Years"] < 0) |
        (df["Experience_Years"] > 40),
        "Experience_Years"
    ] = np.nan

    logger.info("Total Jobs        : %d", len(df))
    logger.info(
        "Experience Found  : %d",
        df["Experience_Years"].notna().sum()
    )
    logger.info(
        "Missing Experience: %d",
        df["Experience_Years"].isna().sum()
    )

    logger.info("Experience extraction completed.")

    return df


# Experience Level Classification
def extract_experience_level(df: pd.DataFrame) -> pd.DataFrame:
    """
    Classify experience level.

    Input
    -----
    Experience_Years

    Output
    ------
    Experience_Level
    """

    logger.info("--" * 10 + "Classifying experience level..." + "--" * 10)

    def experience_level(years):

        if pd.isna(years):
            return "Not Mentioned"

        elif years <= 2:
            return "Entry Level"

        elif years <= 5:
            return "Mid Level"

        elif years <= 10:
            return "Senior Level"

        else:
            return "Leadership"

    df["Experience_Level"] = (
        df["Experience_Years"]
        .apply(experience_level)
    )

    logger.info("Experience Level Distribution")

    distribution = (
        df["Experience_Level"]
        .value_counts()
    )

    for level, count in distribution.items():

        logger.info(
            "%-20s : %d",
            level,
            count
        )

    logger.info("Experience level classification completed.")

    return df


# Salary Extraction
def extract_salary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract salary information from job descriptions.

    Creates
    -------
    Salary_Min
    Salary_Max
    Currency
    Salary_Avg
    Salary_Available
    Salary_Band
    """

    logger.info("--" * 10 + "Extracting salary information..." + "--" * 10)

   
    # Salary Keyword Summary (Notebook Logic)
   
    salary_keywords = [
        "$",
        "salary",
        "compensation",
        "pay",
        "base salary",
        "annual salary",
        "annual compensation",
        "₹",
        "€",
        "£"
    ]

    salary_summary = []

    for keyword in salary_keywords:

        count = (
            df["Description_text"]
            .str.contains(
                keyword,
                case=False,
                na=False,
                regex=False
            )
            .sum()
        )

        salary_summary.append([keyword, count])

    salary_df = pd.DataFrame(
        salary_summary,
        columns=["Keyword", "Count"]
    )

    logger.info("Salary Keyword Summary")

    for _, row in salary_df.iterrows():

        logger.info(
            "%-25s : %d",
            row["Keyword"],
            row["Count"]
        )

   
    # Salary Extraction (Notebook Logic)
   
    def parse_salary(text):

        text = str(text)

        patterns = [

            # $150,000-$175,000
            r'\$([\d,]+)\s*[-—–]\s*\$?([\d,]+)',

            # Annual Base Salary $177,225 — $240,000
            r'Annual Base Salary.*?\$([\d,]+)\s*[-—–]\s*\$?([\d,]+)',

            # Base Salary: $150,000-$175,000
            r'Base Salary.*?\$([\d,]+)\s*[-—–]\s*\$?([\d,]+)',

            # Estimated Annual Pay Range $130,000 — $280,000
            r'Estimated Annual Pay Range.*?\$([\d,]+)\s*[-—–]\s*\$?([\d,]+)',

            # yearly salary ... $110,000 - $160,000
            r'yearly salary.*?\$([\d,]+)\s*[-—–]\s*\$?([\d,]+)'
        ]

        for pattern in patterns:

            match = re.search(
                pattern,
                text,
                flags=re.IGNORECASE | re.DOTALL
            )

            if match:

                minimum = int(
                    match.group(1).replace(",", "")
                )

                maximum = int(
                    match.group(2).replace(",", "")
                )

                return pd.Series([
                    minimum,
                    maximum
                ])

        return pd.Series([
            None,
            None
        ])

    df[["Salary_Min", "Salary_Max"]] = (
        df["Description_text"]
        .apply(parse_salary)
    )

   
    # Currency Extraction (Notebook Logic)
   
    def extract_currency(row):

        text = str(row["Description_text"])

        location = str(row["Location"]).lower()

        if "taiwan" in location:
            return "TWD"

        elif "mexico" in location:
            return "MXN"

        elif "canada" in location:
            return "CAD"

        elif "australia" in location:
            return "AUD"

        elif "singapore" in location:
            return "SGD"

        elif "india" in location:
            return "INR"

        elif "japan" in location:
            return "JPY"

        elif "south korea" in location:
            return "KRW"

        elif "china" in location:
            return "CNY"

        elif (
            "uk" in location or
            "united kingdom" in location
        ):
            return "GBP"

        elif any(
            country in location
            for country in [
                "germany",
                "france",
                "spain",
                "italy",
                "ireland",
                "netherlands"
            ]
        ):
            return "EUR"

        elif "$" in text:
            return "USD"

        return "Not Mentioned"

    df["Currency"] = (
        df.apply(
            extract_currency,
            axis=1
        )
    )

   
    # Currency Conversion (Notebook Logic)
   
    if not CURRENCY_MAPPING_FILE.exists():
        raise FileNotFoundError(
            f"Currency mapping not found:\n{CURRENCY_MAPPING_FILE}"
        )

    currency_mapping = pd.read_csv(
        CURRENCY_MAPPING_FILE
    )

    df = df.merge(
        currency_mapping,
        left_on="Currency",
        right_on="currency",
        how="left"
    )

    df["Salary_Min"] = (
        df["Salary_Min"]
        * df["usd_rate"]
    ).round(0)

    df["Salary_Max"] = (
        df["Salary_Max"]
        * df["usd_rate"]
    ).round(0)

   
    # Remove Unrealistic Salaries
   
    df.loc[
        df["Salary_Min"] < 10000,
        ["Salary_Min", "Salary_Max"]
    ] = [None, None]

   
    # Salary Average
   
    df["Salary_Avg"] = (
        df["Salary_Min"]
        + df["Salary_Max"]
    ) / 2

   
    # Salary Available
   
    df["Salary_Available"] = np.where(
        df["Salary_Min"].notna(),
        "Yes",
        "No"
    )

   
    # Salary Band
   
    df["Salary_Band"] = pd.cut(

        df["Salary_Avg"],

        bins=[
            0,
            100000,
            150000,
            200000,
            250000,
            300000,
            float("inf")
        ],

        labels=[
            "<100K",
            "100K-150K",
            "150K-200K",
            "200K-250K",
            "250K-300K",
            ">300K"
        ]

    )

    df["Salary_Band"] = (

        df["Salary_Band"]

        .astype(object)

        .fillna("Not Available")

    )

   
    # Logging Summary
   
    logger.info(
        "Salary Available : %d",
        df["Salary_Available"].eq("Yes").sum()
    )

    logger.info(
        "Average Salary : %.2f",
        df["Salary_Avg"].mean(skipna=True)
    )

    logger.info("Salary Band Distribution")

    for band, count in (
        df["Salary_Band"]
        .value_counts()
        .items()
    ):

        logger.info(
            "%-20s : %d",
            band,
            count
        )

    logger.info("Salary extraction completed.")

    return df


# Employment Type Extraction
def extract_employment_type(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract employment type from job title and job description.

    Search Order
    ------------
    1. Job_Title
    2. Description_text

    Output
    ------
    Employment_Type
    """

    logger.info("--" * 10 + "Extracting employment type..." + "--" * 10)

   
    # Employment Type Patterns (Notebook Logic)
   
    employment_patterns = {
        r"\bfull[- ]?time\b": "Full-Time",
        r"\bpart[- ]?time\b": "Part-Time",
        r"\bcontract\b": "Contract",
        r"\bintern(ship)?\b": "Internship",
        r"\btemporary\b": "Temporary",
        r"\bfreelance\b": "Freelance",
        r"\bconsultant\b": "Contract",
        r"\bapprenticeship\b": "Apprenticeship"
    }

   
    # Employment Type Extraction (Notebook Logic)
   
    def extract_employment(row):

        # Check Job Title First
        title = str(row["Job_Title"]).lower()

        for pattern, value in employment_patterns.items():

            if re.search(pattern, title):
                return value

        # Then Check Description
        description = str(row["Description_text"]).lower()

        for pattern, value in employment_patterns.items():

            if re.search(pattern, description):
                return value

        return "Not Mentioned"

    df["Employment_Type"] = (
        df.apply(
            extract_employment,
            axis=1
        )
    )

   
    # Summary
   
    logger.info("Employment Type Distribution")

    distribution = (
        df["Employment_Type"]
        .value_counts(dropna=False)
    )

    for employment_type, count in distribution.items():

        logger.info(
            "%-20s : %d",
            employment_type,
            count
        )

    logger.info("Employment type extraction completed.")

    return df


# Work Mode Extraction
def extract_work_mode(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract work mode from job descriptions.

    Input
    -----
    Description_text

    Output
    ------
    Work_Mode
    """

    logger.info("--" * 10 + "Extracting work mode..." + "--" * 10)

   
    # Work Mode Patterns (Notebook Logic)
   
    work_mode_patterns = {
        r"\bremote\b": "Remote",
        r"\bhybrid\b": "Hybrid",
        r"\bon[- ]?site\b": "Onsite",
        r"\bonsite\b": "Onsite",
        r"\bin[- ]?office\b": "Onsite"
    }

   
    # Work Mode Extraction (Notebook Logic)
   
    def get_work_mode(text):

        text = str(text).lower()

        for pattern, mode in work_mode_patterns.items():

            if re.search(pattern, text):
                return mode

        return "Not Mentioned"

    df["Work_Mode"] = (
        df["Description_text"]
        .apply(get_work_mode)
    )

   
    # Summary
   
    logger.info("Work Mode Distribution")

    distribution = (
        df["Work_Mode"]
        .value_counts(dropna=False)
    )

    for mode, count in distribution.items():

        logger.info(
            "%-15s : %d",
            mode,
            count
        )

    logger.info("Work mode extraction completed.")

    return df

# Department Extraction
def extract_department(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract department from job title.

    Input
    -----
    Job_Title

    Lookup
    ------
    department_mapping.csv

    Output
    ------
    Department
    """

    logger.info("--" * 10 + "Extracting department..." + "--" * 10)

   
    # Load Department Mapping
   
    if not DEPARTMENT_MAPPING_FILE.exists():
        raise FileNotFoundError(
            f"Department mapping file not found:\n{DEPARTMENT_MAPPING_FILE}"
        )

    dept_mapping = pd.read_csv(DEPARTMENT_MAPPING_FILE)

    required_columns = [
        "keyword",
        "department"
    ]

    missing = [
        column
        for column in required_columns
        if column not in dept_mapping.columns
    ]

    if missing:
        raise ValueError(
            f"Missing columns in department mapping: {missing}"
        )

   
    # Department Extraction (Notebook Logic)
   
    df["Department"] = "Other"

    for _, row in dept_mapping.iterrows():

        keyword = row["keyword"]

        department = row["department"]

        mask = df["Job_Title"].str.contains(
            keyword,
            case=False,
            na=False,
            regex=False
        )

        df.loc[
            mask,
            "Department"
        ] = department

   
    # Department Standardization (Notebook Logic)
   
    df["Department"] = df["Department"].replace({

        "Cloud": "Engineering",

        "DevOps": "Engineering",

        "IT Operations": "Operations",

        "Talent Acquisition": "Human Resources"

    })

   
    # Summary
   
    logger.info("Department Distribution")

    distribution = (
        df["Department"]
        .value_counts(dropna=False)
    )

    for department, count in distribution.items():

        logger.info(
            "%-25s : %d",
            department,
            count
        )

    logger.info("Department extraction completed.")

    return df


# Seniority Extraction
def extract_seniority(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract seniority from job title.

    Input
    -----
    Job_Title

    Lookup
    ------
    seniority_mapping.csv

    Output
    ------
    Seniority
    """

    logger.info("--" * 10 + "Extracting seniority..." + "--" * 10)

   
    # Load Seniority Mapping
   
    if not SENIORITY_MAPPING_FILE.exists():
        raise FileNotFoundError(
            f"Seniority mapping file not found:\n{SENIORITY_MAPPING_FILE}"
        )

    seniority_mapping = pd.read_csv(
        SENIORITY_MAPPING_FILE
    )

    required_columns = [
        "keyword",
        "seniority"
    ]

    missing = [
        column
        for column in required_columns
        if column not in seniority_mapping.columns
    ]

    if missing:
        raise ValueError(
            f"Missing columns in seniority mapping: {missing}"
        )

   
    # Priority Order (Notebook Logic)
   
    priority = [
        "Executive",
        "Vice President",
        "Head",
        "Director",
        "Senior Manager",
        "Manager",
        "Principal",
        "Staff",
        "Lead",
        "Senior",
        "Associate",
        "Junior",
        "Intern",
        "Entry"
    ]

    priority_order = {
        value: i
        for i, value in enumerate(priority)
    }

    seniority_mapping["priority"] = (
        seniority_mapping["seniority"]
        .map(priority_order)
    )

    seniority_mapping = (
        seniority_mapping
        .sort_values("priority")
    )

   
    # Seniority Extraction (Notebook Logic)
   
    df["Seniority"] = "Mid"

    for _, row in seniority_mapping.iterrows():

        keyword = row["keyword"]

        seniority = row["seniority"]

        mask = df["Job_Title"].str.contains(
            keyword,
            case=False,
            na=False,
            regex=False
        )

        df.loc[
            mask,
            "Seniority"
        ] = seniority

   
    # Summary
   
    logger.info("Seniority Distribution")

    distribution = (
        df["Seniority"]
        .value_counts(dropna=False)
    )

    for level, count in distribution.items():

        logger.info(
            "%-20s : %d",
            level,
            count
        )

    logger.info("Seniority extraction completed.")

    return df


# Role Category Extraction
def extract_role_category(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract role category from job title.

    Input
    -----
    Job_Title

    Lookup
    ------
    role_category_mapping_enhanced.csv

    Output
    ------
    Role_Category
    """

    logger.info("--" * 10 + "Extracting role category..." + "--" * 10)

   
    # Load Role Category Mapping
   
    role_mapping_file = LOOKUP_DATA_DIR / "role_category_mapping_enhanced.csv"

    if not role_mapping_file.exists():
        raise FileNotFoundError(
            f"Role category mapping file not found:\n{role_mapping_file}"
        )

    role_mapping = pd.read_csv(role_mapping_file)

    required_columns = [
        "keyword",
        "role_category"
    ]

    missing = [
        column
        for column in required_columns
        if column not in role_mapping.columns
    ]

    if missing:
        raise ValueError(
            f"Missing columns in role category mapping: {missing}"
        )

   
    # Role Category Extraction (Notebook Logic)
   
    df["Role_Category"] = "Other"

    for _, row in role_mapping.iterrows():

        keyword = row["keyword"]

        role_category = row["role_category"]

        mask = df["Job_Title"].str.contains(
            keyword,
            case=False,
            na=False,
            regex=False
        )

        df.loc[
            mask,
            "Role_Category"
        ] = role_category

   
    # Summary
   
    logger.info("Role Category Distribution")

    distribution = (
        df["Role_Category"]
        .value_counts(dropna=False)
    )

    for category, count in distribution.items():

        logger.info(
            "%-30s : %d",
            category,
            count
        )

    logger.info("Role category extraction completed.")

    return df


# Country Extraction
def extract_country(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract country from job location.

    Input
    -----
    Location

    Lookup
    ------
    country_mapping.csv

    Output
    ------
    Country
    """

    logger.info("--" * 10 + "Extracting country..." + "--" * 10)

   
    # Load Country Mapping
   
    if not COUNTRY_MAPPING_FILE.exists():
        raise FileNotFoundError(
            f"Country mapping file not found:\n{COUNTRY_MAPPING_FILE}"
        )

    country_mapping = pd.read_csv(COUNTRY_MAPPING_FILE)

    required_columns = [
        "keyword",
        "country"
    ]

    missing = [
        column
        for column in required_columns
        if column not in country_mapping.columns
    ]

    if missing:
        raise ValueError(
            f"Missing columns in country mapping: {missing}"
        )

   
    # Location Cleaning (Notebook Logic)
   
    df["Location"] = (
        df["Location"]
        .fillna("")
        .str.strip()
    )

    df["Location"] = df["Location"].replace({
        "Palo Altp, CA": "Palo Alto, CA"
    })

   
    # Country Extraction (Notebook Logic)
   
    df["Country"] = "Other"

    for _, row in country_mapping.iterrows():

        keyword = str(row["keyword"]).strip()

        country = row["country"]

        mask = df["Location"].str.contains(
            keyword,
            case=False,
            na=False,
            regex=False
        )

        df.loc[
            mask,
            "Country"
        ] = country

   
    # Summary
   
    logger.info("Country Distribution")

    distribution = (
        df["Country"]
        .value_counts(dropna=False)
    )

    for country, count in distribution.items():

        logger.info(
            "%-20s : %d",
            country,
            count
        )

    logger.info("Country extraction completed.")

    return df

# Region Extraction
def extract_region(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract region based on country and location.

    Input
    -----
    Country
    Location

    Output
    ------
    Region
    """

    logger.info("--" * 10 + "Extracting region..." + "--" * 10)

   
    # Region Mapping (Notebook Logic)
   
    region_mapping = {

        # North America
        "USA": "North America",
        "Canada": "North America",
        "Mexico": "North America",

        # South America
        "Brazil": "South America",
        "Argentina": "South America",
        "Chile": "South America",
        "Colombia": "South America",
        "Costa Rica": "South America",
        "Uruguay": "South America",

        # Europe
        "UK": "Europe",
        "Ireland": "Europe",
        "Germany": "Europe",
        "France": "Europe",
        "Spain": "Europe",
        "Italy": "Europe",
        "Portugal": "Europe",
        "Netherlands": "Europe",
        "Belgium": "Europe",
        "Luxembourg": "Europe",
        "Denmark": "Europe",
        "Sweden": "Europe",
        "Norway": "Europe",
        "Switzerland": "Europe",
        "Austria": "Europe",
        "Hungary": "Europe",
        "Romania": "Europe",
        "Poland": "Europe",
        "Greece": "Europe",

        # Asia
        "India": "Asia",
        "Singapore": "Asia",
        "Japan": "Asia",
        "China": "Asia",
        "Hong Kong": "Asia",
        "Taiwan": "Asia",
        "South Korea": "Asia",
        "Thailand": "Asia",
        "Malaysia": "Asia",
        "Indonesia": "Asia",
        "Philippines": "Asia",

        # Oceania
        "Australia": "Oceania",
        "New Zealand": "Oceania",

        # Middle East
        "UAE": "Middle East",
        "Saudi Arabia": "Middle East",
        "Qatar": "Middle East",
        "Israel": "Middle East",

        # Africa
        "South Africa": "Africa",

        # Special
        "Remote": "Remote"
    }

   
    # Region Mapping (Notebook Logic)
   
    df["Region"] = (
        df["Country"]
        .map(region_mapping)
    )

   
    # Handle Remaining Missing Regions (Notebook Logic)
   
    mask = df["Region"].isna()

    df.loc[
        mask &
        df["Location"].str.contains(
            "AMER",
            case=False,
            na=False
        ),
        "Region"
    ] = "North America"

    df.loc[
        mask &
        df["Location"].str.contains(
            "EMEA",
            case=False,
            na=False
        ),
        "Region"
    ] = "Europe"

    df.loc[
        mask &
        df["Location"].str.contains(
            "APAC",
            case=False,
            na=False
        ),
        "Region"
    ] = "Asia"

    df.loc[
        mask &
        df["Location"].str.contains(
            "Global",
            case=False,
            na=False
        ),
        "Region"
    ] = "Global"

    df["Region"] = (
        df["Region"]
        .fillna("Unknown")
    )

   
    # Summary
   
    logger.info("Region Distribution")

    distribution = (
        df["Region"]
        .value_counts(dropna=False)
    )

    for region, count in distribution.items():

        logger.info(
            "%-20s : %d",
            region,
            count
        )

    logger.info("Region extraction completed.")

    return df


# Skill Count
def calculate_skill_count(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate the total number of skills detected for each job.

    Input
    -----
    Individual skill columns

    Output
    ------
    Skill_Count
    """

    logger.info("--" * 10 + "Calculating skill count..." + "--" * 10)

   
    # Skill Columns (Notebook Logic)
   
    skill_columns = [
        "Python",
        "SQL",
        "Excel",
        "Power BI",
        "Tableau",
        "AWS",
        "Azure",
        "GCP",
        "Docker",
        "Kubernetes",
        "Spark",
        "Hadoop",
        "Git"
    ]

    # Validate Required Columns
    missing = [
        column
        for column in skill_columns
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing skill columns: {missing}"
        )

   
    # Skill Count (Notebook Logic)
   
    df["Skill_Count"] = (
        df[skill_columns]
        .sum(axis=1)
    )

   
    # Summary
   
    logger.info("Skill Count Summary")

    logger.info(
        "Minimum Skills : %.0f",
        df["Skill_Count"].min()
    )

    logger.info(
        "Maximum Skills : %.0f",
        df["Skill_Count"].max()
    )

    logger.info(
        "Average Skills : %.2f",
        df["Skill_Count"].mean()
    )

    logger.info(
        "Median Skills  : %.2f",
        df["Skill_Count"].median()
    )

    logger.info("Skill count calculation completed.")

    return df

# Posting Year, Month and Quarter
def extract_posting_date_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract posting year, month and quarter from Updated_Date.

    Input
    -----
    Updated_Date

    Output
    ------
    Posting_Year
    Posting_Month
    Posting_Quarter
    """

    logger.info("--" * 10 + "Extracting posting date features..." + "--" * 10)

    if "Updated_Date" not in df.columns:
        raise ValueError("Column 'Updated_Date' not found.")

   
    # Posting Year, Month and Quarter (Notebook Logic)
   
    df["Posting_Year"] = (
        df["Updated_Date"]
        .dt.year
    )

    df["Posting_Month"] = (
        df["Updated_Date"]
        .dt.month_name()
    )

    df["Posting_Quarter"] = (
        "Q"
        + df["Updated_Date"]
            .dt.quarter
            .astype(str)
    )

   
    # Summary
   
    logger.info("Posting Year Distribution")

    for year, count in (
        df["Posting_Year"]
        .value_counts(dropna=False)
        .sort_index()
        .items()
    ):
        logger.info("%-10s : %d", str(year), count)

    logger.info("Posting Month Distribution")

    for month, count in (
        df["Posting_Month"]
        .value_counts(dropna=False)
        .items()
    ):
        logger.info("%-15s : %d", month, count)

    logger.info("Posting Quarter Distribution")

    for quarter, count in (
        df["Posting_Quarter"]
        .value_counts(dropna=False)
        .sort_index()
        .items()
    ):
        logger.info("%-5s : %d", quarter, count)

    logger.info("Posting date feature extraction completed.")

    return df

# Company Size (Hiring Volume)
def extract_company_size(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate company hiring volume based on the number of job postings.

    Input
    -----
    Company

    Output
    ------
    Company_Job_Count
    """

    logger.info("--" * 10 + "Calculating company hiring volume..." + "--" * 10)

   
    # Company Hiring Volume (Notebook Logic)
   
    company_jobs = (
        df.groupby("Company")
          .size()
          .rename("Company_Job_Count")
    )

    df = df.merge(
        company_jobs,
        on="Company",
        how="left"
    )

   
    # Summary
   
    logger.info(
        "Companies Found : %d",
        df["Company"].nunique()
    )

    logger.info(
        "Average Jobs per Company : %.2f",
        df["Company_Job_Count"].mean()
    )

    logger.info(
        "Maximum Jobs by a Company : %d",
        df["Company_Job_Count"].max()
    )

    logger.info("Company hiring volume calculation completed.")

    return df

# Hiring Intensity
def extract_hiring_intensity(df: pd.DataFrame) -> pd.DataFrame:
    """
    Categorize hiring intensity based on company job count.

    Input
    -----
    Company_Job_Count

    Output
    ------
    Hiring_Intensity
    """

    logger.info("--" * 10 + "Calculating hiring intensity..." + "--" * 10)

    if "Company_Job_Count" not in df.columns:
        raise ValueError("Column 'Company_Job_Count' not found.")

   
    # Hiring Intensity (Notebook Logic)
   
    def hiring_size(x):

        if x >= 500:
            return "Very High"

        elif x >= 250:
            return "High"

        elif x >= 100:
            return "Medium"

        else:
            return "Low"

    df["Hiring_Intensity"] = (
        df["Company_Job_Count"]
        .apply(hiring_size)
    )

   
    # Summary
   
    logger.info("Hiring Intensity Distribution")

    distribution = (
        df["Hiring_Intensity"]
        .value_counts(dropna=False)
    )

    for intensity, count in distribution.items():
        logger.info(
            "%-12s : %d",
            intensity,
            count
        )

    logger.info("Hiring intensity calculation completed.")

    return df

# Education Level Extraction
def extract_education_level(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract education level from job descriptions.

    Input
    -----
    Description_text

    Output
    ------
    Education_Level
    """

    logger.info("--" * 10 + "Extracting education level..." + "--" * 10)

    if "Description_text" not in df.columns:
        raise ValueError("Column 'Description_text' not found.")

   
    # Initialize Education Level (Notebook Logic)
   
    df["Education_Level"] = "Not Mentioned"

   
    # Education Patterns (Notebook Logic)
   
    education_patterns = [

        (
            "PhD",
            r"\b(ph\.?d|doctorate|doctoral degree)\b"
        ),

        (
            "MBA",
            r"\b(mba|master of business administration)\b"
        ),

        (
            "Master's",
            r"\b(master'?s degree|masters degree|master degree|graduate degree|m\.?s\.?|msc|mtech|m\.tech|meng|m\.eng)\b"
        ),

        (
            "Bachelor's",
            r"\b(bachelor'?s degree|bachelors degree|bachelor degree|undergraduate degree|b\.?s\.?|bsc|btech|b\.tech|beng|b\.eng)\b"
        ),

        (
            "Diploma",
            r"\b(diploma|associate degree|associate'?s degree)\b"
        ),

        (
            "Degree Required",
            r"\b(degree required|relevant degree|degree in|degree or equivalent|college degree|university degree)\b"
        )
    ]

   
    # Education Extraction (Notebook Logic)
   
    for level, pattern in education_patterns:

        mask = (
            df["Description_text"]
            .str.contains(
                pattern,
                case=False,
                regex=True,
                na=False
            )
        )

        df.loc[
            mask,
            "Education_Level"
        ] = level

   
    # Summary
   
    logger.info("Education Level Distribution")

    distribution = (
        df["Education_Level"]
        .value_counts(dropna=False)
    )

    for level, count in distribution.items():

        logger.info(
            "%-20s : %d",
            level,
            count
        )

    logger.info(
        "Missing Education_Level : %d",
        df["Education_Level"].isna().sum()
    )

    logger.info("Education level extraction completed.")

    return df


# Final EDA
def final_eda(df: pd.DataFrame) -> None:
    """
    Perform final exploratory data analysis on the processed dataset.
    """

    
    logger.info("--"*10+"Final Dataset Validation"+"--"*10)
    

   
    # 1. Dataset Overview
   
    logger.info("DATASET OVERVIEW")
    logger.info("Rows    : %d", df.shape[0])
    logger.info("Columns : %d", df.shape[1])

    logger.info("\n%s", df.describe(include="all").to_string())

   
    # 2. Missing Value Summary
   
    
    logger.info("--"*10+"MISSING VALUE SUMMARY"+"--"*10)
    

    missing = pd.DataFrame({
        "Missing": df.isna().sum(),
        "Percent": round(df.isna().mean() * 100, 2)
    })

    missing = missing.sort_values(
        "Percent",
        ascending=False
    )

    logger.info("\n%s", missing.to_string())

   
    # 3. Duplicate Check
   
    
    logger.info("--"*10+"DUPLICATE ROWS"+"--"*10)
    

    logger.info(
        "Duplicate Rows : %d",
        df.duplicated().sum()
    )

   
    # 4. Numerical Summary
   
    numeric_cols = [
        "Experience_Years",
        "Salary_Min",
        "Salary_Max",
        "Salary_Avg",
        "Skill_Count"
    ]

    numeric_cols = [
        col for col in numeric_cols
        if col in df.columns
    ]

    
    logger.info("--"*10+"NUMERICAL SUMMARY"+"--"*10)
    

    if numeric_cols:
        logger.info(
            "\n%s",
            df[numeric_cols]
            .describe()
            .T
            .to_string()
        )

   
    # 5. Categorical Summary
   
    categorical_cols = [
        "Country",
        "Region",
        "Department",
        "Role_Category",
        "Seniority",
        "Employment_Type",
        "Work_Mode",
        "Experience_Level",
        "Education_Level",
        "Salary_Band"
    ]

    
    logger.info("--"*10+"CATEGORICAL SUMMARY"+"--"*10)
    

    for col in categorical_cols:

        if col not in df.columns:
            continue

        logger.info("-" * 30 + col.upper() + "-" * 30)

        logger.info(
            "\n%s",
            df[col]
            .value_counts(dropna=False)
            .to_string()
        )

    logger.info("Final EDA completed.")


# Save Processed Dataset
def save_processed_data(df: pd.DataFrame) -> None:
    """
    Save the final processed dataset.
    """

    
    logger.info("--"*10+"Saving Processed Dataset"+"--"*10)
    

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    logger.info(
        "Final dataset saved successfully: %s",
        OUTPUT_FILE
    )

    logger.info(
        "Final Dataset Shape : %d rows × %d columns",
        df.shape[0],
        df.shape[1]
    )


# Main
def main():
    """Execute the feature engineering pipeline."""

    
    logger.info("--"*10+"Starting Feature Engineering Pipeline"+"--"*10)
    

    try:
        # ---------------------------------------------------------------------
        # Load Data
        # ---------------------------------------------------------------------
        df = load_cleaned_jobs()

        # ---------------------------------------------------------------------
        # Initial Transformations
        # ---------------------------------------------------------------------
        df = transform_data(df)

        # ---------------------------------------------------------------------
        # Text Preprocessing
        # ---------------------------------------------------------------------
        df = preprocess_text(df)

        # ---------------------------------------------------------------------
        # Skills
        # ---------------------------------------------------------------------
        skill_mapping = load_skill_mapping()

        df = extract_skills(df, skill_mapping)

        generate_skill_summary(df, skill_mapping)

        # ---------------------------------------------------------------------
        # Experience
        # ---------------------------------------------------------------------
        df = extract_experience(df)

        df = extract_experience_level(df)

        # ---------------------------------------------------------------------
        # Salary
        # ---------------------------------------------------------------------
        df = extract_salary(df)

        # ---------------------------------------------------------------------
        # Employment Information
        # ---------------------------------------------------------------------
        df = extract_employment_type(df)

        df = extract_work_mode(df)

        # ---------------------------------------------------------------------
        # Organization Information
        # ---------------------------------------------------------------------
        df = extract_department(df)

        df = extract_seniority(df)

        df = extract_role_category(df)

        # ---------------------------------------------------------------------
        # Geography
        # ---------------------------------------------------------------------
        df = extract_country(df)

        df = extract_region(df)

        # ---------------------------------------------------------------------
        # Education
        # ---------------------------------------------------------------------
        df = extract_education_level(df)

        # ---------------------------------------------------------------------
        # Additional Features
        # ---------------------------------------------------------------------
        df = calculate_skill_count(df)

        df = extract_company_size(df)

        df = extract_hiring_intensity(df)

        # ---------------------------------------------------------------------
        # Final Validation
        # ---------------------------------------------------------------------
        final_eda(df)

        # ---------------------------------------------------------------------
        # Save Dataset
        # ---------------------------------------------------------------------
        save_processed_data(df)

        
        logger.info("--"*10+"Feature Engineering Completed Successfully"+"--"*10)
        

    except Exception as e:
        logger.exception("Feature engineering pipeline failed.")
        raise



# Entry Point
if __name__ == "__main__":
    main()


