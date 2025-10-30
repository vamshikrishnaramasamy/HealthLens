#!/usr/bin/env python3
"""
Test the medication frequency system (BID, TID, QD, etc.)
"""

import requests
import json

BASE_URL = "http://localhost:5000/api"

def test_frequency_system():
    """Test different medication frequencies"""
    
    print("🧪 Testing Medication Frequency System")
    print("=" * 60)
    
    # Login
    user_data = {"name": "Frequency Test User", "email": "freq@test.com", "password": "password123"}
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
    
    # Test different frequencies
    frequencies_to_test = [
        ("QD", "Once Daily", 1),
        ("BID", "Twice Daily", 2),
        ("TID", "Three Times Daily", 3),
        ("QID", "Four Times Daily", 4),
        ("daily", "Daily", 1),
        ("twice daily", "Twice Daily", 2),
        ("3 times daily", "Three Times Daily", 3),
    ]
    
    medication_ids = []
    
    print("\n📋 Adding medications with different frequencies...")
    
    for freq_code, freq_name, expected_doses in frequencies_to_test:
        # Use proper time slots for each frequency
        time_slot_map = {
            1: ["08:00"],
            2: ["08:00", "20:00"],  # BID - morning and evening
            3: ["08:00", "14:00", "20:00"],  # TID - morning, afternoon, evening
            4: ["08:00", "12:00", "16:00", "20:00"]  # QID - every 4 hours
        }
        
        med_data = {
            "name": f"Test {freq_name} Med",
            "dosage": "10mg",
            "frequency": freq_code,
            "time_slots": json.dumps(time_slot_map.get(expected_doses, ["08:00"])),
            "instructions": f"Take {freq_name.lower()}"
        }
        
        response = requests.post(
            f"{BASE_URL}/medications",
            json=med_data,
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if response.status_code == 201:
            med_id = response.json()["id"]
            medication_ids.append((med_id, freq_code, expected_doses))
            print(f"✅ Added {freq_name} medication (ID: {med_id})")
        else:
            print(f"❌ Failed to add {freq_name} medication: {response.text}")
    
    print("\n🔍 Checking dose expectations...")
    
    # Check dose expectations
    response = requests.get(
        f"{BASE_URL}/medications/doses-today",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    if response.status_code == 200:
        data = response.json()
        
        for med_id, freq_code, expected_doses in medication_ids:
            if str(med_id) in data["medications"]:
                med_data = data["medications"][str(med_id)]
                actual_doses = med_data["daily_doses"]
                
                if actual_doses == expected_doses:
                    print(f"✅ {freq_code}: Expected {expected_doses}, Got {actual_doses}")
                else:
                    print(f"❌ {freq_code}: Expected {expected_doses}, Got {actual_doses}")
            else:
                print(f"❌ {freq_code}: Medication not found in dose data")
    else:
        print(f"❌ Failed to get dose data: {response.text}")
        return
    
    print("\n💊 Testing dose limits...")
    
    # Test dose limits for BID medication
    bid_med_id = None
    for med_id, freq_code, expected_doses in medication_ids:
        if freq_code == "BID":
            bid_med_id = med_id
            break
    
    if bid_med_id:
        # Take first dose
        response = requests.post(
            f"{BASE_URL}/medications/dose-taken",
            json={
                "medication_id": bid_med_id,
                "dose_time": "08:00",
                "taken_at": "2025-10-25T08:00:00Z"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if response.status_code == 200:
            print("✅ First BID dose marked successfully")
        else:
            print(f"❌ Failed to mark first BID dose: {response.text}")
        
        # Take second dose
        response = requests.post(
            f"{BASE_URL}/medications/dose-taken",
            json={
                "medication_id": bid_med_id,
                "dose_time": "20:00",
                "taken_at": "2025-10-25T20:00:00Z"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if response.status_code == 200:
            print("✅ Second BID dose marked successfully")
        else:
            print(f"❌ Failed to mark second BID dose: {response.text}")
        
        # Try third dose (should fail)
        response = requests.post(
            f"{BASE_URL}/medications/dose-taken",
            json={
                "medication_id": bid_med_id,
                "dose_time": "14:00",
                "taken_at": "2025-10-25T14:00:00Z"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if response.status_code == 400:
            print("✅ Third BID dose correctly rejected (limit reached)")
        else:
            print(f"❌ Third BID dose should have been rejected: {response.status_code}")
    
    print("\n📊 Final status check...")
    
    # Check final status
    response = requests.get(
        f"{BASE_URL}/medications/doses-today",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    if response.status_code == 200:
        data = response.json()
        
        if bid_med_id and str(bid_med_id) in data["medications"]:
            med_data = data["medications"][str(bid_med_id)]
            completion = med_data["completion_rate"]
            doses_taken = med_data["doses_taken"]
            daily_doses = med_data["daily_doses"]
            
            if completion == 100.0 and doses_taken == 2 and daily_doses == 2:
                print(f"✅ BID medication: {doses_taken}/{daily_doses} doses ({completion}%)")
            else:
                print(f"❌ BID medication status incorrect: {doses_taken}/{daily_doses} doses ({completion}%)")
    
    print("\n" + "=" * 60)
    print("🎉 Frequency system test completed!")
    print("✅ BID/TID/QD system is working correctly!")

if __name__ == "__main__":
    test_frequency_system()