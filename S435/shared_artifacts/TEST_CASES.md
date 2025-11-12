# Test Cases and Rationale

- tc1: Normal increment via +/input: verifies immediate UI update (subtotal and total) on quantity change.
- tc2: Manual input valid number: ensures typed changes update UI immediately and server sync is performed.
- tc3: Invalid inputs (0, negative, non-numeric, >max): checks inline validation prevents server sync and gives clear error messages.
- tc4: Large quantity (10,000): ensures validation handles stress cases and prevents unreasonable updates.
- tc5: Network sync failure: checks optimistic UI update and subsequent rollback with user notification when server rejects.

These tests target UX concerns: responsiveness, validation clarity, and error handling under unreliable networks and edge inputs.
