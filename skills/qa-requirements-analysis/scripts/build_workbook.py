#!/usr/bin/env python3
"""
Render the 11-tab Requirement Analysis workbook from a validated package.

Usage:
  python build_workbook.py PACKAGE(.json|dir) OUTPUT.xlsx

The workbook is a pure rendering of the package: every row in the package
becomes a row in its tab, in package order. Nothing is computed or dropped,
so the workbook and the Analysis Package can never disagree. The one
collection not rendered is `user_stories`: its AC rows are rows of the
Requirement Analysis tab already.
"""

import re
import sys
from pathlib import Path

try:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    sys.exit("openpyxl is not installed. Install it with:  python -m pip install openpyxl - "
             "then re-run this command.")

sys.path.insert(0, str(Path(__file__).parent))
from package_io import TABS, as_list, load_package  # noqa: E402

FONT = "Arial"
HEADER_FILL = PatternFill("solid", start_color="1F3864")
HEADER_FONT = Font(name=FONT, bold=True, color="FFFFFF", size=10)
BODY_FONT = Font(name=FONT, size=10)
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
ARABIC = re.compile(r"[\u0600-\u06FF]")

VALUE_FILLS = {
    # statuses
    "Clear": "E2EFDA", "Ready": "E2EFDA", "Consistent": "E2EFDA", "Allowed": "E2EFDA",
    "Ambiguous": "FFF2CC", "Partially Blocked": "FFF2CC", "Partially Testable": "FFF2CC",
    "Conditional": "FFF2CC", "Partially Covered": "FFF2CC",
    "Conflict": "F8CBAD", "Gap": "F8CBAD", "Undefined": "F8CBAD", "Mismatch": "F8CBAD",
    "Not Testable": "F8CBAD", "Not Covered": "F8CBAD", "Denied": "EDEDED", "Removed": "EDEDED",
    "Blocked": "FF9999",
    "READY": "E2EFDA", "PARTIALLY READY": "FFF2CC", "NOT READY": "F8CBAD",
    # severities / levels
    "Critical": "FF9999", "High": "F8CBAD", "Medium": "FFF2CC", "Low": "E2EFDA",
}
COLORED_FIELDS = {"status", "testability", "consistency", "access", "severity",
                  "risk_level", "existing_tc_coverage", "qa_priority", "readiness"}


def cell_value(field, value):
    if field == "step_no":
        return value
    if isinstance(value, list):
        return ", ".join(as_list(value))
    if value is None:
        return ""
    return str(value)


# Collections kept in the package but not rendered: every AC is already a row of
# the Requirement Analysis tab (same ID, text, status and findings), so a
# separate User Stories & AC tab only repeated it.
NOT_RENDERED = {"user_stories"}
SHEETS = [t for t in TABS if t[1] not in NOT_RENDERED]
VERSION_FIELDS = {"version_change", "previous_statement"}


def build(pkg, out_path):
    wb = Workbook()
    wb.remove(wb.active)
    for sheet_name, key, columns in SHEETS:
        if key == "requirements":   # shown only in a new-version update (references/new-version.md)
            columns = [c for c in columns if c[0] not in VERSION_FIELDS
                       or any(r.get(c[0]) for r in pkg.get(key) or [])]
        ws = wb.create_sheet(sheet_name)
        ws.sheet_view.zoomScale = 90
        for c, (_, header, width) in enumerate(columns, start=1):
            cell = ws.cell(row=1, column=c, value=header)
            cell.fill, cell.font, cell.border = HEADER_FILL, HEADER_FONT, BORDER
            cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
            ws.column_dimensions[get_column_letter(c)].width = width
        ws.row_dimensions[1].height = 32
        ws.freeze_panes = "B2"

        rows = pkg.get(key) or []
        if not rows:
            reason = ((pkg.get("meta") or {}).get("empty_tab_reasons") or {}).get(key, "")
            text = "No items identified in the provided sources." + (f" {reason}" if reason else "")
            cell = ws.cell(row=2, column=1, value=text)
            cell.font = BODY_FONT
            cell.alignment = Alignment(wrap_text=False, vertical="top")
            continue

        for r_idx, row in enumerate(rows, start=2):
            for c, (field, _, _) in enumerate(columns, start=1):
                value = cell_value(field, row.get(field))
                # the generator's label for the same idea (2026-12-29); a title that already carries a
                # label (this one, or "Recommended Test" from before) is left as written
                if field == "title" and row.get("basis") == "Recommended" \
                        and not str(value).startswith(("Additional Edge Case — ", "Recommended Test — ")):
                    value = f"Additional Edge Case — Not Explicitly Defined in Source: {value}"
                cell = ws.cell(row=r_idx, column=c, value=value)
                cell.font, cell.border = BODY_FONT, BORDER
                rtl = isinstance(value, str) and bool(ARABIC.search(value))
                cell.alignment = Alignment(
                    wrap_text=True, vertical="top",
                    horizontal="right" if rtl else "left",
                    readingOrder=2 if rtl else 1)
                if field in COLORED_FIELDS and value in VALUE_FILLS:
                    cell.fill = PatternFill("solid", start_color=VALUE_FILLS[value])
        ws.auto_filter.ref = f"A1:{get_column_letter(len(columns))}{len(rows) + 1}"

    meta = pkg.get("meta") or {}
    wb.properties.title = f"{meta.get('project_name', '')} - Requirement Analysis"
    wb.properties.creator = "qa-requirements-analysis"
    wb.save(out_path)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    force = "--force" in sys.argv[1:]
    args = [a for a in sys.argv[1:] if a != "--force"]
    if len(args) != 2:
        sys.exit("Usage: python build_workbook.py PACKAGE(.json|dir) OUTPUT.xlsx [--force]")
    sys.argv = [sys.argv[0]] + args
    try:
        pkg = load_package(sys.argv[1])
    except (OSError, ValueError) as e:
        sys.exit(f"ERROR: cannot read the package {sys.argv[1]}: {e}")
    # Render only what the validator accepts (evaluation 2026-11-16): an invalid enum or a broken link would
    # otherwise reach the workbook the BA reads. --force renders anyway, for inspecting a broken package.
    if not force:
        import subprocess
        res = subprocess.run([sys.executable, str(Path(__file__).with_name("validate_package.py")), sys.argv[1]],
                             capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0:
            errs = [l for l in res.stdout.splitlines() if l.startswith("ERROR")] or \
                   (res.stderr.strip().splitlines()[-1:] if res.stderr.strip() else ["validate_package.py failed with no message"])
            sys.exit("ERROR: the package does not pass validate_package.py - fix it first (SKILL.md Step 8), or pass "
                     "--force to render it for inspection:\n  " + "\n  ".join(errs[:15])
                     + (f"\n  ... {len(errs) - 15} more" if len(errs) > 15 else ""))
    build(pkg, sys.argv[2])
    counts = {name: len(pkg.get(key) or []) for name, key, _ in SHEETS}
    print(f"Workbook written to {sys.argv[2]}")
    for name, n in counts.items():
        print(f"  {name:<30} {n:>5} rows")


if __name__ == "__main__":
    main()
