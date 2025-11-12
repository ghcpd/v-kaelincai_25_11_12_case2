"""Main experiment runner with timing tracking"""
import subprocess
import sys
import os
import time
import json
from datetime import datetime

def run_command(cmd, shell=False):
    """Run a command and return success status"""
    try:
        if shell:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        else:
            result = subprocess.run(cmd, capture_output=True, text=True)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def main():
    """Run the complete experiment with timing"""
    
    # Record start time
    start_time = time.time()
    start_datetime = datetime.now()
    
    print("=" * 60)
    print("Shopping Cart Pricing Improvement Experiment")
    print("=" * 60)
    print(f"Start Time: {start_datetime.strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Create results directory
    os.makedirs('results', exist_ok=True)
    os.makedirs('project_a/results', exist_ok=True)
    os.makedirs('project_b/results', exist_ok=True)
    
    timing_data = {
        "start_time": start_datetime.isoformat(),
        "phases": []
    }
    
    # Phase 1: Install dependencies
    print("Phase 1: Checking dependencies...")
    phase_start = time.time()
    
    # Check if dependencies are installed
    try:
        import flask
        import playwright
        import pytest
        print("  ✓ Dependencies available")
    except ImportError:
        print("  Installing dependencies...")
        success, stdout, stderr = run_command([sys.executable, '-m', 'pip', 'install', '-r', 'project_a/requirements.txt'])
        if success:
            run_command([sys.executable, '-m', 'pip', 'install', '-r', 'project_b/requirements.txt'])
            print("  ✓ Dependencies installed")
        else:
            print(f"  ✗ Failed to install dependencies: {stderr}")
            return 1
    
    timing_data["phases"].append({
        "name": "dependency_check",
        "duration_seconds": time.time() - phase_start
    })
    
    # Phase 2: Start Project A server
    print("\nPhase 2: Starting Project A server...")
    phase_start = time.time()
    
    # Check if Windows or Unix
    is_windows = sys.platform.startswith('win')
    
    if is_windows:
        server_a = subprocess.Popen([sys.executable, 'project_a/app.py'], 
                                    stdout=open('results/server_a.log', 'w'),
                                    stderr=subprocess.STDOUT)
    else:
        server_a = subprocess.Popen([sys.executable, 'project_a/app.py'],
                                    stdout=open('results/server_a.log', 'w'),
                                    stderr=subprocess.STDOUT)
    
    time.sleep(3)  # Wait for server to start
    print("  ✓ Project A server started on port 3000")
    
    timing_data["phases"].append({
        "name": "start_project_a",
        "duration_seconds": time.time() - phase_start
    })
    
    # Phase 3: Run Project A tests
    print("\nPhase 3: Running Project A tests...")
    phase_start = time.time()
    
    if is_windows:
        success, stdout, stderr = run_command('project_a\\run_tests.bat', shell=True)
    else:
        success, stdout, stderr = run_command(['bash', 'project_a/run_tests.sh'])
    
    if success:
        print("  ✓ Project A tests completed")
    else:
        print(f"  ⚠ Project A tests had issues: {stderr[:200]}")
    
    timing_data["phases"].append({
        "name": "test_project_a",
        "duration_seconds": time.time() - phase_start,
        "success": success
    })
    
    # Phase 4: Start Project B server
    print("\nPhase 4: Starting Project B server...")
    phase_start = time.time()
    
    if is_windows:
        server_b = subprocess.Popen([sys.executable, 'project_b/app.py'],
                                    stdout=open('results/server_b.log', 'w'),
                                    stderr=subprocess.STDOUT)
    else:
        server_b = subprocess.Popen([sys.executable, 'project_b/app.py'],
                                    stdout=open('results/server_b.log', 'w'),
                                    stderr=subprocess.STDOUT)
    
    time.sleep(3)  # Wait for server to start
    print("  ✓ Project B server started on port 3001")
    
    timing_data["phases"].append({
        "name": "start_project_b",
        "duration_seconds": time.time() - phase_start
    })
    
    # Phase 5: Run Project B tests
    print("\nPhase 5: Running Project B tests...")
    phase_start = time.time()
    
    if is_windows:
        success, stdout, stderr = run_command('project_b\\run_tests.bat', shell=True)
    else:
        success, stdout, stderr = run_command(['bash', 'project_b/run_tests.sh'])
    
    if success:
        print("  ✓ Project B tests completed")
    else:
        print(f"  ⚠ Project B tests had issues: {stderr[:200]}")
    
    timing_data["phases"].append({
        "name": "test_project_b",
        "duration_seconds": time.time() - phase_start,
        "success": success
    })
    
    # Phase 6: Stop servers
    print("\nPhase 6: Stopping servers...")
    phase_start = time.time()
    
    try:
        server_a.terminate()
        server_b.terminate()
        time.sleep(1)
        server_a.kill()
        server_b.kill()
    except:
        pass
    
    print("  ✓ Servers stopped")
    
    timing_data["phases"].append({
        "name": "stop_servers",
        "duration_seconds": time.time() - phase_start
    })
    
    # Phase 7: Generate report
    print("\nPhase 7: Generating comparison report...")
    phase_start = time.time()
    
    success, stdout, stderr = run_command([sys.executable, 'generate_report.py'])
    
    if success:
        print("  ✓ Comparison report generated")
    else:
        print(f"  ⚠ Report generation had issues: {stderr[:200]}")
    
    timing_data["phases"].append({
        "name": "generate_report",
        "duration_seconds": time.time() - phase_start,
        "success": success
    })
    
    # Record end time
    end_time = time.time()
    end_datetime = datetime.now()
    total_duration = end_time - start_time
    
    timing_data["end_time"] = end_datetime.isoformat()
    timing_data["total_duration_seconds"] = total_duration
    
    # Save timing data
    with open('results/timing.json', 'w') as f:
        json.dump(timing_data, f, indent=2)
    
    # Print summary
    print("\n" + "=" * 60)
    print("Experiment Complete")
    print("=" * 60)
    print(f"Start Time: {start_datetime.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"End Time:   {end_datetime.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Duration:   {total_duration:.2f} seconds ({total_duration/60:.2f} minutes)")
    print()
    print("Results available in:")
    print("  - results/compare_report.md")
    print("  - results/timing.json")
    print("  - project_a/results/")
    print("  - project_b/results/")
    print()
    
    return 0

if __name__ == '__main__':
    sys.exit(main())

