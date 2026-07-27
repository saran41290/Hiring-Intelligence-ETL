from pathlib import Path
from datetime import datetime
import pandas as pd


def append_execution_history(
    execution_time,
    pipeline_status,
    processed_file,
    total_scripts,
    successful_scripts,
    failed_scripts,
):

    processed_file = Path(processed_file)

    df = pd.read_csv(processed_file)

    history = {

        "Run Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),

        "Pipeline Status": pipeline_status,

        "Execution Time (sec)": round(execution_time, 2),

        "Total Scripts": total_scripts,

        "Successful Scripts": successful_scripts,

        "Failed Scripts": failed_scripts,

        "Jobs Processed": len(df),

        "Companies": df["Company"].nunique(),

        "Countries": df["Country"].nunique(),

        "Departments": df["Department"].nunique(),

        "Average Salary": round(df["Salary_Avg"].mean(), 2),

        "Missing Salary": (
            df["Salary_Available"]
            .astype(str)
            .str.strip()
            .str.lower()
            .eq("no")
            .sum()
        ),

        "Duplicate Jobs": df["Job_ID"].duplicated().sum()

    }

    output = processed_file.parents[2] / "monitoring" / "execution_history.csv"

    output.parent.mkdir(exist_ok=True)

    history_df = pd.DataFrame([history])

    if output.exists():

        history_df.to_csv(
            output,
            mode="a",
            header=False,
            index=False
        )

    else:

        history_df.to_csv(
            output,
            index=False
        )

    print(f"Execution history updated : {output}")