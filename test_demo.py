import httpx
import uuid
import time

API_URL = "http://127.0.0.1:8000/v1/events"

def send_event(payload):
    try:
        r = httpx.post(API_URL, json=payload)
        decision = r.json()
        print(f"[{decision['decision']}] Reason: {decision['reason_code']} - {decision.get('detail', '')}")
    except Exception as e:
        print("Failed to connect:", e)

if __name__ == "__main__":
    user = "usr_90192"
    
    print("\n--- Event 1: Normal Alert ---")
    ev1 = {
        "user_id": user, "event_type": "PROMO", "message": "Enjoy 20% off!", 
        "source": "marketing", "dedupe_key": str(uuid.uuid4())
    }
    send_event(ev1)
    
    print("\n--- Event 2: Exact Duplicate ---")
    send_event(ev1) # exact same dedupe_key so it should return EXACT_DUPLICATE
    
    print("\n--- Event 3: Semantic/Near Duplicate ---")
    ev3 = {
        "user_id": user, "event_type": "PROMO", "message": "Enjoy a 20% discount off!", 
        "source": "marketing", "dedupe_key": str(uuid.uuid4())
    }
    send_event(ev3)
    
    print("\n--- Simulating High Flow causing Alert Fatigue ---")
    for i in range(1, 7):
        ev = {
            "user_id": user, "event_type": "UPDATE", "message": f"Daily update sequence {i}",
            "source": "system", "dedupe_key": str(uuid.uuid4())
        }
        send_event(ev)
        time.sleep(0.1)
        
    print("\n--- Event X: Urgent Event bypassing Fatigue Limits ---")
    ev_urgent = {
        "user_id": user, "event_type": "FRAUD_ALERT", "message": "Suspicious login attempt detected in Russia.",
        "source": "security", "priority_hint": "AUTO", "dedupe_key": str(uuid.uuid4())
    }
    send_event(ev_urgent)
