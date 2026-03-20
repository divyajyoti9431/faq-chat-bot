"""
Bootstrap: installs deps, then runs uvicorn in-process.
Verbose output so errors appear in preview logs.
"""
import subprocess
import sys
import os

PYTHON = sys.executable
ROOT   = os.path.dirname(os.path.abspath(__file__))

# ── 1. Install deps (verbose so we see any errors) ──────────────────────────
print("[startup] Installing dependencies …", flush=True)
result = subprocess.run(
    [PYTHON, "-m", "pip", "install",
     "fastapi==0.115.5",
     "uvicorn==0.32.0",
     "openai==1.54.3",
     "numpy==2.1.3",
     "pydantic==2.9.2"],
    cwd=ROOT,
)
print(f"[startup] pip exit code: {result.returncode}", flush=True)
if result.returncode != 0:
    print("[startup] ERROR: pip install failed — aborting.", flush=True)
    sys.exit(1)

# ── 2. Verify imports before launching ─────────────────────────────────────
print("[startup] Verifying imports …", flush=True)
try:
    import fastapi; print(f"  fastapi {fastapi.__version__}", flush=True)
    import uvicorn;  print(f"  uvicorn {uvicorn.__version__}", flush=True)
    import openai;   print(f"  openai  {openai.__version__}", flush=True)
    import numpy;    print(f"  numpy   {numpy.__version__}", flush=True)
    import pydantic; print(f"  pydantic {pydantic.__version__}", flush=True)
except ImportError as e:
    print(f"[startup] Import failed: {e}", flush=True)
    sys.exit(1)

# ── 3. Test-import the app itself ───────────────────────────────────────────
os.chdir(ROOT)
print("[startup] Importing app …", flush=True)
try:
    import main  # noqa
    print("[startup] App imported OK.", flush=True)
except Exception as e:
    print(f"[startup] App import FAILED: {e}", flush=True)
    import traceback; traceback.print_exc()
    sys.exit(1)

# ── 4. Run uvicorn in-process ───────────────────────────────────────────────
print("[startup] Starting uvicorn on :8000 …", flush=True)
uvicorn.run("main:app", host="0.0.0.0", port=8000)
