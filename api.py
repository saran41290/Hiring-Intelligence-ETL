import time
from fastapi import FastAPI
from run_pipeline import run_pipeline

app = FastAPI(
    title="Hiring Intelligence ETL API",
    version="1.0.0",
    description="REST API for triggering the Hiring Intelligence ETL pipeline."
)


@app.get("/")
def home():
    return {
        "application": "Hiring Intelligence ETL",
        "status": "Running"
    }


@app.post("/run-etl")
def execute_pipeline():

    start = time.time()

    success, results = run_pipeline()

    end = time.time()

    steps = []

    for result in results:
        steps.append({
            "script": result["script"],
            "status": "SUCCESS" if result["return_code"] == 0 else "FAILED",
            "return_code": result["return_code"]
        })

    return {
        "pipeline": "Hiring Intelligence ETL",
        "success": success,
        "execution_time_seconds": round(end - start, 2),
        "total_scripts": len(results),
        "successful_scripts": sum(r["return_code"] == 0 for r in results),
        "failed_scripts": sum(r["return_code"] != 0 for r in results),
        "steps": steps
    }