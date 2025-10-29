#!/usr/bin/env python3
"""
Test API endpoints
"""

import requests
import json

def test_health():
    """Test health endpoint"""
    try:
        response = requests.get("http://127.0.0.1:8000/health")
        print(f"Health Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Health check failed: {e}")
        return False

def test_itinerary_generation():
    """Test itinerary generation with a sample request"""
    
    # First, we need to login to get a token
    login_data = {
        'username': 'test@example.com',
        'password': 'testpassword'
    }
    
    try:
        # Try to create a test itinerary request (this will fail without auth, but we can see the error)
        itinerary_data = {
            "destination": "Germany",
            "duration_days": 3,
            "budget_range": "Medium",
            "number_of_travelers": 2,
            "interests": ["Adventure", "Culture", "History"]
        }
        
        headers = {
            'Content-Type': 'application/json',
            'Authorization': 'Bearer fake_token'  # This will fail but we can see the response
        }
        
        response = requests.post(
            "http://127.0.0.1:8000/api/itineraries/generate",
            json=itinerary_data,
            headers=headers
        )
        
        print(f"Itinerary Generation Status: {response.status_code}")
        print(f"Response: {response.text[:500]}...")  # First 500 chars
        
        if response.status_code == 401:
            print("✅ API is responding (authentication required as expected)")
            return True
        elif response.status_code == 200:
            print("✅ API generated itinerary successfully!")
            return True
        else:
            print(f"❌ Unexpected status code: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ API test failed: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing API Endpoints")
    print("=" * 40)
    
    # Test health endpoint
    health_ok = test_health()
    print()
    
    # Test itinerary generation
    itinerary_ok = test_itinerary_generation()
    print()
    
    if health_ok:
        print("✅ API is running and responding!")
    else:
        print("❌ API is not responding properly!")
