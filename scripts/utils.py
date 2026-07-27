"""
Common utility functions used across the ETL pipeline.
"""

from pathlib import Path
import pandas as pd
import numpy as np
import logging


def create_directory(path: Path) -> None:
    """
    Create directory if it doesn't already exist.
    """
    path.mkdir(parents=True, exist_ok=True)


def load_csv(filepath: Path) -> pd.DataFrame:
    """
    Load a CSV file.
    """
    return pd.read_csv(filepath)


def save_csv(df: pd.DataFrame, filepath: Path) -> None:
    """
    Save DataFrame to CSV.
    """
    filepath.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(filepath, index=False)


def log_dataframe_info(df: pd.DataFrame, logger: logging.Logger) -> None:
    """
    Log basic dataframe information.
    """
    logger.info(f"Rows : {df.shape[0]}")
    logger.info(f"Columns : {df.shape[1]}")
    logger.info(f"Duplicate Rows : {df.duplicated().sum()}")


def standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardize dataframe column names.
    """
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("-", "_")
        .str.replace("/", "_")
    )
    return df


def trim_string_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove leading/trailing spaces from object columns.
    """
    object_cols = df.select_dtypes(include="object").columns

    for col in object_cols:
        df[col] = df[col].astype(str).str.strip()

    return df


def replace_blank_with_nan(df: pd.DataFrame) -> pd.DataFrame:
    """
    Replace blank strings with NaN.
    """
    return df.replace(r'^\s*$', np.nan, regex=True)


def remove_duplicate_rows(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove duplicate rows.
    """
    return df.drop_duplicates()


def dataframe_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Return dataframe summary.
    """
    return pd.DataFrame({
        "Missing": df.isna().sum(),
        "Unique": df.nunique(),
        "DataType": df.dtypes
    })