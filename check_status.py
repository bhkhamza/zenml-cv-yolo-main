#!/usr/bin/env python
"""Check MLOps status and training progress"""
import requests
import json
from datetime import datetime

def check_mlflow():
    """Check MLflow experiments and latest run"""
    try:
        # Get experiments
        r = requests.get("http://localhost:5000/api/2.0/mlflow/experiments/list", timeout=3)
        experiments = r.json().get("experiments", [])
        
        print("\n" + "="*60)
        print("MLFLOW EXPERIMENTS")
        print("="*60)
        
        if not experiments:
            print("No experiments found")
            return
            
        for exp in experiments:
            exp_id = exp["experiment_id"]
            name = exp["name"]
            
            # Get runs for this experiment
            runs_resp = requests.get(
                f"http://localhost:5000/api/2.0/mlflow/runs/search",
                params={"experiment_ids": [exp_id], "max_results": 5},
                timeout=3
            )
            runs = runs_resp.json().get("runs", [])
            
            print(f"\nExperiment: {name} (ID: {exp_id})")
            print(f"  Runs: {len(runs)}")
            
            for run in runs[:3]:
                run_id = run["info"]["run_id"]
                status = run["info"]["status"]
                print(f"    - Run: {run_id[:8]}... (Status: {status})")
                
                # Get params and metrics
                if "data" in run and "params" in run["data"]:
                    params = run["data"].get("params", {})
                    if params:
                        for k, v in list(params.items())[:3]:
                            print(f"      {k}: {v}")
                            
                if "data" in run and "metrics" in run["data"]:
                    metrics = run["data"].get("metrics", {})
                    if metrics:
                        for k, v in list(metrics.items())[:3]:
                            print(f"      {k}: {v.get('value', 'N/A')}")
    except Exception as e:
        print(f"Error checking MLflow: {e}")

def check_services():
    """Check if services are running"""
    print("\n" + "="*60)
    print("SERVICE STATUS")
    print("="*60)
    
    services = {
        "MLflow": "http://localhost:5000/health",
        "ZenML": "http://localhost:8080/api/v1/info",
        "YOLO API": "http://localhost:8000/health",
    }
    
    for service, url in services.items():
        try:
            r = requests.get(url, timeout=2)
            status = "[UP]" if r.status_code < 400 else "[ERROR]"
        except:
            status = "[DOWN]"
        print(f"{service:15} {status}")

if __name__ == "__main__":
    print(f"\nStatus Check - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    check_services()
    check_mlflow()
    print("\n" + "="*60)
