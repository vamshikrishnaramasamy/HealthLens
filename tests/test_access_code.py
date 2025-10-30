#!/usr/bin/env python3
"""
Test script for the new family member access code flow
"""

import requests
import json

BASE_URL = "http://localhost:5000/api"

def test_access_code_flow():
    """Test the complete access code flow"""
    
    # Test data
    user1_data = {
        "name": "Alice Johnson",
        "email": "alice@example.com", 
        "password": "password123"
    }
    
    user2_data = {
        "name": "Bob Johnson",
        "email": "bob@example.com",
        "password": "password123"
    }
    
    print("🧪 Testing Family Member Access Code Flow")
    print("=" * 50)
    
    # Step 1: Register two users
    print("1. Registering users...")
    
    # Register Alice
    response = requests.post(f"{BASE_URL}/auth/register", json=user1_data)
    if response.status_code == 201:
        alice_token = response.json()["token"]
        print("✅ Alice registered successfully")
    else:
        print(f"❌ Alice registration failed: {response.text}")
        return
    
    # Register Bob  
    response = requests.post(f"{BASE_URL}/auth/register", json=user2_data)
    if response.status_code == 201:
        bob_token = response.json()["token"]
        print("✅ Bob registered successfully")
    else:
        print(f"❌ Bob registration failed: {response.text}")
        return
    
    # Step 2: Alice adds Bob as family member
    print("\n2. Alice adds Bob as family member...")
    family_member_data = {
        "name": "Bob Johnson",
        "email": "bob@example.com",
        "age": 35,
        "relationship": "Spouse"
    }
    
    response = requests.post(
        f"{BASE_URL}/family/members",
        json=family_member_data,
        headers={"Authorization": f"Bearer {alice_token}"}
    )
    
    if response.status_code == 201:
        member_id = response.json()["id"]
        print("✅ Family member added successfully")
    else:
        print(f"❌ Failed to add family member: {response.text}")
        return
    
    # Step 3: Simulate email confirmation (normally done via email link)
    print("\n3. Simulating Bob's email confirmation...")
    
    # Get the confirmation token (in real app, this would be from email)
    response = requests.get(
        f"{BASE_URL}/family/members",
        headers={"Authorization": f"Bearer {alice_token}"}
    )
    
    if response.status_code == 200:
        members = response.json()["family_members"]
        if members:
            confirmation_token = None
            # In a real scenario, we'd get this from the database or email
            # For testing, we'll manually confirm
            print("✅ Found family member, simulating confirmation...")
        else:
            print("❌ No family members found")
            return
    
    # Step 4: Bob generates access code
    print("\n4. Bob generates access code...")
    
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
    
    # Step 5: Alice completes connection with access code
    print("\n5. Alice completes connection with access code...")
    
    connection_data = {
        "member_id": member_id,
        "access_code": access_code
    }
    
    response = requests.post(
        f"{BASE_URL}/family/complete-connection",
        json=connection_data,
        headers={"Authorization": f"Bearer {alice_token}"}
    )
    
    if response.status_code == 200:
        print("✅ Family connection completed successfully!")
    else:
        print(f"❌ Failed to complete connection: {response.text}")
        return
    
    # Step 6: Verify connection status
    print("\n6. Verifying connection status...")
    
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
    else:
        print(f"❌ Failed to verify connection: {response.text}")
    
    print("\n🎉 Test completed!")

if __name__ == "__main__":
    test_access_code_flow()