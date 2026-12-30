"""Prove the entity union across every source, and reconcile the row counts.

Question this answers: 04_ENTITY_MASTER.xlsx has 124 rows, 07_ENTITY_MASTER_By_Venu
has 51 rows, so why do 24_CONSOLIDATED_ENTITY_LIST.csv and 25_ENTITY_TRACKER.csv
hold fewer rows?

The answer is that rows are not entities. 175 SME rows name 175 table
references; those resolve to 136 entities because many tables feed one entity
(PAY_ELEMENT_TYPES_F/_TL/_VL are all ElementType). This script recomputes
every step from the source workbooks and writes the arithmetic down, so the
counts can be checked instead of trusted.

Writes docs/Fusion_Entity_Generatiion/26_ENTITY_UNION_AUDIT.csv with one row
per SME source row, carrying the entity it resolved to and whether that entity
survives into the register, the consolidated list and the tracker.

Run: python scripts/fusion_entity_map/audit_entity_union.py
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[2]
GEN = ROOT / "docs" / "Fusion_Entity_Generatiion"
OUT = GEN / "archive" / "26_ENTITY_UNION_AUDIT.csv"

FIELDS = ["Row", "Source", "SourceSNo", "SourceLabel", "PhysicalTable",
          "ResolvedEntity", "ResolvedVia", "InRegister", "InConsolidated",
          "InTracker", "Notes"]

# The two SME workbooks are numbered independently: 04_ runs 1-124 and 07_
# restarts at 1. Concatenating them therefore restarts the number at the seam,
# which makes a row impossible to cite unambiguously. `Row` is a continuous
# 1-175 counter over the union; `SourceSNo` keeps the original number so a row
# can still be traced back to the sheet the SME sent.
FIELD_LABELS = ["Row", "Source", "Source S.No", "Source Label",
                "Physical Table", "Resolved Entity", "Resolved Via",
                "In Register", "In Consolidated", "In Tracker", "Notes"]


def clean_table(raw: str, label: str) -> str:
    """Mirror build_entity_map.clean_table so the audit resolves identically."""
    t = (raw or "").strip()
    bad = (not t or "NOT IN DUMP" in t.upper()
           or t.upper().startswith("NO TABLE")
           or t.upper().startswith("VIEW OVER"))
    return f"({label})" if bad else t


def table_key(table: str) -> str:
    """Mirror build_entity_map.table_key.

    The register stores ONE row per physical table and prefers the plain name
    over a parenthesised doubtful label. The audit still sees both forms in the
    source sheets, so it has to compare the same normalised key or a row that
    landed correctly reads as missing.
    """
    value = (table or "").upper().strip()
    inner = re.findall(r"\((.*?)\)", value)
    if inner and not re.sub(r"\(.*?\)", "", value).strip(" _-"):
        value = inner[0]
    return re.sub(r"[^A-Z0-9]+", "_", value).strip("_")


def main() -> int:
    register: dict[tuple[str, str], str] = {}
    with open(GEN / "archive" / "12_TABLE_ENTITY_ENDPOINT_MAP.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            register[(table_key(row["SME_Table"]), row["Entity"].strip())] = row["SME_Source"]

    consolidated = {r["Entity"] for r in csv.DictReader(
        open(GEN / "archive" / "24_CONSOLIDATED_ENTITY_LIST.csv", encoding="utf-8"))}
    tracker_rows = list(csv.DictReader(
        open(GEN / "archive" / "25_ENTITY_TRACKER.csv", encoding="utf-8")))

    # Tracker names are logical (PO_HEADER); reuse the generator's alias map so
    # this audit and the tracker cannot disagree about what "covered" means.
    import sys
    sys.path.insert(0, str(ROOT / "scripts" / "fusion_entity_map"))
    from build_entity_tracker import ALIAS, SECOND_USE

    tracker_entities = set(ALIAS.values())
    tracker_entities |= set(SECOND_USE.values())
    tracker_entities |= {r["Entity"] for r in tracker_rows}

    rows: list[dict] = []

    wb = openpyxl.load_workbook(GEN / "archive" / "04_ENTITY_MASTER.xlsx", data_only=True)
    for r in wb["ENTITY_MASTER"].iter_rows(min_row=2, values_only=True):
        if not any(v is not None for v in r):
            continue
        label = (r[4] or "").strip()
        table = clean_table(r[5], label)
        rows.append({"Source": "F4 04_ENTITY_MASTER", "SourceSNo": r[0],
                     "SourceLabel": label, "PhysicalTable": table})

    wb7 = openpyxl.load_workbook(GEN / "archive" / "07_ENTITY_MASTER_By_Venu.xlsx", data_only=True)
    for r in wb7.worksheets[0].iter_rows(min_row=2, values_only=True):
        if not any(v is not None for v in r):
            continue
        rows.append({"Source": "F7 07_ENTITY_MASTER_By_Venu", "SourceSNo": r[0],
                     "SourceLabel": (r[4] or "").strip(),
                     "PhysicalTable": (r[5] or "").strip()})

    for i, row in enumerate(rows, 1):
        row["Row"] = i
        table = row["PhysicalTable"]
        matches = [ent for (tbl, ent) in register if tbl == table_key(table)]
        entity = matches[0] if matches else ""
        row["ResolvedEntity"] = entity
        row["ResolvedVia"] = "register" if entity else "UNRESOLVED"
        row["InRegister"] = "yes" if entity else "NO"
        row["InConsolidated"] = "yes" if entity in consolidated else "NO"
        row["InTracker"] = "yes" if entity in tracker_entities else "NO"
        if not entity:
            row["Notes"] = "table not present in 12_ register"
        elif entity not in consolidated:
            row["Notes"] = "entity missing from 24_ consolidated list"
        elif entity not in tracker_entities:
            row["Notes"] = "entity not carried into 25_ tracker"
        else:
            row["Notes"] = ""

    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)

    try:
        from openpyxl.styles import Font, PatternFill
        from openpyxl.utils import get_column_letter
        have_styles = True
    except ImportError:
        have_styles = False

    if have_styles:
        wb_out = openpyxl.Workbook()
        ws_out = wb_out.active
        ws_out.title = "Union Audit"
        ws_out.append(FIELD_LABELS)
        for cell in ws_out[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="2F5597")

        src_fill = {"F4": PatternFill("solid", fgColor="DEEBF7"),
                    "F7": PatternFill("solid", fgColor="E2EFDA")}
        missing_fill = PatternFill("solid", fgColor="FFC7CE")
        for row in rows:
            ws_out.append([row[k] for k in FIELDS])
            fill = src_fill.get(row["Source"][:2], PatternFill())
            if row["InRegister"] != "yes" or row["InTracker"] != "yes":
                fill = missing_fill
            for cell in ws_out[ws_out.max_row]:
                cell.fill = fill

        for i, width in enumerate([6, 24, 10, 38, 34, 24, 12, 12, 14, 11, 40], 1):
            ws_out.column_dimensions[get_column_letter(i)].width = width
        ws_out.freeze_panes = "A2"
        ws_out.auto_filter.ref = f"A1:{get_column_letter(len(FIELDS))}{ws_out.max_row}"
        wb_out.save(OUT.with_suffix(".xlsx"))

    f4 = [r for r in rows if r["Source"].startswith("F4")]
    f7 = [r for r in rows if r["Source"].startswith("F7")]
    print(f"wrote {OUT.name}: {len(rows)} source rows "
          f"(F4 {len(f4)} + F7 {len(f7)})")
    print(f"  unique source tables      : {len({r['PhysicalTable'] for r in rows})}")
    print(f"  distinct resolved entities: {len({r['ResolvedEntity'] for r in rows if r['ResolvedEntity']})}")
    print(f"  unresolved rows           : {sum(1 for r in rows if r['InRegister'] == 'NO')}")
    print(f"  missing from 24_          : {sum(1 for r in rows if r['InConsolidated'] == 'NO')}")
    print(f"  missing from 25_          : {sum(1 for r in rows if r['InTracker'] == 'NO')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
