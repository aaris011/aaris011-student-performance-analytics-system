#!/usr/bin/env python
"""
Simple test script to demonstrate single-subject and overall prediction features
"""
import requests
import json

BASE_URL = "http://localhost:5000/api"

def test_predictions():
    print("=" * 80)
    print("TESTING PREDICTION FEATURES")
    print("=" * 80)
    
    # Test 1: Get available subjects
    print("\n[1] FETCHING AVAILABLE SUBJECTS...")
    print("-" * 80)
    response = requests.get(f"{BASE_URL}/subjects")
    if response.status_code == 200:
        subjects = response.json()
        print("OK - Available Subjects:", subjects)
    else:
        print("ERROR:", response.status_code)
    
    # Test 2: Predict Overall Performance
    print("\n[2] PREDICTING OVERALL PERFORMANCE FOR STUDENT 1...")
    print("-" * 80)
    response = requests.get(f"{BASE_URL}/students/1/predict")
    if response.status_code == 200:
        data = response.json()
        print("OK - Overall Prediction:")
        score = float(data.get('predicted_score', 0))
        avg = float(data.get('average_score', 0))
        print(f"   Predicted Score: {score:.2f}")
        print(f"   Average Score: {avg:.2f}")
        print(f"   Performance Tier: {data.get('performance_tier', 'N/A')}")
        print(f"   Trend: {data.get('trend', 'N/A')}")
    else:
        print(f"ERROR: {response.status_code}")
    
    # Test 3: Predict for Operating System
    print("\n[3] PREDICTING PERFORMANCE FOR OPERATING SYSTEM (STUDENT 1)...")
    print("-" * 80)
    response = requests.get(f"{BASE_URL}/students/1/predict?subject=Operating System")
    if response.status_code == 200:
        data = response.json()
        print("OK - Operating System Prediction:")
        score = float(data.get('predicted_score', 0))
        avg = float(data.get('average_score', 0))
        print(f"   Predicted Score: {score:.2f}")
        print(f"   Average Score: {avg:.2f}")
        print(f"   Performance Tier: {data.get('performance_tier', 'N/A')}")
        print(f"   Trend: {data.get('trend', 'N/A')}")
        print(f"   Subject: {data.get('subject_name', 'N/A')}")
    else:
        print(f"ERROR: {response.status_code}")
    
    # Test 4: Predict for Software Engineering
    print("\n[4] PREDICTING PERFORMANCE FOR SOFTWARE ENGINEERING (STUDENT 1)...")
    print("-" * 80)
    response = requests.get(f"{BASE_URL}/students/1/predict?subject=Software Engineering")
    if response.status_code == 200:
        data = response.json()
        print("OK - Software Engineering Prediction:")
        score = float(data.get('predicted_score', 0))
        avg = float(data.get('average_score', 0))
        print(f"   Predicted Score: {score:.2f}")
        print(f"   Average Score: {avg:.2f}")
        print(f"   Performance Tier: {data.get('performance_tier', 'N/A')}")
        print(f"   Trend: {data.get('trend', 'N/A')}")
    else:
        print(f"ERROR: {response.status_code}")
    
    # Test 5: Predict for different student
    print("\n[5] PREDICTING OVERALL PERFORMANCE FOR STUDENT 50...")
    print("-" * 80)
    response = requests.get(f"{BASE_URL}/students/50/predict")
    if response.status_code == 200:
        data = response.json()
        print("OK - Student 50 Overall Prediction:")
        score = float(data.get('predicted_score', 0))
        avg = float(data.get('average_score', 0))
        print(f"   Predicted Score: {score:.2f}")
        print(f"   Average Score: {avg:.2f}")
        print(f"   Performance Tier: {data.get('performance_tier', 'N/A')}")
        print(f"   Trend: {data.get('trend', 'N/A')}")
    else:
        print(f"ERROR: {response.status_code}")
    
    # Test 6: Predict JAVA for Student 50
    print("\n[6] PREDICTING PERFORMANCE FOR JAVA (STUDENT 50)...")
    print("-" * 80)
    response = requests.get(f"{BASE_URL}/students/50/predict?subject=JAVA")
    if response.status_code == 200:
        data = response.json()
        print("OK - Student 50 JAVA Prediction:")
        score = float(data.get('predicted_score', 0))
        avg = float(data.get('average_score', 0))
        print(f"   Predicted Score: {score:.2f}")
        print(f"   Average Score: {avg:.2f}")
        print(f"   Performance Tier: {data.get('performance_tier', 'N/A')}")
        print(f"   Trend: {data.get('trend', 'N/A')}")
    else:
        print(f"ERROR: {response.status_code}")
    
    print("\n" + "=" * 80)
    print("ALL TESTS COMPLETED!")
    print("=" * 80)

if __name__ == '__main__':
    try:
        test_predictions()
    except Exception as e:
        print(f"Error: {e}")
