#!/usr/bin/env python3
"""
Test the full flow: register user, login, create itinerary
"""

import requests
import json
import time

BASE_URL = "http://127.0.0.1:8000"

def test_full_flow():
    """Test the complete user flow"""
    print("🧪 Testing Full User Flow")
    print("=" * 50)
    
    # Step 1: Register a test user
    print("1️⃣ Registering test user...")
    register_data = {
        "name": "Test User",
        "email": f"test_{int(time.time())}@example.com",
        "password": "testpassword123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/auth/register", json=register_data)
        if response.status_code == 200:
            print("✅ User registered successfully!")
        else:
            print(f"⚠️ Registration response: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Registration failed: {e}")
        return
    
    # Step 2: Login
    print("\n2️⃣ Logging in...")
    login_data = {
        'username': register_data['email'],
        'password': register_data['password']
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/auth/login", data=login_data)
        if response.status_code == 200:
            token_data = response.json()
            access_token = token_data['access_token']
            print("✅ Login successful!")
        else:
            print(f"❌ Login failed: {response.status_code} - {response.text}")
            return
    except Exception as e:
        print(f"❌ Login failed: {e}")
        return
    
    # Step 3: Create itinerary
    print("\n3️⃣ Creating Germany itinerary...")
    itinerary_data = {
        "destination": "Germany",
        "duration_days": 3,
        "budget_range": "Medium",
        "number_of_travelers": 2,
        "interests": ["Adventure", "Culture", "History"]
    }
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {access_token}'
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/itineraries/generate",
            json=itinerary_data,
            headers=headers
        )
        
        if response.status_code == 200:
            itinerary = response.json()
            print("✅ Itinerary created successfully!")
            print(f"📋 Title: {itinerary.get('title', 'N/A')}")
            print(f"📍 Destination: {itinerary.get('destination', 'N/A')}")
            
            # Show activities from first day
            if itinerary.get('days') and len(itinerary['days']) > 0:
                first_day = itinerary['days'][0]
                print(f"\n📅 Day 1 - {first_day.get('theme', 'No theme')}")
                activities = first_day.get('activities', [])
                for i, activity in enumerate(activities[:3], 1):
                    name = activity.get('name', 'Unknown')
                    category = activity.get('category', 'N/A')
                    location = activity.get('location', 'N/A')
                    print(f"   {i}. {name}")
                    print(f"      Category: {category}")
                    print(f"      Location: {location}")
                    
                    # Check if it's a real place (not generic)
                    if any(word in name.lower() for word in ['experience', 'activity', 'adventure']):
                        print(f"      ❌ GENERIC NAME DETECTED!")
                    else:
                        print(f"      ✅ Real place name")
                    print()
            
            return itinerary.get('id')
        else:
            print(f"❌ Itinerary creation failed: {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Itinerary creation failed: {e}")
        return None

if __name__ == "__main__":
    itinerary_id = test_full_flow()
    if itinerary_id:
        print(f"\n🎯 SUCCESS! New itinerary created with ID: {itinerary_id}")
        print(f"🌐 View it at: http://localhost:5173/itinerary/{itinerary_id}")
    else:
        print("\n❌ Test failed - check the logs above")
