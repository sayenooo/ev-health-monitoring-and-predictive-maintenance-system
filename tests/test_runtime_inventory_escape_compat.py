"""Ensure runtime inventory source compiles without invalid escape warnings."""
from pathlib import Path
import warnings


def test_runtime_inventory_has_no_invalid_escape_warning():
    source = Path(__file__).resolve().parents[1] / "src/healthcar/runtime_inventory.py"
    with warnings.catch_warnings():
        warnings.simplefilter("error", SyntaxWarning)
        warnings.simplefilter("error", DeprecationWarning)
        compile(source.read_text(encoding="utf-8"), str(source), "exec")
