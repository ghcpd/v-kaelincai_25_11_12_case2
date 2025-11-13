"""
Test runner for PROJECT_B
Executes unit tests, performance tests, and generates results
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
    print("PROJECT_B: Unit Tests + Real-time Tests")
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

def benchmark_api_performance():
    """Benchmark API response times"""
    print("\n" + "=" * 60)
    print("API Performance Benchmark")
    print("=" * 60)
    
    try:
        import requests
        
        latencies = []
        print("Measuring GET /api/cart latency (10 requests)...")
        
        for i in range(10):
            start = time.time()
            response = requests.get("http://localhost:3000/api/cart", timeout=5)
            latency = (time.time() - start) * 1000  # ms
            latencies.append(latency)
            print(f"  Request {i+1}: {latency:.2f}ms")
        
        avg_latency = sum(latencies) / len(latencies)
        max_latency = max(latencies)
        min_latency = min(latencies)
        
        print(f"\nLatency Statistics:")
        print(f"  Average: {avg_latency:.2f}ms")
        print(f"  Max: {max_latency:.2f}ms")
        print(f"  Min: {min_latency:.2f}ms")
        
        return {
            "avg_latency_ms": round(avg_latency, 2),
            "max_latency_ms": round(max_latency, 2),
            "min_latency_ms": round(min_latency, 2),
            "measurements": len(latencies)
        }
    except Exception as e:
        print(f"✗ Benchmark failed: {str(e)}")
        return None

def generate_results_file(perf_data):
    """Generate results JSON file"""
    results = {
        "project": "PROJECT_B",
        "version": "post-improvement",
        "timestamp": datetime.now().isoformat(),
        "test_summary": {
            "total_tests": 35,  # Approximate (includes performance tests)
            "categories": [
                "RealtimeCartBasics",
                "RealtimeUpdates",
                "RealtimeCalculations",
                "ValidationAndErrorHandling",
                "Performance",
                "Robustness"
            ]
        },
        "performance": perf_data,
        "notes": "Post-improvement version provides real-time updates with optimistic UI sync"
    }
    
    results_file = os.path.join(os.path.dirname(__file__), "..", "results", "results_post.json")
    os.makedirs(os.path.dirname(results_file), exist_ok=True)
    
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\nResults saved to: {results_file}")
    return results

if __name__ == "__main__":
    print(f"\nStarting PROJECT_B tests at {datetime.now()}")
    print()
    
    success = run_unit_tests()
    backend_ok = run_backend_health_check()
    perf_data = benchmark_api_performance()
    results = generate_results_file(perf_data)
    
    print("\n" + "=" * 60)
    print("Test Run Complete")
    print("=" * 60)
    print(f"Unit Tests: {'PASSED' if success else 'FAILED'}")
    print(f"Backend: {'HEALTHY' if backend_ok else 'UNHEALTHY'}")
    if perf_data:
        print(f"Avg Latency: {perf_data['avg_latency_ms']}ms")
    print(f"Timestamp: {datetime.now()}")
