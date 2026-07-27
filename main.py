"""
Main entry point for Hiring Intelligence ETL Platform
"""
import sys
from run_pipeline import run_pipeline

def main():
    print()
    print("-------------------Starting Hiring Intelligence ETL Pipeline------------------------------")
    
    success, results = run_pipeline()
    
    print("\nPipeline Status:", success)

    for result in results:
        print("-" * 80)
        print(f"Script      : {result['script']}")
        print(f"Return Code : {result['return_code']}")
    if success:
        print("\nPipeline completed successfully!")
        sys.exit(0)
    else:
        print("\nPipeline execution failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()

    