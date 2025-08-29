import sys
try:
    import helios
    print("Smoke test: import success ✅")
except Exception as e:
    print("Smoke test: import FAILED ❌", e)
    sys.exit(1)
