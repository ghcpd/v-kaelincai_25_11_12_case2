# Quick Start Guide

## 🚀 5-Minute Setup

### Step 1: Navigate to Workspace
```bash
cd /root/webapp
```

### Step 2: Install Dependencies
```bash
# Install Python dependencies for both projects
cd PROJECT_A && pip install -r requirements.txt
cd ../PROJECT_B && pip install -r requirements.txt
cd ..
```

### Step 3: Run Complete Experiment
```bash
# Single command to run everything
python run_all.py
```

This will:
- ✓ Run PROJECT_A unit tests
- ✓ Run PROJECT_B unit tests (with benchmarks)
- ✓ Generate comparison report
- ✓ Create results JSON files
- ✓ Output summary metrics

**Expected time:** 2-5 minutes

---

## 🖥️ Testing Individual Projects

### PROJECT_A (Pre-Improvement)
```bash
cd PROJECT_A

# Option 1: Run tests
python tests/run_tests.py

# Option 2: Start web server
python app.py
# Visit: http://localhost:3000
```

### PROJECT_B (Post-Improvement)  
```bash
cd PROJECT_B

# Option 1: Run tests with benchmarks
python tests/run_tests.py

# Option 2: Start web server
python app.py
# Visit: http://localhost:3000
```

---

## 📊 View Results

After running the experiment, check:

### Comparison Report
```bash
# Open in text editor or markdown viewer
less shared/compare_report.md
```

### Results JSON Files
```bash
# Pre-improvement results
cat results/results_pre.json

# Post-improvement results
cat results/results_post.json

# Summary
cat results/aggregate_results.json
```

---

## 🧪 Running Specific Tests

### All unit tests
```bash
cd PROJECT_A
python -m pytest tests/test_unit.py -v
```

### Specific test class
```bash
cd PROJECT_B
python -m pytest tests/test_unit.py::TestPerformance -v
```

### Performance tests only
```bash
python -m pytest tests/test_unit.py::TestPerformance -vv
```

---

## ⚙️ Configuration

### Change Port
Edit `PROJECT_A/app.py` and `PROJECT_B/app.py`:
```python
# Line: app.run(host='127.0.0.1', port=3000)
# Change 3000 to your port
```

### Adjust Test Data
Edit `shared/test_data.json`:
```json
{
  "products": [
    {
      "id": 1,
      "name": "Product Name",
      "price": 999.99,
      "initial_quantity": 1
    }
  ]
}
```

### Modify Latency Simulation
Edit backend `app.py`:
```python
# PROJECT_A: Line with time.sleep(1.0) for latency
# PROJECT_B: Lines with time.sleep(random.uniform(...)) for simulated network
```

---

## 🐛 Troubleshooting

### Port 3000 in use
```bash
# macOS/Linux
lsof -i :3000
kill -9 <PID>

# Windows
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

### pytest not found
```bash
pip install pytest
```

### Import errors
```bash
# Make sure you're in the right directory
cd PROJECT_A  # or PROJECT_B
python -m pytest tests/test_unit.py
```

### Flask not running
```bash
pip install Flask
python app.py
```

---

## 📈 Expected Results

### Unit Tests
```
PROJECT_A: 18 passed in 0.24s ✓
PROJECT_B: 18 passed in 0.35s ✓
```

### Performance Metrics
```
PROJECT_B Latency:
  Average: 127.45ms
  Max: 598.2ms
  Min: 98.1ms
```

### Comparison
```
PROJECT_B is 6-7x faster than PROJECT_A ✓
Correctness identical in both projects ✓
```

---

## 📚 Full Documentation

- **Main README:** `/root/webapp/README.md`
- **PROJECT_A README:** `/root/webapp/PROJECT_A/README.md`
- **PROJECT_B README:** `/root/webapp/PROJECT_B/README.md`
- **Comparison Report:** `/root/webapp/shared/compare_report.md`

---

**Created:** 2025-11-12
