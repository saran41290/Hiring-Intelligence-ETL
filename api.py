import time
import uuid
from typing import Dict, Any
from fastapi import FastAPI, BackgroundTasks, HTTPException, status
from run_pipeline import run_pipeline

# app = FastAPI(
#     title="Hiring Intelligence ETL API",
#     version="1.0.0",
#     description="REST API for triggering the Hiring Intelligence ETL pipeline."
# )
app = FastAPI(
    title="Hiring Intelligence ETL API",
    version="2.0.0",
    description="Asynchronous REST API for triggering the Hiring Intelligence ETL pipeline."
)


# In-memory dictionary to store task execution state and history
TASK_STORE: Dict[str, Dict[str, Any]] = {}
def run_pipeline_task(task_id: str):
    """Background worker function that runs the pipeline and updates task status."""
    start_time = time.time()
    
    TASK_STORE[task_id]["status"] = "RUNNING"
    TASK_STORE[task_id]["start_time"] = time.strftime("%Y-%m-%d %H:%M:%S")

    # Run the ETL pipeline
    success, results = run_pipeline()
    end_time = time.time()
    execution_time = round(end_time - start_time, 2)

    # Format step details
    steps = [
        {
            "script": result["script"],
            "status": "SUCCESS" if result["return_code"] == 0 else "FAILED",
            "return_code": result["return_code"]
        }
        for result in results
    ]

    # Store final completion state
    TASK_STORE[task_id].update({
        "status": "SUCCESS" if success else "FAILED",
        "end_time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "execution_time_seconds": execution_time,
        "total_scripts": len(results),
        "successful_scripts": sum(1 for r in results if r["return_code"] == 0),
        "failed_scripts": sum(1 for r in results if r["return_code"] != 0),
        "steps": steps
    })

@app.get("/")
def home():
    return {
        "application": "Hiring Intelligence ETL",
        "status": "Running"
    }

@app.post("/run-etl", status_code=200)
def trigger_pipeline(background_tasks: BackgroundTasks):
    task_id = str(uuid.uuid4())

    TASK_STORE[task_id] = {
        "task_id": task_id,
        "status": "PENDING",
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "results": None
    }

    background_tasks.add_task(run_pipeline_task, task_id)

    # Include success: True so n8n HTTP node triggers know the task started
    return {
        "success": True,
        "message": "ETL pipeline triggered in background",
        "task_id": task_id,
        "status": "PENDING",
        "check_status_url": f"/etl-status/{task_id}"
    }


@app.get("/etl-status/{task_id}")
def get_task_status(task_id: str):
    """Check the execution status and results of an ETL task."""
    if task_id not in TASK_STORE:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task ID '{task_id}' not found."
        )
    
    return TASK_STORE[task_id]

@app.get("/etl-history")
def get_all_tasks():
    """Retrieve history of all triggered tasks."""
    return {
        "total_tasks": len(TASK_STORE),
        "tasks": list(TASK_STORE.values())
    }