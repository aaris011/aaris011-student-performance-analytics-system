#!/usr/bin/env python
"""
Test script to demonstrate single-subject and overall prediction features
"""
import requests
import json

BASE_URL = "http://localhost:5000/api"

def test_predictions():
    print("=" * 80)
    print("TESTING PREDICTION FEATURES")
    print("=" * 80)
    
    # Test 1: Get available subjects
    print("\n1️⃣  FETCHING AVAILABLE SUBJECTS...")
    print("-" * 80)
    response = requests.get(f"{BASE_URL}/subjects")
    if response.status_code == 200:
        subjects = response.json()
        print(f"✅ Available Subjects: {subjects}")
    else:
        print(f"❌ Error: {response.status_code}")
    
    # Test 2: Predict Overall Performance
    print("\n2️⃣  PREDICTING OVERALL PERFORMANCE FOR STUDENT 1...")
    print("-" * 80)
    response = requests.get(f"{BASE_URL}/students/1/predict")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Overall Prediction:")
        score = float(data.get('predicted_score', 0))
        avg = float(data.get('average_score', 0))
        print(f"   - Predicted Score: {score:.2f}")
        print(f"   - Average Score: {avg:.2f}")
        print(f"   - Performance Tier: {data.get('performance_tier', 'N/A')}")
        print(f"   - Trend: {data.get('trend', 'N/A')}")
    else:
        print(f"❌ Error: {response.status_code} - {response.text}")
    
    # Test 3: Predict for Operating System
    print("\n3️⃣  PREDICTING PERFORMANCE FOR 'Operating System' SUBJECT...")
    print("-" * 80)
    response = requests.get(f"{BASE_URL}/students/1/predict?subject=Operating System")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Operating System Prediction:")
        score = float(data.get('predicted_score', 0))
        avg = float(data.get('average_score', 0))
        print(f"   - Predicted Score: {score:.2f}")
        print(f"   - Average Score: {avg:.2f}")
        print(f"   - Performance Tier: {data.get('performance_tier', 'N/A')}")
        print(f"   - Trend: {data.get('trend', 'N/A')}")
        print(f"   - Subject: {data.get('subject_name', 'N/A')}")
    else:
        print(f"❌ Error: {response.status_code} - {response.text}")
    
    # Test 4: Predict for Software Engineering
    print("\n4️⃣  PREDICTING PERFORMANCE FOR 'Software Engineering' SUBJECT...")
    print("-" * 80)
    response = requests.get(f"{BASE_URL}/students/1/predict?subject=Software Engineering")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Software Engineering Prediction:")
        score = float(data.get('predicted_score', 0))
        avg = float(data.get('average_score', 0))
        print(f"   - Predicted Score: {score:.2f}")
        print(f"   - Average Score: {avg:.2f}")
        print(f"   - Performance Tier: {data.get('performance_tier', 'N/A')}")
        print(f"   - Trend: {data.get('trend', 'N/A')}")
        print(f"   - Subject: {data.get('subject_name', 'N/A')}")
    else:
        print(f"❌ Error: {response.status_code} - {response.text}")
    
    # Test 5: Predict for different student
    print("\n5️⃣  PREDICTING OVERALL PERFORMANCE FOR STUDENT 50...")
    print("-" * 80)
    response = requests.get(f"{BASE_URL}/students/50/predict")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Student 50 Overall Prediction:")
        score = float(data.get('predicted_score', 0))
        avg = float(data.get('average_score', 0))
        print(f"   - Predicted Score: {score:.2f}")
        print(f"   - Average Score: {avg:.2f}")
        print(f"   - Performance Tier: {data.get('performance_tier', 'N/A')}")
        print(f"   - Trend: {data.get('trend', 'N/A')}")
    else:
        print(f"❌ Error: {response.status_code} - {response.text}")
    
    # Test 6: Predict JAVA for Student 50
    print("\n6️⃣  PREDICTING PERFORMANCE FOR 'JAVA' SUBJECT (STUDENT 50)...")
    print("-" * 80)
    response = requests.get(f"{BASE_URL}/students/50/predict?subject=JAVA")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Student 50 JAVA Prediction:")
        score = float(data.get('predicted_score', 0))
        avg = float(data.get('average_score', 0))
        print(f"   - Predicted Score: {score:.2f}")
        print(f"   - Average Score: {avg:.2f}")
        print(f"   - Performance Tier: {data.get('performance_tier', 'N/A')}")
        print(f"   - Trend: {data.get('trend', 'N/A')}")
        print(f"   - Subject: {data.get('subject_name', 'N/A')}")
    else:
        print(f"❌ Error: {response.status_code} - {response.text}")
    
    print("\n" + "=" * 80)
    print("✅ ALL TESTS COMPLETED!")
    print("=" * 80)

if __name__ == '__main__':
    try:
        test_predictions()
    except Exception as e:
        print(f"❌ Error: {e}")
