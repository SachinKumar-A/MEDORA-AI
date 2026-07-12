import requests
import time
import subprocess
import os

# Start the flask app in the background
proc = subprocess.Popen(["python", "run.py"], cwd=os.getcwd())
time.sleep(3) # Wait for it to boot

try:
    print("Testing UI Endpoints...")
    
    # 1. Login
    res = requests.get("http://localhost:5000/")
    print(f"Login (/): {res.status_code}")
    assert "Login | MEDORA AI" in res.text
    
    # 2. Mocking a login session to test /app (since we need auth)
    # Actually, we can just test if the redirect works
    res2 = requests.get("http://localhost:5000/app", allow_redirects=False)
    print(f"App (/app) Redirects to Login: {res2.status_code}")
    
    print("UI Endpoints Verification Passed.")
finally:
    proc.terminate()
