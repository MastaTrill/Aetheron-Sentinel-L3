import os
import subprocess
import sys
from pathlib import Path


def test_package_imports_without_eth_account():
    # eth_account is optional (only needed by UnumAttestationAdapter), so
    # importing the package must succeed when it is not installed. Run in a
    # subprocess with eth_account blocked to simulate a clean environment.
    code = (
        "import sys; "
        "sys.modules['eth_account'] = None; "
        "import aetheron_sentinel_l3; "
        "assert 'UnumAttestationAdapter' in dir(aetheron_sentinel_l3)"
    )
    env = dict(os.environ)
    src = Path(__file__).resolve().parents[1] / "src"
    if src.is_dir():
        env["PYTHONPATH"] = os.pathsep.join(
            part for part in [str(src), env.get("PYTHONPATH", "")] if part
        )
    result = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        env=env,
    )
    assert result.returncode == 0, result.stderr
