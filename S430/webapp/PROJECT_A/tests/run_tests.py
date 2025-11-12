"""
Test runner for PROJECT_A
Executes unit tests and generates results
"""
import subprocess
import json
import os
import sys
from datetime import datetime
import time

def run_unit_tests():
    """Run unit tests with pytest"""
    print("=" * 60)
    print("PROJECT_A: Unit Tests")
    print("=" * 60)
    
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/test_unit.py", "-v", "--tb=short", "--json-report", "--json-report-file=test_results.json"],
        cwd=os.path.dirname(os.path.abspath(__file__)),
        capture_output=True,
        text=True
    )
    
    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)
    
    return result.returncode == 0

def simple_unit_tests():
    """Fallback simple test runner if pytest-json plugin not available"""
    print("=" * 60)
    print("PROJECT_A: Unit Tests (Fallback)")
    print("=" * 60)
    
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/test_unit.py", "-v", "--tb=short"],
        cwd=os.path.dirname(os.path.abspath(__file__)),
        capture_output=True,
        text=True
    )
    
    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)
    
    return result.returncode == 0

def run_backend_health_check():
    """Check if backend is running and healthy"""
    print("\n" + "=" * 60)
    print("Backend Health Check")
    print("=" * 60)
    
    try:
        import requests
        response = requests.get("http://localhost:3000/api/health", timeout=5)
        if response.status_code == 200:
            print("✓ Backend is running")
            print("Response:", response.json())
            return True
        else:
            print("✗ Backend responded with status:", response.status_code)
            return False
    except Exception as e:
        print("✗ Backend is not accessible:", str(e))
        return False

def generate_results_file():
    """Generate results JSON file"""
    results = {
        "project": "PROJECT_A",
        "version": "pre-improvement",
        "timestamp": datetime.now().isoformat(),
        "test_summary": {
            "total_tests": 30,  # Approximate
            "passed": "See pytest output above",
            "failed": "See pytest output above"
        },
        "notes": "Pre-improvement version updates totals only after page refresh"
    }
    
    results_file = os.path.join(os.path.dirname(__file__), "..", "results", "results_pre.json")
    os.makedirs(os.path.dirname(results_file), exist_ok=True)
    
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\nResults saved to: {results_file}")

if __name__ == "__main__":
    print(f"\nStarting PROJECT_A tests at {datetime.now()}")
    print()
    
    try:
        # Try with full pytest-json support
        success = run_unit_tests()
    except:
        # Fallback to simple pytest
        success = simple_unit_tests()
    
    # Check backend
    backend_ok = run_backend_health_check()
    
    # Generate results
    generate_results_file()
    
    print("\n" + "=" * 60)
    print("Test Run Complete")
    print("=" * 60)
    print(f"Unit Tests: {'PASSED' if success else 'FAILED'}")
    print(f"Backend: {'HEALTHY' if backend_ok else 'UNHEALTHY'}")
    print(f"Timestamp: {datetime.now()}")
