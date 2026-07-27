import subprocess
import sys
from pathlib import Path
import os
import time
from utils.metrics_generator import generate_pipeline_metrics
from utils.execution_history import append_execution_history
PROJECT_ROOT = Path(__file__).parent

SCRIPTS = [
    "scripts/00_load_company_list.py",
    "scripts/01_validate_companies.py",
    "scripts/02_scrape_jobs.py",
    "scripts/03_clean_data.py",
    "scripts/04_feature_engineering.py",
]

def run_pipeline():
    results = []

    start_time = time.time()

    for script in SCRIPTS:

        script_path = PROJECT_ROOT / script

        print(f"\nRunning {script_path.name}")

        env = os.environ.copy()
        env["PYTHONPATH"] = str(PROJECT_ROOT)

        process = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=str(PROJECT_ROOT),
            env=env,
            capture_output=True,
            text=True,
        )

        results.append({
            "script": script_path.name,
            "return_code": process.returncode,
            "stdout": process.stdout,
            "stderr": process.stderr,
        })       

        if process.returncode != 0:

            execution_time = time.time() - start_time

            generate_pipeline_metrics(
                execution_time=execution_time,
                pipeline_status="FAILED",
                processed_file=PROJECT_ROOT / "data" / "processed" / "processed_jobs.csv",
                total_scripts=len(SCRIPTS),
                successful_scripts=len(results) - 1,
                failed_scripts=1
            )

            append_execution_history(
                execution_time=execution_time,
                pipeline_status="FAILED",
                processed_file=PROJECT_ROOT / "data" / "processed" / "processed_jobs.csv",
                total_scripts=len(SCRIPTS),
                successful_scripts=len(results)-1,
                failed_scripts=1
            )
            return False, results
        
    execution_time = time.time() - start_time

    generate_pipeline_metrics(
        execution_time=execution_time,
        pipeline_status="SUCCESS",
        processed_file=PROJECT_ROOT / "data" / "processed" / "processed_jobs.csv",
        total_scripts=len(SCRIPTS),
        successful_scripts=len(SCRIPTS),
        failed_scripts=0
    )

    append_execution_history(
        execution_time=execution_time,
        pipeline_status="SUCCESS",
        processed_file=PROJECT_ROOT / "data" / "processed" / "processed_jobs.csv",
        total_scripts=len(SCRIPTS),
        successful_scripts=len(SCRIPTS),
        failed_scripts=0
    )
    return True, results


