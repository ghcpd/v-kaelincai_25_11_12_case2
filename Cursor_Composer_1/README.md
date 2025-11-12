# Shopping Cart Pricing Improvement Experiment

## Overview

This experiment demonstrates a real-time shopping cart pricing improvement, comparing two implementations:

- **Project A (Pre-Improvement)**: Cart that requires manual page refresh to update totals
- **Project B (Post-Improvement)**: Cart with real-time updates, inline validation, and error handling

## Project Structure

```
.
├── project_a/              # Pre-improvement implementation
│   ├── index.html         # Frontend (requires refresh)
│   ├── app.py             # Flask backend
│   ├── tests/             # Test suite
│   │   ├── test_calculations.py
│   │   └── test_e2e.py
│   ├── requirements.txt
│   └── run_tests.sh
├── project_b/              # Post-improvement implementation
│   ├── index.html         # Frontend (real-time updates)
│   ├── app.py             # Flask backend
│   ├── tests/             # Test suite
│   │   ├── test_calculations.py
│   │   └── test_e2e.py
│   ├── requirements.txt
│   └── run_tests.sh
├── shared/                 # Shared resources
│   └── test_data.json     # Canonical test cases
├── results/                # Generated results and reports
├── run_all.sh             # Master execution script
├── generate_report.py     # Report generation script
└── README.md              # This file
```

## Quick Start

### Prerequisites

- Python 3.8+
- Node.js (for Playwright browser automation)
- Bash shell (or Git Bash on Windows)

### Installation

1. **Install Python dependencies:**

```bash
# Install dependencies for both projects
pip install -r project_a/requirements.txt
pip install -r project_b/requirements.txt
```

2. **Install Playwright browsers:**

```bash
playwright install chromium
```

### Running the Experiment

#### Option 1: Run Everything with Python (Recommended - Cross-platform)

```bash
python run_experiment.py
```

This will:
1. Check and install dependencies if needed
2. Start Project A server on port 3000
3. Run Project A tests
4. Start Project B server on port 3001
5. Run Project B tests
6. Generate comparison report with timing information

#### Option 2: Run Everything with Shell Scripts

**Linux/Mac:**
```bash
bash run_all.sh
```

**Windows:**
```cmd
run_all.bat
```

#### Option 3: Run Projects Individually

**Project A:**
```bash
cd project_a
python app.py  # Start server in one terminal
# In another terminal:
bash run_tests.sh
```

**Project B:**
```bash
cd project_b
python app.py  # Start server in one terminal
# In another terminal:
bash run_tests.sh
```

### Viewing Results

After running tests, check:

- **Comparison Report**: `results/compare_report.md`
- **Project A Results**: `project_a/results/results_pre.json`
- **Project B Results**: `project_b/results/results_post.json`
- **Screenshots**: `project_a/results/screenshot_pre_*.png` and `project_b/results/screenshot_post_*.png`
- **Logs**: `project_a/results/log_pre.txt` and `project_b/results/log_post.txt`

## Manual Testing

### Project A (Pre-Improvement)

1. Start server: `cd project_a && python app.py`
2. Open browser: http://localhost:3000
3. Try incrementing/decrementing quantities
4. Notice totals don't update until you click "Refresh Totals"

### Project B (Post-Improvement)

1. Start server: `cd project_b && python app.py`
2. Open browser: http://localhost:3001
3. Try incrementing/decrementing quantities
4. Notice totals update instantly
5. Try invalid inputs (e.g., 100 or -5) to see inline validation

## Key Differences

### Project A (Pre-Improvement)
- ❌ Totals only update after clicking "Refresh Totals" button
- ❌ No immediate feedback on quantity changes
- ❌ Basic browser validation only
- ❌ No error handling UI

### Project B (Post-Improvement)
- ✅ Real-time total updates on any quantity change
- ✅ Instant visual feedback with animations
- ✅ Inline validation with error messages
- ✅ Optimistic updates with graceful rollback on errors
- ✅ Better error handling and user feedback

## Test Coverage

### Unit Tests
- Calculation accuracy
- Edge cases (zero, negative, large numbers)
- Multiple quantity changes

### E2E Tests
- User interactions (increment, decrement, manual input)
- Latency measurements
- Error scenario handling
- Screenshot capture

## Evaluation Criteria

1. **Correctness**: Accurate calculations and instant updates
2. **Completeness**: Handling of edge cases and errors
3. **Performance**: Latency measurements and perceived speed
4. **User Experience**: Visual feedback, validation, error handling

## Troubleshooting

### Port Already in Use

If port 3000 or 3001 is already in use:

```bash
# Find and kill process
# Windows:
netstat -ano | findstr :3000
taskkill /PID <PID> /F

# Linux/Mac:
lsof -ti:3000 | xargs kill
```

### Playwright Issues

If Playwright tests fail:

```bash
playwright install --force chromium
```

### Python Import Errors

Ensure you're in the correct directory and dependencies are installed:

```bash
pip install -r project_a/requirements.txt
pip install -r project_b/requirements.txt
```

## Technical Details

### Backend (Flask)
- RESTful API endpoints
- Simulated network delays
- Random failure simulation (10% chance)
- CORS enabled for local development

### Frontend
- Vanilla JavaScript (no frameworks)
- Tailwind CSS for styling
- Real-time DOM updates
- Optimistic UI updates

### Testing
- Playwright for E2E automation
- pytest for unit tests
- Automated screenshot capture
- Latency measurement

## License

This is an experimental project for demonstration purposes.

## Contact

For questions or issues, please refer to the test logs and comparison report.

