# Setup Guide

## Quick Setup

### Step 1: Install Python Dependencies

```bash
pip install -r project_a/requirements.txt
pip install -r project_b/requirements.txt
```

### Step 2: Install Playwright Browsers

```bash
playwright install chromium
```

Or if using Python module:

```bash
python -m playwright install chromium
```

### Step 3: Verify Setup

Run the setup verification:

```bash
python verify_setup.py
```

### Step 4: Run the Experiment

```bash
python run_experiment.py
```

## Troubleshooting

### Port Conflicts

If ports 3000 or 3001 are in use:

**Windows:**
```cmd
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

**Linux/Mac:**
```bash
lsof -ti:3000 | xargs kill
```

### Playwright Installation Issues

If Playwright tests fail:

```bash
playwright install --force chromium
```

Or reinstall:

```bash
pip uninstall playwright
pip install playwright
playwright install chromium
```

### Python Version

Ensure Python 3.8+ is installed:

```bash
python --version
```

### Missing Dependencies

If you see import errors:

```bash
pip install Flask flask-cors playwright pytest
```

## Manual Testing

### Test Project A

1. Start server: `cd project_a && python app.py`
2. Open browser: http://localhost:3000
3. Try changing quantities - notice totals don't update until refresh

### Test Project B

1. Start server: `cd project_b && python app.py`
2. Open browser: http://localhost:3001
3. Try changing quantities - notice instant updates

## File Structure

```
.
├── project_a/          # Pre-improvement cart
├── project_b/          # Post-improvement cart
├── shared/             # Shared test data
├── results/            # Generated results
├── run_experiment.py   # Main runner (cross-platform)
├── run_all.sh          # Shell script (Linux/Mac)
├── run_all.bat         # Batch script (Windows)
└── generate_report.py  # Report generator
```

