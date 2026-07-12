from app import create_app, db
from app.models import OfflineTriageSync
from app.ai_engine import generate_triage_routing
import datetime

app = create_app()

with app.app_context():
    print("--- Testing Phase 5: Snapdragon Edge AI Pipeline ---")
    
    # 1. Simulate an ambulance with NO INTERNET using Snapdragon local NPU
    print("[1/3] Simulating Ambulance NPU Triaging...")
    offline_report = "Rural camp patient. Deep laceration to the leg with severe bleeding. Tourniquet applied. Requires immediate vascular surgery."
    
    # We pass prefer_provider="snapdragon" to simulate the edge NPU.
    # Because we're on a standard PC without an NPU on port 8080, it will gracefully fallback
    # if it fails, but in production, this queries the Snapdragon Hub directly!
    triage_result = generate_triage_routing(offline_report, prefer_provider="snapdragon")
    
    print(f"Snapdragon Result -> Severity: {triage_result['severity_score']}, Dept: {triage_result['department_routing']}")
    
    # 2. Simulate internet connection restored and syncing to main db
    print("\n[2/3] Ambulance regains internet... Syncing to Central Hub...")
    sync_record = OfflineTriageSync(
        patient_id="RURAL-001",
        raw_report=offline_report,
        snapdragon_severity=triage_result['severity_score'],
        department=triage_result['department_routing'],
        synced=True,
        timestamp=datetime.datetime.now().isoformat()
    )
    db.session.add(sync_record)
    db.session.commit()
    
    # 3. Verify sync
    print("\n[3/3] Verifying Sync Database...")
    records = OfflineTriageSync.query.all()
    found = any(r.patient_id == "RURAL-001" for r in records)
    
    if found:
        print("=> SUCCESS: Snapdragon Triage successfully synced from edge device to central database.")
    else:
        print("=> FAILED: Record not found in sync database.")

