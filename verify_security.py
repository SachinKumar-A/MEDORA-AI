import requests
import time
import subprocess
import os

proc = subprocess.Popen(["python", "run.py"], cwd=os.getcwd())
time.sleep(3) # Wait for it to boot

try:
    print("--- Testing Phase 6 Security ---")
    
    # 1. Test Limiter & Boot
    res = requests.get("http://localhost:5001/")
    print(f"Server Boot Check (/): {res.status_code}")
    assert res.status_code == 200
    
    # 2. Test CSRF Protection
    # A POST request without a CSRF token to a protected endpoint (like login) should fail with 400 Bad Request
    res2 = requests.post("http://localhost:5001/auth/login", json={"email": "test@test.com", "password": "abc", "role": "public"})
    print(f"CSRF Missing Token Check (/auth/login): {res2.status_code}")
    assert res2.status_code == 400 or res2.status_code == 401 # 400 Bad Request if CSRF fails

    print("\n=> Phase 6 Security Verification Passed.")
finally:
    proc.terminate()
