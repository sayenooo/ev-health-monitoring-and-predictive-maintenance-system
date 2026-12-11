"""Ensure runtime inventory source compiles without invalid escape warnings."""
from pathlib import Path
import warnings


def test_runtime_inventory_has_no_invalid_escape_warning():
    source = Path(__file__).resolve().parents[1] / "src/healthcar/runtime_inventory.py"
    with warnings.catch_warnings():
        warnings.simplefilter("error", SyntaxWarning)
        warnings.simplefilter("error", DeprecationWarning)
        compile(source.read_text(encoding="utf-8"), str(source), "exec")


def test_runtime_inventory_escape_fix_preserves_baseline_ast():
    import ast
    import hashlib

    source = Path(__file__).resolve().parents[1] / "src/healthcar/runtime_inventory.py"
    fixed = source.read_text(encoding="utf-8")
    marker = chr(96)
    slash = chr(92)
    assert fixed.count(slash * 2 + marker) == 6
    original = fixed.replace(slash * 2 + marker, slash + marker)
    data = original.encode("utf-8")
    blob = hashlib.sha1(b"blob " + str(len(data)).encode() + bytes([0]) + data).hexdigest()
    assert blob == "249fce72706437ca9d43c3fa6e5b950f31a2021d"
    with warnings.catch_warnings(record=True):
        warnings.simplefilter("always")
        old_tree = ast.parse(original)
    with warnings.catch_warnings():
        warnings.simplefilter("error", SyntaxWarning)
        warnings.simplefilter("error", DeprecationWarning)
        new_tree = ast.parse(fixed)
    assert ast.dump(old_tree, include_attributes=False) == ast.dump(new_tree, include_attributes=False)
