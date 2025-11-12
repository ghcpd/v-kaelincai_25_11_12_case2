# Quick Start Guide

## One-Command Execution

```bash
python run_experiment.py
```

This single command will:
1. ✅ Check dependencies
2. ✅ Start both servers
3. ✅ Run all tests
4. ✅ Generate comparison report
5. ✅ Track timing (start, end, duration)

## View Results

After execution, check:

```bash
# Main comparison report
cat results/compare_report.md

# Timing information
cat results/timing.json

# Individual project results
ls project_a/results/
ls project_b/results/
```

## Manual Testing

**Project A (Pre-Improvement):**
```bash
cd project_a
python app.py
# Open http://localhost:3000
```

**Project B (Post-Improvement):**
```bash
cd project_b
python app.py
# Open http://localhost:3001
```

## Timing Information

The experiment tracks:
- **Start Time**: When experiment begins
- **End Time**: When experiment completes
- **Duration**: Total time in seconds/minutes
- **Phase Breakdown**: Time for each phase

All timing data is saved to `results/timing.json` and included in the comparison report.

## Troubleshooting

**Port in use?**
```bash
# Windows
netstat -ano | findstr :3000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:3000 | xargs kill
```

**Missing dependencies?**
```bash
pip install -r project_a/requirements.txt
playwright install chromium
```

**Verify setup?**
```bash
python verify_setup.py
```

