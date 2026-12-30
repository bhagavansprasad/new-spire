#!/usr/bin/env python3
"""Generate the KG *module dictionary* seed for one Fusion module.

The dictionary is the "plot everything" record: one `kg_module_object` row per
Fusion table/view of the module and one `kg_module_column` row per column, so
no prompt can ask for a table or column that is not known. It is the physical
side of the investigation and is kept current with each module.

Sources (never hand-edited):
  * docs/fusion_applications/dossiers/<app>/tables.json   (oedmf, 26D)
  * docs/fusion_applications/dossiers/<app>/views.json    (oedmf, 26D)
  * docs/fusion_applications/dossiers/<app>/pod_objects.csv   (ALL_OBJECTS probe)
  * docs/fusion_applications/dossiers/<app>/pod_columns.csv   (ALL_TAB_COLUMNS probe)

The dossier's `foreign_keys` / `indexes` lists come from
`scripts/scrape_oedmf_constraints.py` (the oedmf FK and Index sections, which
the pod cannot supply: ALL_CONSTRAINTS exposes no P/R rows for FA_*).

The pod probe is what sets `verified`. A column documented but absent from the
pod keeps `verified = 'N'`; a column only the pod has is still seeded (the pod
is the running system) with `datatype_source = 'PROBE'`.

Output: scripts/sql/modules/<app>/<module>.sql (one file per module — the
single `kg_schema.sql` seed is already 17k lines and must not grow per module).
`scripts/rebuild_kg.py` loads every `scripts/sql/modules/*/*.sql` after the
core schema.

Usage:
  python scripts/sql/gen_module_dict_kg.py \
      --application Financials --module Assets \
      --dossier docs/fusion_applications/dossiers/financials \
      --out scripts/sql/modules/financials/assets.sql
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Oracle VARCHAR2 limits used by the DDL (bytes).
MAX_OBJECT_NAME = 128
MAX_COLUMN_NAME = 128
MAX_DESCRIPTION = 4000
MAX_COLUMN_DESCRIPTION = 2000
MAX_OBJECT_LIST = 1000       # base_tables
MAX_PK_LIST = 512
# Window 07 (2026-12-20), Receivables: a function-based index publishes its
# whole expression list, so index_columns runs longer than a PK/FK column
# list (RA_INTERFACE_LINES_ALL: 581 and 613 chars).  DDL is VARCHAR2(1024).
MAX_INDEX_LIST = 1024
MAX_VIEW_QUERY = 4000        # CLOB, but kept as one literal line
MAX_URL = 512
MAX_FLEXFIELD = 512


def _sql_str(value: str | None, limit: int, what: str) -> str:
    """A single-quoted Oracle literal, truncated-safe and length-asserted."""
    text = "" if value is None else str(value)
    text = text.replace("\r\n", " ").replace("\r", " ").replace("\n", " ")
    text = " ".join(text.split())
    if len(text) > limit:
        raise AssertionError(f"{what}: value of {len(text)} chars exceeds {limit}")
    return "'" + text.replace("'", "''") + "'"


def _sql_clob(value: str | None, max_bytes: int = 3000) -> str:
    """A CLOB value as concatenated TO_CLOB(...) literals.

    Oracle caps a string literal at 4000 bytes, so a view Query longer than
    that (12 Cash Management views, up to 42 KB) cannot be one literal.
    Split on a character boundary by UTF-8 byte length.
    """
    text = "" if value is None else str(value)
    text = text.replace("\r\n", " ").replace("\r", " ").replace("\n", " ")
    text = " ".join(text.split())
    if not text:
        return "NULL"
    chunks: list[str] = []
    cur: list[str] = []
    size = 0
    for ch in text:
        b = len(ch.encode("utf-8"))
        if size + b > max_bytes:
            chunks.append("".join(cur))
            cur = []
            size = 0
        cur.append(ch)
        size += b
    if cur:
        chunks.append("".join(cur))
    parts = ["TO_CLOB('" + c.replace("'", "''") + "')" for c in chunks]
    return " || ".join(parts) if len(parts) > 1 else parts[0]


def _sql_num(value: str | None) -> str:
    text = "" if value is None else str(value).strip()
    if not text:
        return "NULL"
    try:
        int(text)
    except ValueError:
        return "NULL"
    return text


def _read_pod_csv(path: Path) -> list[dict]:
    """Read a runsql.sh CSV, dropping its 'N row(s)' status lines."""
    raw = path.read_text().splitlines()
    keep = [ln for ln in raw if not ln.strip().endswith("row(s)") and ln.strip()]
    if not keep:
        return []
    return list(csv.DictReader(keep))


def _load_dossier(dossier: Path, module: str | None = None) -> tuple[list[dict], dict]:
    """Read the dossier extracts; keep only one module's objects when asked.

    The dossier is per APPLICATION (Step 6 storage rule: `module` on every row),
    so a module-2 run must filter — the first version returned every object and
    would have seeded Assets twice into the Cash Management dictionary.
    """
    tables = json.loads((dossier / "tables.json").read_text())
    views = json.loads((dossier / "views.json").read_text())
    meta = dict(tables["meta"])
    objects = list(tables["objects"]) + list(views["objects"])
    if module:
        wanted = module.casefold()
        objects = [
            o for o in objects
            if (o.get("module") or meta.get("module") or "").casefold() == wanted
        ]
    return objects, meta


def _pk_columns(obj: dict) -> list[str]:
    cols: list[str] = []
    for pk in obj.get("primary_key") or []:
        for entry in pk.get("columns") or []:
            for part in str(entry).split(","):
                part = part.strip()
                if part:
                    cols.append(part)
    return cols


def build_rows(
    objects: list[dict],
    meta: dict,
    pod_objects: dict[str, str],
    pod_columns: dict[str, dict[str, dict]],
    application: str,
    module: str,
) -> tuple[list[dict], list[dict]]:
    obj_rows: list[dict] = []
    col_rows: list[dict] = []
    seen_objects: set[str] = set()
    for obj in objects:
        name = obj["name"]
        if name in seen_objects:
            raise AssertionError(f"duplicate object in dossier: {name}")
        seen_objects.add(name)

        is_view = (obj.get("object_type") or "").upper() == "VIEW"
        pod_cols = pod_columns.get(name, {})
        verified_obj = "Y" if name in pod_objects else "N"

        doc_cols = [c["name"] for c in obj.get("columns") or []]
        if len(doc_cols) != len(set(doc_cols)):
            raise AssertionError(f"{name}: duplicate column names in dossier")
        for c in doc_cols:
            if len(c) > MAX_COLUMN_NAME:
                raise AssertionError(f"{name}.{c}: column name exceeds {MAX_COLUMN_NAME}")

        obj_rows.append(
            {
                "object_name": name,
                "application": application,
                "module": module,
                "object_type": "VIEW" if is_view else "TABLE",
                "owner": obj.get("owner"),
                "schema_name": obj.get("schema"),
                "description": obj.get("description"),
                "page_url": obj.get("page_url"),
                "primary_key_cols": ",".join(_pk_columns(obj)),
                "base_tables": ",".join(obj.get("base_tables_derived") or []),
                "view_query": obj.get("query") if is_view else None,
                "source_release": meta.get("release"),
                "source_doc": meta.get("doc_id"),
                "module_role": "PRIMARY",
                "verified": verified_obj,
            }
        )

        # Every documented column, in documented order, then any pod-only column.
        ordered = [(c, True) for c in doc_cols]
        for c in pod_cols:
            if c not in doc_cols:
                ordered.append((c, False))

        for idx, (col_name, in_doc) in enumerate(ordered, start=1):
            doc_col = next(
                (c for c in obj.get("columns") or [] if c["name"] == col_name), {}
            ) if in_doc else {}
            pod = pod_cols.get(col_name)

            if pod:
                datatype = (pod.get("DATA_TYPE") or "").strip() or None
                char_len = (pod.get("CHAR_LENGTH") or "").strip()
                data_length = char_len if char_len not in ("", "0") else None
                precision = (pod.get("DATA_PRECISION") or "").strip() or None
                scale = (pod.get("DATA_SCALE") or "").strip() or ""
                not_null = "Y" if (pod.get("NULLABLE") or "").strip() == "N" else "N"
                ordinal = (pod.get("ORDINAL") or "").strip() or str(idx)
                datatype_source = "PROBE"
                verified = "Y"
            else:
                datatype = (doc_col.get("datatype") or "").strip() or None
                data_length = (doc_col.get("length") or "").strip() or None
                precision = (doc_col.get("precision") or "").strip() or None
                scale = ""
                not_null = "Y" if (doc_col.get("not_null") or "").strip() == "Yes" else "N"
                ordinal = str(idx)
                datatype_source = "DOC" if datatype else "UNKNOWN"
                verified = "N"

            col_rows.append(
                {
                    "object_name": name,
                    "column_name": col_name,
                    "ordinal": ordinal,
                    "datatype": datatype,
                    "data_length": data_length,
                    "data_precision": precision,
                    "data_scale": scale,
                    "not_null": not_null,
                    "description": doc_col.get("comments"),
                    "flexfield_mapping": doc_col.get("flexfield_mapping"),
                    "datatype_source": datatype_source,
                    "verified": verified,
                }
            )
    return obj_rows, col_rows


def build_constraint_rows(
    objects: list[dict], obj_rows: list[dict]
) -> tuple[list[dict], list[dict]]:
    """FK edges (child column list -> parent) and indexes from the oedmf pages.

    The oedmf FK table lists a row for every table that carries an FK *or* is
    referenced by one. We keep the rows whose child is one of this module's
    objects (525 for Assets); rows whose child is outside the dictionary (10 for
    Assets: PJC_*/AP_* tables that point in) are excluded — the child is not in
    the module, so they belong to whichever module owns that table.

    A row whose parent is outside the dictionary (103 for Assets: GL_LEDGERS,
    PER_PERSONS, ...) is kept with `parent_in_dict='N'` so the dependency is
    visible; `parent_columns` is empty for those.

    `parent_columns` is DERIVED from the parent's documented PK or a documented
    unique index whose column list matches — never guessed.
    """
    by_name: dict[str, dict] = {o["name"].upper(): o for o in objects}
    pk_by_name: dict[str, list[str]] = {
        r["object_name"].upper(): [c for c in (r["primary_key_cols"] or "").split(",") if c]
        for r in obj_rows
    }

    fk_rows: list[dict] = []
    index_rows: list[dict] = []
    seen_fk: set[tuple[str, str, str]] = set()

    for obj in objects:
        name = obj["name"]
        for fk in obj.get("foreign_keys") or []:
            child = (fk.get("table") or "").strip().upper()
            if child != name.upper():
                continue  # an incoming FK owned by another table
            parent = (fk.get("references") or "").strip().upper()
            cols = [c.strip().upper() for c in fk.get("columns") or [] if c.strip()]
            if not parent or not cols:
                continue
            key = (name, ",".join(cols), parent)
            if key in seen_fk:
                continue
            seen_fk.add(key)

            parent_columns = ""
            parent_match = ""
            if parent in by_name:
                pk_cols = [c.upper() for c in pk_by_name.get(parent, [])]
                unique_idxs = [
                    (
                        (idx.get("name") or ""),
                        [c.strip().upper() for c in idx.get("columns") or [] if c.strip()],
                    )
                    for idx in by_name[parent].get("indexes") or []
                    if (idx.get("uniqueness") or "") == "Unique"
                ]
                if pk_cols and len(pk_cols) == len(cols):
                    # Oracle FKs reference a primary or unique key; the oedmf
                    # page lists only the child's columns, so a count match
                    # against the parent's PK binds them positionally.
                    parent_columns = ",".join(pk_cols)
                    parent_match = "PK"
                else:
                    exact = [i for i in unique_idxs if i[1] == cols]
                    if exact:
                        parent_columns = ",".join(exact[0][1])
                        parent_match = "UK:" + exact[0][0]
                    else:
                        by_count = [i for i in unique_idxs if len(i[1]) == len(cols)]
                        if len(by_count) == 1:
                            # The child names the columns differently; the only
                            # unique key of that width on the parent binds them
                            # positionally (e.g. FA_MASS_ADDITIONS.
                            # ASSET_CATEGORY_ID -> FA_CATEGORY_BOOKS.CATEGORY_ID).
                            parent_columns = ",".join(by_count[0][1])
                            parent_match = "UK_POS:" + by_count[0][0]

            fk_rows.append(
                {
                    "child_object": name,
                    "fk_columns": ",".join(cols),
                    "parent_object": parent,
                    "parent_in_dict": "Y" if parent in by_name else "N",
                    "parent_columns": parent_columns,
                    "parent_match": parent_match,
                    "source": "DOC",
                }
            )

        for idx in obj.get("indexes") or []:
            idx_name = (idx.get("name") or "").strip()
            cols = [c.strip().upper() for c in idx.get("columns") or [] if c.strip()]
            if not idx_name or not cols:
                continue
            index_rows.append(
                {
                    "object_name": name,
                    "index_name": idx_name,
                    "uniqueness": (idx.get("uniqueness") or "").strip() or None,
                    "index_tablespace": (idx.get("tablespace") or "").strip() or None,
                    "index_columns": ",".join(cols),
                }
            )

    return fk_rows, index_rows


OBJECT_COLS = (
    "object_name", "application", "module", "object_type", "owner", "schema_name",
    "description", "page_url", "primary_key_cols", "base_tables", "view_query",
    "source_release", "source_doc", "module_role", "verified",
)

COLUMN_COLS = (
    "object_name", "column_name", "ordinal", "datatype", "data_length",
    "data_precision", "data_scale", "not_null", "description",
    "flexfield_mapping", "datatype_source", "verified",
)

FK_COLS = (
    "child_object", "fk_columns", "parent_object", "parent_in_dict",
    "parent_columns", "parent_match", "source",
)

INDEX_COLS = (
    "object_name", "index_name", "uniqueness", "index_tablespace", "index_columns",
)


def _object_values(row: dict) -> str:
    return ", ".join(
        [
            _sql_str(row["object_name"], MAX_OBJECT_NAME, "object_name"),
            _sql_str(row["application"], 64, "application"),
            _sql_str(row["module"], 64, "module"),
            _sql_str(row["object_type"], 16, "object_type"),
            _sql_str(row["owner"], 32, "owner"),
            _sql_str(row["schema_name"], 64, "schema_name"),
            _sql_str(row["description"], MAX_DESCRIPTION, "description"),
            _sql_str(row["page_url"], MAX_URL, "page_url"),
            _sql_str(row["primary_key_cols"], MAX_PK_LIST, "primary_key_cols"),
            _sql_str(row["base_tables"], MAX_OBJECT_LIST, "base_tables"),
            _sql_clob(row["view_query"]),
            _sql_str(row["source_release"], 16, "source_release"),
            _sql_str(row["source_doc"], 64, "source_doc"),
            _sql_str(row["module_role"], 16, "module_role"),
            _sql_str(row["verified"], 1, "verified"),
        ]
    )


def _column_values(row: dict) -> str:
    not_null = row["not_null"] or "N"
    return ", ".join(
        [
            _sql_str(row["object_name"], MAX_OBJECT_NAME, "object_name"),
            _sql_str(row["column_name"], MAX_COLUMN_NAME, "column_name"),
            _sql_num(row["ordinal"]),
            _sql_str(row["datatype"], 64, "datatype"),
            _sql_str(row["data_length"], 32, "data_length"),
            _sql_str(row["data_precision"], 16, "data_precision"),
            _sql_str(row["data_scale"], 16, "data_scale"),
            _sql_str(not_null, 1, "not_null"),
            _sql_str(row["description"], MAX_COLUMN_DESCRIPTION, "description"),
            _sql_str(row["flexfield_mapping"], MAX_FLEXFIELD, "flexfield_mapping"),
            _sql_str(row["datatype_source"], 16, "datatype_source"),
            _sql_str(row["verified"], 1, "verified"),
        ]
    )


def _fk_values(row: dict) -> str:
    return ", ".join(
        [
            _sql_str(row["child_object"], MAX_OBJECT_NAME, "child_object"),
            _sql_str(row["fk_columns"], MAX_PK_LIST, "fk_columns"),
            _sql_str(row["parent_object"], MAX_OBJECT_NAME, "parent_object"),
            _sql_str(row["parent_in_dict"], 1, "parent_in_dict"),
            _sql_str(row["parent_columns"], MAX_PK_LIST, "parent_columns"),
            _sql_str(row["parent_match"], 64, "parent_match"),
            _sql_str(row["source"], 16, "source"),
        ]
    )


def _index_values(row: dict) -> str:
    return ", ".join(
        [
            _sql_str(row["object_name"], MAX_OBJECT_NAME, "object_name"),
            _sql_str(row["index_name"], 128, "index_name"),
            _sql_str(row["uniqueness"], 16, "uniqueness"),
            _sql_str(row["index_tablespace"], 64, "index_tablespace"),
            _sql_str(row["index_columns"], MAX_INDEX_LIST, "index_columns"),
        ]
    )


def render_sql(
    obj_rows: list[dict],
    col_rows: list[dict],
    fk_rows: list[dict],
    index_rows: list[dict],
    application: str,
    module: str,
    meta: dict,
) -> str:
    out: list[str] = []
    out.append("-- " + "=" * 70)
    out.append(f"-- Module dictionary seed: {application} / {module}")
    out.append("-- GENERATED by scripts/sql/gen_module_dict_kg.py — never hand-edit.")
    out.append(
        f"-- Source: oedmf {meta.get('release')} ({meta.get('doc_id')}), "
        f"fetched {meta.get('fetched')}"
    )
    out.append(
        f"-- Rows: {sum(1 for r in obj_rows if r['object_type'] == 'TABLE')} tables, "
        f"{sum(1 for r in obj_rows if r['object_type'] == 'VIEW')} views, "
        f"{len(col_rows)} columns, {len(fk_rows)} foreign keys, "
        f"{len(index_rows)} indexes."
    )
    out.append("-- = " + "=" * 68)
    out.append("")
    out.append(f"DELETE FROM kg_module_fk WHERE child_object IN (")
    out.append(
        f"  SELECT object_name FROM kg_module_object "
        f"WHERE application = {_sql_str(application, 64, 'app')} "
        f"AND module = {_sql_str(module, 64, 'module')});"
    )
    out.append(f"DELETE FROM kg_module_index WHERE object_name IN (")
    out.append(
        f"  SELECT object_name FROM kg_module_object "
        f"WHERE application = {_sql_str(application, 64, 'app')} "
        f"AND module = {_sql_str(module, 64, 'module')});"
    )
    out.append(f"DELETE FROM kg_module_column WHERE object_name IN (")
    out.append(
        f"  SELECT object_name FROM kg_module_object "
        f"WHERE application = {_sql_str(application, 64, 'app')} "
        f"AND module = {_sql_str(module, 64, 'module')});"
    )
    out.append(
        f"DELETE FROM kg_module_object WHERE application = "
        f"{_sql_str(application, 64, 'app')} AND module = {_sql_str(module, 64, 'module')};"
    )
    out.append("")
    out.append(f"-- {len(obj_rows)} objects")
    for row in obj_rows:
        out.append(
            f"INSERT INTO kg_module_object ({', '.join(OBJECT_COLS)}) VALUES\n  ({_object_values(row)});"
        )
    out.append("")
    out.append(f"-- {len(col_rows)} columns")
    for row in col_rows:
        out.append(
            f"INSERT INTO kg_module_column ({', '.join(COLUMN_COLS)}) VALUES\n  ({_column_values(row)});"
        )
    out.append("")
    out.append(f"-- {len(fk_rows)} foreign keys (seed after the objects: FK child -> object)")
    for row in fk_rows:
        out.append(
            f"INSERT INTO kg_module_fk ({', '.join(FK_COLS)}) VALUES\n  ({_fk_values(row)});"
        )
    out.append("")
    out.append(f"-- {len(index_rows)} indexes")
    for row in index_rows:
        out.append(
            f"INSERT INTO kg_module_index ({', '.join(INDEX_COLS)}) VALUES\n  ({_index_values(row)});"
        )
    out.append("")
    out.append(
        f"PROMPT Seeded {application}/{module} dictionary "
        f"({len(obj_rows)} objects, {len(col_rows)} columns, "
        f"{len(fk_rows)} foreign keys, {len(index_rows)} indexes)."
    )
    out.append("")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--application", default="Financials")
    ap.add_argument("--module", default="Assets")
    ap.add_argument(
        "--dossier", type=Path,
        default=ROOT / "docs/fusion_applications/dossiers/financials",
    )
    ap.add_argument("--objects-csv", type=Path,
                    default=None,
                    help="ALL_OBJECTS probe CSV (default: <dossier>/pod_objects.csv).")
    ap.add_argument("--columns-csv", type=Path,
                    default=None,
                    help="ALL_TAB_COLUMNS probe CSV (default: <dossier>/pod_columns.csv).")
    ap.add_argument("--out", type=Path,
                    default=ROOT / "scripts/sql/modules/financials/assets.sql")
    args = ap.parse_args()

    objects, meta = _load_dossier(args.dossier, args.module)

    objects_csv = args.objects_csv or (args.dossier / "pod_objects.csv")
    columns_csv = args.columns_csv or (args.dossier / "pod_columns.csv")
    if not objects_csv.exists() or not columns_csv.exists():
        raise SystemExit(
            f"pod probe CSV not found ({objects_csv} / {columns_csv}); "
            "run the ALL_OBJECTS and ALL_TAB_COLUMNS probes first "
            "(see pod_probe_columns.sql in the dossier)."
        )

    pod_objects = {
        r["OBJECT_NAME"].strip(): r["OBJECT_TYPE"].strip()
        for r in _read_pod_csv(objects_csv)
        if r.get("OBJECT_NAME")
    }
    pod_columns: dict[str, dict[str, dict]] = {}
    for r in _read_pod_csv(columns_csv):
        table = (r.get("TABLE_NAME") or "").strip()
        column = (r.get("COLUMN_NAME") or "").strip()
        if table and column:
            pod_columns.setdefault(table, {})[column] = r

    obj_rows, col_rows = build_rows(
        objects, meta, pod_objects, pod_columns, args.application, args.module
    )
    fk_rows, index_rows = build_constraint_rows(objects, obj_rows)

    sql = render_sql(
        obj_rows, col_rows, fk_rows, index_rows,
        args.application, args.module, meta,
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(sql)

    tables = sum(1 for r in obj_rows if r["object_type"] == "TABLE")
    views = sum(1 for r in obj_rows if r["object_type"] == "VIEW")
    unverified = sum(1 for r in col_rows if r["verified"] == "N")
    ext_parent = sum(1 for r in fk_rows if r["parent_in_dict"] == "N")
    unmatched = sum(1 for r in fk_rows if not r["parent_columns"])
    print(f"objects: {tables} tables + {views} views = {len(obj_rows)}")
    print(f"columns: {len(col_rows)} ({unverified} not present on the pod)")
    print(
        f"foreign keys: {len(fk_rows)} ({ext_parent} with a parent outside the "
        f"dictionary; {unmatched} with no derived parent column match)"
    )
    print(f"indexes: {len(index_rows)}")
    print(f"wrote {args.out} ({args.out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
