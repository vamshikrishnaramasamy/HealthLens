#!/usr/bin/env python3
"""
Test the new family member flow with access code upfront
"""

import requests
import json

BASE_URL = "http://localhost:5000/api"

def test_new_family_flow():
    """Test the new family member flow"""
    
    print("🧪 Testing New Family Member Flow")
    print("=" * 50)
    
    # Test data
    user1_data = {
        "name": "Alice Johnson",
        "email": "alice@test.com", 
        "password": "password123"
    }
    
    user2_data = {
        "name": "Bob Johnson",
        "email": "bob@test.com",
        "password": "password123"
    }
    
    # Step 1: Login existing users or register new ones
    print("1. Logging in users...")
    
    # Login Alice
    response = requests.post(f"{BASE_URL}/auth/login", json={"email": user1_data["email"], "password": user1_data["password"]})
    if response.status_code == 200:
        alice_token = response.json()["token"]
        print("✅ Alice logged in successfully")
    else:
        # Try to register if login fails
        response = requests.post(f"{BASE_URL}/auth/register", json=user1_data)
        if response.status_code == 201:
            alice_token = response.json()["token"]
            print("✅ Alice registered successfully")
        else:
            print(f"❌ Alice login/register failed: {response.text}")
            return
    
    # Login Bob  
    response = requests.post(f"{BASE_URL}/auth/login", json={"email": user2_data["email"], "password": user2_data["password"]})
    if response.status_code == 200:
        bob_token = response.json()["token"]
        print("✅ Bob logged in successfully")
    else:
        # Try to register if login fails
        response = requests.post(f"{BASE_URL}/auth/register", json=user2_data)
        if response.status_code == 201:
            bob_token = response.json()["token"]
            print("✅ Bob registered successfully")
        else:
            print(f"❌ Bob login/register failed: {response.text}")
            return
    
    # Step 2: Bob generates access code
    print("\n2. Bob generates access code...")
    
    response = requests.post(
        f"{BASE_URL}/auth/generate-access-code",
        headers={"Authorization": f"Bearer {bob_token}"}
    )
    
    if response.status_code == 200:
        access_code = response.json()["access_code"]
        print(f"✅ Access code generated: {access_code}")
    else:
        print(f"❌ Failed to generate access code: {response.text}")
        return
    
    # Step 3: Alice adds Bob using the access code directly
    print("\n3. Alice adds Bob using access code...")
    
    family_member_data = {
        "name": "Bob Johnson",
        "email": "bob@test.com",
        "age": 35,
        "relationship": "Spouse",
        "skip_email": True,
        "access_code": access_code
    }
    
    # This should now work with the new flow
    response = requests.post(
        f"{BASE_URL}/family/members",
        json=family_member_data,
        headers={"Authorization": f"Bearer {alice_token}"}
    )
    
    print(f"Response status: {response.status_code}")
    print(f"Response body: {response.text}")
    
    if response.status_code == 201:
        member_id = response.json()["id"]
        print("✅ Family member added successfully with access code!")
        
        # Step 4: Verify the connection is completed
        print("\n4. Verifying connection status...")
        
        response = requests.get(
            f"{BASE_URL}/family/members",
            headers={"Authorization": f"Bearer {alice_token}"}
        )
        
        if response.status_code == 200:
            members = response.json()["family_members"]
            if members and members[0]["connection_completed"]:
                print("✅ Connection verified - family member is fully connected!")
            else:
                print("❌ Connection not completed")
                print(f"Member data: {members[0] if members else 'No members'}")
        else:
            print(f"❌ Failed to verify connection: {response.text}")
    else:
        print(f"❌ Failed to add family member: {response.text}")
    
    print("\n🎉 Test completed!")

if __name__ == "__main__":
    test_new_family_flow()