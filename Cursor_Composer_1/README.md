# Shopping Cart UX Improvement Evaluation

This repository contains two complete projects demonstrating a UI/UX improvement for shopping cart pricing: transitioning from a page-refresh-required cart to a real-time reactive cart with immediate updates, inline validation, and optimistic server synchronization.

## Project Structure

```
.
├── Project_A_PreImprove_Cart/    # Baseline (stale totals, requires refresh)
├── Project_B_PostImprove_Cart/   # Improved (real-time updates)
├── test_data.json                 # Shared test cases (≥5 scenarios)
├── run_all.sh                     # Master script to run both projects
├── results/                       # Aggregated results and screenshots
└── README.md                      # This file
```

## Quick Start

### Prerequisites

- Python 3.8+
- Node.js (for Playwright browser automation)
- Bash shell (or Git Bash on Windows)

### One-Command Execution

Run the complete evaluation:

```bash
bash run_all.sh
```

This will:
1. Set up both project environments
2. Run Project A tests (baseline)
3. Run Project B tests (improved)
4. Generate comparison report
5. Save all artifacts to `results/`

### Individual Project Execution

#### Project A (Pre-Improvement)

```bash
cd Project_A_PreImprove_Cart
bash setup.sh
bash run_tests.sh
```

#### Project B (Post-Improvement)

```bash
cd Project_B_PostImprove_Cart
bash setup.sh
bash run_tests.sh
```

## Test Scenarios

The evaluation covers 10 test cases:

1. **TC001**: Normal increment via + button
2. **TC002**: Normal decrement via - button
3. **TC003**: Manual input valid number
4. **TC004**: Invalid input: zero quantity
5. **TC005**: Invalid input: negative number
6. **TC006**: Invalid input: non-numeric
7. **TC007**: Invalid input: exceeds maximum
8. **TC008**: Large quantity stress test
9. **TC009**: Network sync failure with rollback
10. **TC010**: Multiple items cart total calculation

## Expected Outputs

### Results Files

- `results/results_pre.json` - Project A test results
- `results/results_post.json` - Project B test results
- `results/compare_report.md` - Comparison report with screenshots

### Screenshots

- `results/screenshot_pre_*.png` - Baseline behavior
- `results/screenshot_post_*.png` - Improved behavior
- `results/screenshot_*_annotated.png` - Highlighted changes (optional)

### Logs

- `results/log_pre.txt` - Project A execution logs
- `results/log_post.txt` - Project B execution logs

## Key Evaluation Criteria

### Correctness
- ✅ Immediate recalculation (<100ms latency)
- ✅ Accurate subtotal and cart total calculations
- ✅ Server synchronization matches UI state

### Validation
- ✅ Clear inline error messages for invalid inputs
- ✅ Prevents submission of invalid quantities
- ✅ Handles edge cases (zero, negative, non-numeric, large numbers)

### Robustness
- ✅ Optimistic UI updates with rollback on server failure
- ✅ Graceful error handling and user feedback
- ✅ Concurrent update handling

### Testing
- ✅ Automated E2E tests using Playwright
- ✅ Unit tests for calculation logic
- ✅ Visual proof via screenshots

## Interpreting Results

### compare_report.md

The comparison report includes:
- **Executive Summary**: Overall pass rates and key metrics
- **Per-Test Analysis**: Before/after screenshots, assertion diffs, latency measurements
- **Recommendations**: Production rollout steps, monitoring suggestions

### Metrics

- **Update Latency**: Time from user action to UI update (target: <100ms)
- **Pass Rate**: Percentage of tests passing
- **Total Accuracy**: Difference between UI totals and server totals

## Production Rollout Recommendations

1. **A/B Testing**: Deploy to 10% of users initially, monitor metrics
2. **Telemetry**: Track update latency, error rates, rollback frequency
3. **Monitoring**: Alert on high rollback rates or sync failures
4. **Accessibility**: Verify screen reader announcements for updated totals
5. **Manual QA**: Test on real devices (mobile/desktop) before full rollout

## Limitations

- **Timing Variability**: Headless browser tests may have different timing than real browsers
- **Network Simulation**: Mocked network failures may not capture all real-world scenarios
- **Visual Regression**: Screenshots may vary across platforms/browsers
- **Concurrency**: Limited testing of simultaneous multi-user edits

## Troubleshooting

### Tests Fail on Windows

Use Git Bash or WSL for shell scripts. Alternatively, run Python scripts directly:

```bash
python Project_A_PreImprove_Cart/tests/test_pre_cart.py
```

### Playwright Browser Not Found

```bash
playwright install chromium
```

### Port Already in Use

Change ports in `server_pre.py` and `server_post.py` if 5000/5001 are occupied.

## Contact

For questions or issues, refer to the test case descriptions in `test_data.json` and individual project READMEs.

