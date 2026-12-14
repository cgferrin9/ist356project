"""Smoke tests for the NFL data pipeline and dashboard."""

# =====================================
# IMPORT LIBRARIES
# =====================================
import subprocess
import sys
from pathlib import Path
from streamlit.testing.v1 import AppTest


# =====================================
# PIPELINE SMOKE TEST
# =====================================
def test_pipeline_runs():
    """Check that the data pipeline runs without crashing."""

    for script in ["acquire.py", "clean.py", "analysis.py"]:
        result = subprocess.run(
            [sys.executable, f"code/{script}"],
            capture_output=True,
            text=True,
            timeout=60,
        )

        assert result.returncode == 0, result.stderr

    assert Path("cache/NFL_Contract_Analysis.csv").is_file()
    assert Path("cache/NFL_Contract_Seasons.csv").is_file()


# =====================================
# DASHBOARD SMOKE TEST
# =====================================
def test_dashboard_runs():
    """Check that the Streamlit homepage loads."""

    project_path = Path(__file__).resolve().parents[1] / "code" / "project.py"

    app = AppTest.from_file(project_path)
    app.run(timeout=60)

    assert not app.exception