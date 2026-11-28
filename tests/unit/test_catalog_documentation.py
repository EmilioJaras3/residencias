"""Keep the human-readable operation catalogue aligned with both runners."""

import ast
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "docs" / "catalogo-operaciones.md"


def _direct_operation_ids() -> list[str]:
    tree = ast.parse((ROOT / "scripts" / "run_catalog.py").read_text(encoding="utf-8"))
    main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    return [
        node.args[0].value
        for node in ast.walk(main)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "run_op"
        and node.args
        and isinstance(node.args[0], ast.Constant)
        and isinstance(node.args[0].value, str)
    ]


def _api_operation_ids() -> list[str]:
    tree = ast.parse((ROOT / "scripts" / "run_catalog_api.py").read_text(encoding="utf-8"))
    main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    calls = next(
        node.value
        for node in main.body
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "calls" for target in node.targets)
    )
    return [row.elts[0].value for row in calls.elts if isinstance(row, ast.Tuple)]


def test_catalogue_documents_every_operation_and_required_fields() -> None:
    text = CATALOG.read_text(encoding="utf-8")
    rows = {
        match.group(1): match.group(0)
        for match in re.finditer(r"^\| `((?:OP-[A-Z]+-\d{2}|API-\d{2}))` \|[^\n]*$", text, re.MULTILINE)
    }
    expected = _direct_operation_ids() + _api_operation_ids()

    assert len(expected) == 29
    assert len(set(expected)) == 29
    assert set(rows) == set(expected)
    assert all(len(row.split("|")) >= 8 for row in rows.values())
