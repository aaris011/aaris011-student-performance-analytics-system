#!/usr/bin/env python3
"""
Quick test script to verify polynomial regression works correctly.
Run: python test_polynomial.py
"""

# Simple test for polynomial regression function
def test_polynomial_regression():
    """Test the polynomial regression implementation."""
    
    # Test data: quadratic pattern y = x^2 + 2x + 3
    # Points: (1,6), (2,11), (3,18), (4,27)
    x_vals = [1, 2, 3, 4]
    y_vals = [6, 11, 18, 27]
    
    # Expected: a=1, b=2, c=3
    
    print("Testing polynomial regression...")
    print(f"Input x: {x_vals}")
    print(f"Input y: {y_vals}")
    print(f"Expected: a=1.0, b=2.0, c=3.0")
    
    # Import and test
    from predictor import _polynomial_regression_2
    
    a, b, c, r_sq = _polynomial_regression_2(x_vals, y_vals)
    
    print(f"Result:   a={a:.4f}, b={b:.4f}, c={c:.4f}, R²={r_sq:.4f}")
    
    # Check if results are close to expected
    tolerance = 0.01
    if abs(a - 1.0) < tolerance and abs(b - 2.0) < tolerance and abs(c - 3.0) < tolerance:
        print("✅ TEST PASSED!")
        return True
    else:
        print("❌ TEST FAILED!")
        print(f"   a error: {abs(a - 1.0)}")
        print(f"   b error: {abs(b - 2.0)}")
        print(f"   c error: {abs(c - 3.0)}")
        return False

def test_with_noisy_data():
    """Test with realistic noisy student performance data."""
    print("\n" + "="*50)
    print("Testing with realistic student data...")
    print("="*50)
    
    # Simulate exam data with improving trend
    x_vals = [1, 2, 3, 4, 5]  # Exam numbers
    y_vals = [55, 62, 68, 75, 81]  # Percentages with improvement
    
    from predictor import _polynomial_regression_2
    
    a, b, c, r_sq = _polynomial_regression_2(x_vals, y_vals)
    
    print(f"Exam data: {list(zip(x_vals, y_vals))}")
    print(f"Fitted polynomial: y = {a:.4f}*x² + {b:.4f}*x + {c:.4f}")
    print(f"R² = {r_sq:.4f}")
    
    # Predict exam 6
    next_exam = 6
    prediction = a * next_exam**2 + b * next_exam + c
    print(f"\nPrediction for exam {next_exam}: {prediction:.2f}%")
    
    # Check R² is reasonable (should be > 0.9 for this clean trend)
    if r_sq > 0.8:
        print("✅ Good fit (R² > 0.8)")
    else:
        print(f"⚠️  Moderate fit (R² = {r_sq})")

if __name__ == '__main__':
    try:
        result1 = test_polynomial_regression()
        test_with_noisy_data()
        
        if result1:
            print("\n✅ All tests passed!")
        else:
            print("\n❌ Some tests failed")
    except Exception as e:
        print(f"❌ Error running tests: {e}")
        import traceback
        traceback.print_exc()
