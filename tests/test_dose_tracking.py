#!/usr/bin/env python3
"""
Test the new dose tracking system with frequency limits
"""

import requests
import json

BASE_URL = "http://localhost:5000/api"

def test_dose_tracking():
    """Test the dose tracking with frequency limits"""
    
    print("🧪 Testing Dose Tracking System")
    print("=" * 50)
    
    # Register or login
    user_data = {"name": "Test User", "email": "test@dose.com", "password": "password123"}
    response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
    
    if response.status_code == 201:
        token = response.json()["token"]
        print("✅ Registered new user successfully")
    else:
        # Try login if registration fails
        login_data = {"email": user_data["email"], "password": user_data["password"]}
        response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        
        if response.status_code == 200:
            token = response.json()["token"]
            print("✅ Logged in successfully")
        else:
            print(f"❌ Login/Register failed: {response.text}")
            return
    

    
    # Add a BID (twice daily) medication
    med_data = {
        "name": "Test BID Medication",
        "dosage": "10mg",
        "frequency": "BID",  # Twice daily
        "time_slots": json.dumps(["08:00", "20:00"]),
        "instructions": "Take with food"
    }
    
    response = requests.post(
        f"{BASE_URL}/medications",
        json=med_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    
    if response.status_code == 201:
        med_id = response.json()["id"]
        print(f"✅ Added BID medication (ID: {med_id})")
    else:
        print(f"❌ Failed to add medication: {response.text}")
        return
    
    # Test dose tracking API
    print("\n2. Testing dose tracking API...")
    response = requests.get(
        f"{BASE_URL}/medications/doses-today",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Dose tracking API working")
        if str(med_id) in data["medications"]:
            med_doses = data["medications"][str(med_id)]
            print(f"   Daily doses: {med_doses['daily_doses']}")
            print(f"   Doses taken: {med_doses['doses_taken']}")
            print(f"   Completion rate: {med_doses['completion_rate']}%")
        else:
            print("❌ Medication not found in dose tracking")
    else:
        print(f"❌ Dose tracking API failed: {response.text}")
        return
    
    # Test taking first dose
    print("\n3. Taking first dose (08:00)...")
    dose_data = {
        "medication_id": med_id,
        "dose_time": "08:00",
        "taken_at": "2025-10-24T08:00:00Z"
    }
    
    response = requests.post(
        f"{BASE_URL}/medications/dose-taken",
        json=dose_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    
    if response.status_code == 200:
        print("✅ First dose marked as taken")
    else:
        print(f"❌ Failed to mark first dose: {response.text}")
    
    # Test taking second dose
    print("\n4. Taking second dose (20:00)...")
    dose_data = {
        "medication_id": med_id,
        "dose_time": "20:00",
        "taken_at": "2025-10-24T20:00:00Z"
    }
    
    response = requests.post(
        f"{BASE_URL}/medications/dose-taken",
        json=dose_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    
    if response.status_code == 200:
        print("✅ Second dose marked as taken")
    else:
        print(f"❌ Failed to mark second dose: {response.text}")
    
    # Test trying to take a third dose (should fail)
    print("\n5. Trying to take third dose (should fail)...")
    dose_data = {
        "medication_id": med_id,
        "dose_time": "12:00",
        "taken_at": "2025-10-24T12:00:00Z"
    }
    
    response = requests.post(
        f"{BASE_URL}/medications/dose-taken",
        json=dose_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    
    if response.status_code == 400:
        print("✅ Third dose correctly rejected (daily limit reached)")
        print(f"   Error: {response.json().get('error', 'Unknown error')}")
    else:
        print(f"❌ Third dose should have been rejected but got: {response.status_code}")
    
    # Check final dose status
    print("\n6. Checking final dose status...")
    response = requests.get(
        f"{BASE_URL}/medications/doses-today",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    if response.status_code == 200:
        data = response.json()
        if str(med_id) in data["medications"]:
            med_doses = data["medications"][str(med_id)]
            print(f"✅ Final status:")
            print(f"   Daily doses: {med_doses['daily_doses']}")
            print(f"   Doses taken: {med_doses['doses_taken']}")
            print(f"   Completion rate: {med_doses['completion_rate']}%")
            
            if med_doses['doses_taken'] == 2 and med_doses['completion_rate'] == 100:
                print("✅ Dose tracking working correctly!")
            else:
                print("❌ Dose tracking not working as expected")
        else:
            print("❌ Medication not found in final check")
    
    print("\n🎉 Test completed!")

if __name__ == "__main__":
    test_dose_tracking()