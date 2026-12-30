#!/usr/bin/env python3
"""Scrape one chapter of the oedmf *Tables and Views* book into the dossier.

Window 03 built the Assets dossier (tables.json / views.json) with an ad-hoc
scrape that was never committed. This is that scraper, generalised: give it an
application, a module and an oedmf chapter title and it reads the book's table
of contents, fetches every object page (cached under temp/oedmf_cache/), parses
Details / Primary Key / Columns / Query / Foreign Keys / Indexes, and merges
the objects into the application's dossier extracts.

Storage rules (ADDING_A_FUSION_APPLICATION.md Step 6):
  * extracts live in dossiers/<application>/ keyed by the application directory;
  * `module` is recorded on every object row and in `meta`;
  * one row per distinct object name, deduplicated;
  * `named_by` records which source named the object.

Usage:
  python scripts/scrape_oedmf_chapter.py \
      --application Financials --module "Cash Management" --chapter "6 Cash Management"
"""
from __future__ import annotations

import argparse
import json
import re
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOSSIER = ROOT / "docs" / "fusion_applications" / "dossiers" / "financials"
CACHE = ROOT / "temp" / "oedmf_cache"

BOOK = "Tables and Views for Financials (oedmf)"
DOC_ID = "G59650-01"
TOC_URL = "https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/toc.htm"
BASE_URL = "https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/"
RELEASE = "26D"
UA = "spire-oedmf-scraper/1.0 (investigation; Oracle docs 26D)"

WANTED_TABLES = {"Primary Key", "Columns", "Query", "Foreign Keys", "Indexes"}

# pod column names (TABLE_NAME -> {COLUMN_NAME}), filled from --pod-columns-csv;
# used to disambiguate the two concatenated-column oedmf pages.
_POD_COLUMN_NAMES: dict[str, set[str]] = {}


class _PageParser(HTMLParser):
    """Collect Details bullets, description and the named tables of one page.

    Cell values: a `<td>` may hold one paragraph (a table cell) or many
    paragraphs (a view's column list, or a view's Query). Paragraphs inside a
    cell are kept separated by a newline; a cell with one paragraph is plain
    text.
    """

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.details: list[str] = []
        self.description: str = ""
        self.tables: dict[str, list[list[str]]] = {}
        self._in_details = False
        self._section: str | None = None
        self._current: str | None = None
        self._in_row = False
        self._in_cell = False
        self._row: list[str] = []
        self._cell_paras: list[str] = []
        self._cell_raw: list[str] = []
        self._in_p = False
        self._p_buf: list[str] = []
        self._seen_details = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr = dict(attrs)
        if tag == "table":
            summary = attr.get("summary") or ""
            self._current = summary if summary in WANTED_TABLES else None
            if self._current is not None:
                self.tables.setdefault(self._current, [])
            return
        if self._current is not None:
            if tag == "tr":
                self._in_row = True
                self._row = []
            elif tag == "td" and self._in_row:
                self._in_cell = True
                self._cell_paras = []
                self._cell_raw = []
            elif tag == "p" and self._in_cell:
                self._in_p = True
                self._p_buf = []
            return
        if tag == "h2":
            self._p_buf = []
            self._section = "h2"
            return
        if tag == "p":
            self._in_p = True
            self._p_buf = []
            self._section = None

    def handle_endtag(self, tag: str) -> None:
        if tag == "table":
            self._current = None
            self._in_row = False
            self._in_cell = False
            return
        if self._current is not None:
            if tag == "p" and self._in_cell and self._in_p:
                self._in_p = False
                self._cell_paras.append(" ".join("".join(self._p_buf).split()))
            elif tag == "td" and self._in_cell:
                self._in_cell = False
                if self._cell_paras:
                    self._row.append("\n".join(self._cell_paras))
                else:
                    self._row.append(" ".join("".join(self._cell_raw).split()))
            elif tag == "tr" and self._in_row:
                self._in_row = False
                if self._row:
                    self.tables[self._current].append(self._row)
            return
        if tag == "h2":
            title = " ".join("".join(self._p_buf).split())
            self._section = title or None
            self._in_details = title == "Details"
            if title == "Details":
                self._seen_details = True
            return
        if tag == "p" and self._in_p:
            self._in_p = False
            text = " ".join("".join(self._p_buf).split())
            if self._in_details:
                if text:
                    self.details.append(text)
            elif not self._seen_details and text and not self.description:
                self.description = text

    def handle_data(self, data: str) -> None:
        if self._in_cell:
            self._cell_raw.append(data)
        if self._in_p or self._section == "h2":
            self._p_buf.append(data)


def _fetch(url: str, refresh: bool = False) -> str:
    CACHE.mkdir(parents=True, exist_ok=True)
    name = url.rsplit("/", 1)[-1] or "toc.htm"
    path = CACHE / name
    if path.exists() and not refresh:
        return path.read_text(errors="replace")
    last_exc: Exception | None = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=45) as resp:
                html = resp.read().decode("utf-8", errors="replace")
            path.write_text(html)
            return html
        except Exception as exc:  # network hiccup — retry
            last_exc = exc
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"failed to fetch {url}: {last_exc}")


def _toc_objects(toc_html: str, chapter: str) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """Return (tables, views) as [(name, href)] for the given chapter title."""
    anchor = f'<span class="wrap">{chapter}</span>'
    i = toc_html.find(anchor)
    if i < 0:
        raise SystemExit(f"chapter {chapter!r} not found in the oedmf TOC")
    # chapter ends at the next "N <Title>" span at the same level
    m = re.search(r'<span class="wrap">\d+ [^<]+</span>', toc_html[i + len(anchor):])
    j = i + len(anchor) + m.start() if m else len(toc_html)
    chunk = toc_html[i:j]
    parts = chunk.split('<span class="wrap">Views</span>')
    if len(parts) != 2:
        raise SystemExit(f"chapter {chapter!r}: expected a Tables and a Views section")
    link_re = re.compile(r'href="([^"]+)">([^<]+)</a>')
    tables = [(name.strip(), href.split("#")[0]) for href, name in link_re.findall(parts[0])]
    views = [(name.strip(), href.split("#")[0]) for href, name in link_re.findall(parts[1])]
    return tables, views


def _parse_pk(rows: list[list[str]]) -> list[dict]:
    out: list[dict] = []
    for cells in rows:
        if len(cells) < 2 or not cells[0]:
            continue
        cols = [c.strip() for c in cells[1].split(",") if c.strip()]
        out.append({"name": cells[0].strip(), "columns": cols})
    return out


_MALFORMED_TYPE = re.compile(
    r"VARCHAR2|NVARCHAR2|NUMBER|DATE|TIMESTAMP(?:\(\d+\))?|UROWID|ROWID|RAW|"
    r"CLOB|BLOB|FLOAT|CHAR|NCHAR|LONG|INTEGER|DECIMAL|BOOLEAN"
)


def _looks_concatenated(name: str) -> bool:
    """True when a Columns cell entry is a concatenated 'NAME<TYPE><LEN>...' row.

    A plain identifier (CREATION_DATE, OBJECT_VERSION_NUMBER, ...) merely *ends*
    with a datatype token and must not be split: a concatenated row either
    carries characters outside the identifier alphabet or has a length (or other
    non-identifier text) immediately after the type token, e.g. 'ACTIONVARCHAR230'
    or 'TEMP_IDNUMBER18Oracle internal use only.'.
    """
    if not re.fullmatch(r"[A-Za-z0-9_$#]+", name):
        return True
    m = _MALFORMED_TYPE.search(name)
    if m is None:
        return False
    return re.match(r"^(?:\(|\d|[^A-Za-z0-9_$#])", name[m.end() :]) is not None


def _split_malformed(text: str, known: set[str] | None = None) -> dict:
    """A few oedmf pages (CE_BANK_VAL_GT, CE_CLEARING_PARAMS_GT) publish one
    concatenated string per column ('TEMP_IDNUMBER18Oracle internal use only.')
    instead of a column row. Split name / datatype / length / comment back out.

    The split is lexically ambiguous ('ACTIONVARCHAR230' could be ACTIO +
    NVARCHAR2 or ACTION + VARCHAR2), so a name the pod probe confirms wins;
    the longest prefix is the fallback.
    """
    s = " ".join(text.split())
    candidates: list[tuple[str, str, str, str]] = []
    for i in range(len(s)):
        tm = _MALFORMED_TYPE.match(s, i)
        if tm is None:
            continue
        prefix = s[:i]
        if not re.fullmatch(r"[A-Z][A-Z0-9_$#]*", prefix):
            continue
        lm = re.match(r"(\d*)(.*)$", s[tm.end() :])
        assert lm is not None
        candidates.append((prefix, tm.group(0), lm.group(1), lm.group(2).strip()))
    if not candidates:
        return {"name": s}
    chosen = None
    if known:
        chosen = next((c for c in candidates if c[0] in known), None)
    if chosen is None:
        chosen = max(candidates, key=lambda c: len(c[0]))
    name, datatype, length, comment = chosen
    return {
        "name": name,
        "datatype": datatype,
        "length": length,
        "precision": "",
        "not_null": "",
        "comments": comment,
    }


def _parse_columns(rows: list[list[str]], table: str = "") -> list[dict]:
    """Parse a Columns table. View pages list every name in one cell."""
    if not rows:
        return []
    if len(rows) == 1 and len(rows[0]) == 1:
        names = [n.strip() for n in rows[0][0].split("\n") if n.strip()]
        if names and any(_looks_concatenated(n) for n in names):
            # the page published concatenated column rows (a book defect)
            known = _POD_COLUMN_NAMES.get(table)
            out: list[dict] = []
            for n in names:
                if known and n in known:
                    out.append({"name": n})
                elif _looks_concatenated(n):
                    out.append(_split_malformed(n, known))
                else:
                    out.append({"name": n})
            return out
        return [{"name": n} for n in names]
    cols: list[dict] = []
    for cells in rows:
        if not cells or not cells[0]:
            continue
        entry = {"name": cells[0].strip()}
        if len(cells) >= 6:
            entry.update(
                {
                    "datatype": cells[1].strip(),
                    "length": cells[2].strip(),
                    "precision": cells[3].strip(),
                    "not_null": cells[4].strip(),
                    "comments": cells[5].strip(),
                }
            )
            if len(cells) >= 7:
                entry["flexfield_mapping"] = cells[6].strip()
        cols.append(entry)
    return cols


def _parse_query(rows: list[list[str]]) -> str:
    if not rows or not rows[0]:
        return ""
    return rows[0][0]


def _parse_constraints(parser: _PageParser) -> tuple[list[dict], list[dict]]:
    fks: list[dict] = []
    for cells in parser.tables.get("Foreign Keys", []):
        if len(cells) < 3:
            continue
        table, references, cols = cells[0], cells[1], cells[2]
        if not table or not references:
            continue
        fk_cols = [c.strip() for c in cols.split(",") if c.strip()]
        fks.append({"table": table.strip(), "references": references.strip().upper(), "columns": fk_cols})
    indexes: list[dict] = []
    for cells in parser.tables.get("Indexes", []):
        if len(cells) < 4:
            continue
        name, uniqueness, tablespace, cols = cells[:4]
        if not name:
            continue
        indexes.append(
            {
                "name": name.strip(),
                "uniqueness": uniqueness.strip(),
                "tablespace": tablespace.strip(),
                "columns": [c.strip() for c in cols.split(",") if c.strip()],
            }
        )
    return fks, indexes


def _base_tables(query: str) -> list[str]:
    """Best-effort base tables from a view Query (FROM ... list, comma-joined)."""
    text = re.sub(r"\s+", " ", query or "").upper()
    m = re.search(r"\bFROM\b(.*?)(?:\bWHERE\b|\bGROUP BY\b|\bORDER BY\b|$)", text)
    if not m:
        return []
    body = m.group(1)
    names: list[str] = []
    for part in re.split(r",(?![^()]*\))|\bJOIN\b", body):
        part = part.strip()
        mm = re.match(r"([A-Z][A-Z0-9_$#]+)", part)
        if mm and mm.group(1) not in ("DUAL", "SELECT"):
            if mm.group(1) not in names:
                names.append(mm.group(1))
    return names


def _scrape_page(name: str, href: str, chapter: str) -> dict:
    url = BASE_URL + href
    html = _fetch(url)
    parser = _PageParser()
    parser.feed(html)

    details: dict[str, str] = {}
    for line in parser.details:
        if ":" in line:
            k, v = line.split(":", 1)
            details[k.strip().lower()] = v.strip()

    is_view = (details.get("object type") or "").upper() == "VIEW"
    obj: dict = {
        "name": name,
        "named_by": ["views" if is_view else "tables"],
        "schema": details.get("schema", ""),
        "owner": details.get("object owner", ""),
        "object_type": "VIEW" if is_view else "TABLE",
        "description": parser.description if not is_view else "",
        "chapter": chapter,
        "page_url": url,
        "columns": _parse_columns(parser.tables.get("Columns", []), name),
    }
    if not is_view:
        if details.get("tablespace"):
            obj["tablespace"] = details["tablespace"]
        obj["primary_key"] = _parse_pk(parser.tables.get("Primary Key", []))
    else:
        obj["query"] = _parse_query(parser.tables.get("Query", []))
        obj["base_tables_derived"] = _base_tables(obj["query"])
    fks, indexes = _parse_constraints(parser)
    obj["foreign_keys"] = fks
    obj["indexes"] = indexes
    return obj


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--application", default="Financials")
    ap.add_argument("--module", required=True)
    ap.add_argument("--chapter", required=True)
    ap.add_argument("--dossier", type=Path, default=DOSSIER)
    ap.add_argument("--pod-columns-csv", type=Path, default=None,
                    help="ALL_TAB_COLUMNS probe CSV (disambiguates concatenated column pages)")
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()

    if args.pod_columns_csv and args.pod_columns_csv.exists():
        import csv
        with args.pod_columns_csv.open(newline="") as fh:
            for r in csv.DictReader(fh):
                table = (r.get("TABLE_NAME") or "").strip()
                col = (r.get("COLUMN_NAME") or "").strip()
                if table and col:
                    _POD_COLUMN_NAMES.setdefault(table, set()).add(col)
        print(f"pod column names loaded: {len(_POD_COLUMN_NAMES)} tables")

    toc = _fetch(TOC_URL, args.refresh)
    tables_links, views_links = _toc_objects(toc, args.chapter)
    print(f"TOC {args.chapter!r}: {len(tables_links)} tables, {len(views_links)} views")

    def work(item: tuple[str, str]) -> dict:
        return _scrape_page(item[0], item[1], args.chapter)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        table_objs = list(pool.map(work, tables_links))
        view_objs = list(pool.map(work, views_links))

    tables_doc = json.loads((args.dossier / "tables.json").read_text())
    views_doc = json.loads((args.dossier / "views.json").read_text())

    def _merge(doc: dict, new_objs: list[dict]) -> tuple[int, int]:
        index = {o["name"]: i for i, o in enumerate(doc["objects"])}
        added = updated = 0
        for obj in new_objs:
            obj["module"] = args.module
            if obj["name"] in index:
                doc["objects"][index[obj["name"]]] = obj
                updated += 1
            else:
                index[obj["name"]] = len(doc["objects"])
                doc["objects"].append(obj)
                added += 1
        return added, updated

    ta, tu = _merge(tables_doc, table_objs)
    va, vu = _merge(views_doc, view_objs)
    default_module = tables_doc["meta"].get("module")
    for doc in (tables_doc, views_doc):
        for obj in doc["objects"]:
            obj.setdefault("module", default_module or args.module)
        modules = sorted({o.get("module") for o in doc["objects"] if o.get("module")})
        doc["meta"]["modules"] = modules
        doc["meta"]["counts_by_module"] = {
            m: sum(1 for o in doc["objects"] if o.get("module") == m) for m in modules
        }
        doc["meta"]["object_count"] = len(doc["objects"])

    (args.dossier / "tables.json").write_text(
        json.dumps(tables_doc, indent=2, ensure_ascii=False) + "\n"
    )
    (args.dossier / "views.json").write_text(
        json.dumps(views_doc, indent=2, ensure_ascii=False) + "\n"
    )
    print(f"tables: added {ta}, replaced {tu}, total {len(tables_doc['objects'])}")
    print(f"views: added {va}, replaced {vu}, total {len(views_doc['objects'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
