#!/usr/bin/env python3
"""
Test script to verify real place fetching functionality
"""

import asyncio
import json
from langgraph_travel_planner import TravelPlannerGraph

# Use the new API key
GROQ_API_KEY = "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"

async def test_place_fetching():
    """Test the place fetching functionality"""
    print("🧪 Testing Real Place Fetching")
    print("=" * 50)
    
    # Initialize the travel planner
    planner = TravelPlannerGraph(groq_api_key=GROQ_API_KEY)
    
    # Test cases
    test_cases = [
        {
            "destination": "Germany",
            "interests": ["Adventure", "Culture", "History"]
        },
        {
            "destination": "Sri Lanka", 
            "interests": ["Adventure", "Culture"]
        },
        {
            "destination": "New York",
            "interests": ["Culture", "Food", "Museums"]
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n🎯 Test Case {i}: {test_case['destination']}")
        print(f"   Interests: {', '.join(test_case['interests'])}")
        print("-" * 40)
        
        try:
            # Test AI place fetching
            places = await planner.fetch_real_places_for_destination(
                test_case["destination"], 
                test_case["interests"]
            )
            
            if places:
                print(f"✅ Found {len(places)} places:")
                for j, place in enumerate(places[:5], 1):  # Show first 5
                    source = place.get('source', 'AI')
                    print(f"   {j}. {place.get('name', 'Unknown')} ({source})")
                    print(f"      Category: {place.get('category', 'N/A')}")
                    print(f"      Location: {place.get('location', 'N/A')}")
                    print()
            else:
                print("❌ No places found!")
                
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
    
    # Test full itinerary generation
    print("\n🎯 Testing Full Itinerary Generation")
    print("=" * 50)
    
    test_request = {
        "destination": "Germany",
        "duration_days": 3,
        "budget_range": "Medium",
        "number_of_travelers": 2,
        "interests": ["Adventure", "Culture", "History"]
    }
    
    try:
        result = await planner.generate_travel_plan(test_request)
        
        if result and result.get('days'):
            print(f"✅ Generated itinerary for {test_request['destination']}")
            print(f"   Days: {len(result['days'])}")
            
            # Show activities from first day
            if result['days']:
                first_day = result['days'][0]
                print(f"\n📅 Day 1 - {first_day.get('theme', 'No theme')}")
                for activity in first_day.get('activities', [])[:3]:
                    print(f"   • {activity.get('name', 'Unknown activity')}")
        else:
            print("❌ No itinerary generated!")
            
    except Exception as e:
        print(f"❌ Error generating itinerary: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_place_fetching())
