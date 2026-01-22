#!/usr/bin/env python
"""Quick test of all MLOps services"""
import requests
import sys

print("="*60)
print("MLOps Infrastructure Test")
print("="*60)

tests = {
    "API Health": ("GET", "http://localhost:8000/health"),
    "API Root": ("GET", "http://localhost:8000/"),
    "MLflow": ("GET", "http://localhost:5000/api/2.0/mlflow/experiments/list"),
    "ZenML": ("GET", "http://localhost:8080/api/v1/info"),
}

passed = 0
failed = 0

for test_name, (method, url) in tests.items():
    try:
        r = requests.request(method, url, timeout=3)
        status = "✓" if r.status_code < 400 else "✗"
        print(f"{status} {test_name:20} {r.status_code}")
        if r.status_code < 400:
            passed += 1
        else:
            failed += 1
    except Exception as e:
        print(f"✗ {test_name:20} Error: {str(e)[:40]}")
        failed += 1

print("="*60)
print(f"Results: {passed} passed, {failed} failed")
print("="*60)

sys.exit(0 if failed == 0 else 1)
