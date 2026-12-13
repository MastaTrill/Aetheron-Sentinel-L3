#!/usr/bin/env bash
set -euo pipefail

export PYTHONPATH=src

python -m unittest -v tests.test_interceptor
python -m unittest -v tests.test_readiness
python -m unittest -v tests.test_rpc_integration
python -m unittest -v tests.test_pq_backend
python -m unittest -v tests.test_unum_attestation
python scripts/run_staging_windows.py
python scripts/bug_bounty_repro_harness.py
