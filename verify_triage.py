from app import create_app
from app.ai_engine import generate_triage_routing

app = create_app()

with app.app_context():
    print("--- Testing AI Triage Pipeline ---")
    
    # Report 1: Minor injury
    report1 = "Patient presents with a suspected clavicle fracture after falling from a bicycle. Vitals stable. No shortness of breath."
    triage1 = generate_triage_routing(report1, prefer_provider="mock")
    
    # Report 2: Major injury
    report2 = "Patient involved in MVA. Severe chest pain, suspected rib fracture, difficulty breathing. HR 120."
    triage2 = generate_triage_routing(report2, prefer_provider="mock")
    
    print("\n[Report 1] Clavicle Fracture")
    print(f"Severity: {triage1['severity_score']} | Emergency: {triage1['emergency_alert']}")
    print(f"Route: {triage1['department_routing']} | Appointment: {triage1['appointment_suggestion']}")

    print("\n[Report 2] Rib Fracture")
    print(f"Severity: {triage2['severity_score']} | Emergency: {triage2['emergency_alert']}")
    print(f"Route: {triage2['department_routing']} | Appointment: {triage2['appointment_suggestion']}")

    assert triage2['severity_score'] > triage1['severity_score'], "Rib fracture should have higher severity!"
    
    print("\n=> Pipeline Verification Passed. Doctor Queue will sort correctly based on severity.")
