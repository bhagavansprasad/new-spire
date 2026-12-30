#!/usr/bin/env python3
"""Build the promptkit catalogue from Oracle Fusion REST documentation (OpenAPI).

The catalogue is the ONLY thing the runtime knows about Fusion.  It is compiled
from the *published documentation* (the OpenAPI spec each REST book ships —
`farfa` for Financials, `fapra` for Procurement), never from a live pod call.

Sources (docs, downloaded once into data/sources/):

    https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/openapi.json
    https://docs.oracle.com/en/cloud/saas/procurement/26d/fapra/openapi.json

It is additionally enriched with the application's module names from the
dossier corpus (docs/fusion_applications/dossiers/financials/rest_resources.json)
which already carries `module` per resource.

Output: data/catalogue.json

    {
      "meta": {...},
      "resources": {
        "<resource>": {
          "name", "title", "application", "module", "path",
          "description", "methods": ["GET", "POST", ...],
          "attributes": { "<attr>": { "type", "title", "description",
                                      "queryable", "read_only", "max_length" } },
          "children": ["invoiceLines", ...]
        }
      }
    }

Usage:
    python scripts/build_catalogue.py
    python scripts/build_catalogue.py --refresh     # re-download the specs
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "data" / "sources"
OUT = ROOT / "data" / "catalogue.json"
CORPUS = ROOT / "docs" / "fusion_applications" / "dossiers" / "financials" / "rest_resources.json"

BOOKS = [
    {
        "application": "Financials",
        "book": "farfa",
        "title": "REST API for Oracle Fusion Cloud Financials",
        "release": "26D",
        "url": "https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/openapi.json",
        "file": "financials_farfa_openapi.json",
    },
    {
        "application": "Procurement",
        "book": "fapra",
        "title": "REST API for Oracle Fusion Cloud Procurement",
        "release": "26D",
        "url": "https://docs.oracle.com/en/cloud/saas/procurement/26d/fapra/openapi.json",
        "file": "procurement_fapra_openapi.json",
    },
]

SCALAR_TYPES = {"string", "number", "integer", "boolean"}


def download(book: dict) -> None:
    dest = SOURCES / book["file"]
    if dest.exists() and dest.stat().st_size > 1_000_000:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(f"  downloading {book['url']} ...", flush=True)
    t0 = time.time()
    urllib.request.urlretrieve(book["url"], dest)
    print(f"    {dest.stat().st_size:,} bytes in {time.time() - t0:.1f}s")


def load_corpus_modules() -> dict[str, str]:
    """resource -> module name, from the dossier corpus (Financials only)."""
    if not CORPUS.exists():
        return {}
    data = json.loads(CORPUS.read_text())
    out = {}
    for r in data.get("resources", []):
        if r.get("module"):
            out[r["resource"]] = r["module"]
    return out


def _ref_name(ref: str) -> str:
    return ref.rsplit("/", 1)[-1]


def _attributes_from_item_schema(schemas: dict, schema_name: str) -> tuple[dict, list]:
    """Read an `-item-response` component schema: scalar attributes + child names."""
    schema = schemas.get(schema_name) or {}
    props = schema.get("properties") or {}
    attrs: dict = {}
    children: list[str] = []
    for name, prop in props.items():
        if not isinstance(prop, dict):
            continue
        t = prop.get("type")
        if t in SCALAR_TYPES:
            attrs[name] = {
                "type": t,
                "title": prop.get("title") or "",
                "description": (prop.get("description") or "").strip(),
                "queryable": bool(prop.get("x-queryable", False)),
                "read_only": bool(prop.get("readOnly", False)),
                "max_length": prop.get("maxLength"),
            }
        else:
            # nested object/array -> a child collection
            children.append(name)
    return attrs, sorted(children)


_PARAM = re.compile(r"\{([^}]+)\}")


def _compile_children(root: str, paths: dict, schemas: dict) -> list[dict]:
    """Child collections reachable under a root resource.

    A Fusion child collection path looks like
        /{root}/{rootParam}/child/{child}
        /{root}/{rootParam}/child/{child}/{childParam}/child/{child2}
    The last segment is the child collection name; the {..} segments are the
    values the caller must supply to build the URL.
    """
    out: list[dict] = []
    prefix = f"/{root}/"
    for p, ops in paths.items():
        if not p.startswith(prefix) or "/child/" not in p:
            continue
        if "get" not in ops:
            continue
        last = p.rsplit("/", 1)[-1]
        if "{" in last or not last:
            continue
        # only collection endpoints (no trailing uniq-id segment)
        if p.count("/child/") > 3:
            continue
        params = _PARAM.findall(p)
        # response schema -> item response schema (same shape as a root list)
        get_op = ops["get"]
        ref = (get_op.get("responses", {}).get("default", {})
               .get("content", {}).get("application/json", {})
               .get("schema", {}))
        item_schema = None
        if "$ref" in ref:
            coll = schemas.get(_ref_name(ref["$ref"])) or {}
            items = (coll.get("properties") or {}).get("items") or {}
            if isinstance(items, dict) and "$ref" in (items.get("items") or {}):
                item_schema = _ref_name(items["items"]["$ref"])
        attrs: dict = {}
        if item_schema and item_schema in schemas:
            attrs, _ = _attributes_from_item_schema(schemas, item_schema)
        if not attrs:
            continue
        out.append({
            "name": last,
            "path": p,
            "params": params,
            "attributes": attrs,
        })
    out.sort(key=lambda c: (len(c["params"]), c["name"]))
    return out


def compile_book(book: dict, corpus_modules: dict[str, str]) -> tuple[dict, list]:
    """Return (resources dict, warnings list) for one OpenAPI spec."""
    path = SOURCES / book["file"]
    with path.open() as fh:
        spec = json.load(fh)
    paths = spec.get("paths") or {}
    schemas = (spec.get("components") or {}).get("schemas") or {}

    # roots = first path segment
    roots: dict[str, set] = {}
    for p in paths:
        if not p.startswith("/"):
            continue
        root = p.split("/")[1]
        if not root or "{" in root:
            continue
        roots.setdefault(root, set())

    resources: dict = {}
    warnings: list[str] = []

    for root in sorted(roots):
        list_path = f"/{root}"
        ops = paths.get(list_path) or {}
        if "get" not in ops:
            # a root that is only reachable through a child path — skip for now
            continue
        get_op = ops["get"]

        # response schema -> items -> item response schema
        schema_ref = (
            get_op.get("responses", {})
            .get("default", {})
            .get("content", {})
            .get("application/json", {})
            .get("schema", {})
        )
        item_schema_name = None
        if "$ref" in schema_ref:
            coll = schemas.get(_ref_name(schema_ref["$ref"])) or {}
            items = (coll.get("properties") or {}).get("items") or {}
            item_ref = (items.get("items") or {}).get("$ref") if isinstance(items, dict) else None
            if item_ref:
                item_schema_name = _ref_name(item_ref)

        attrs: dict = {}
        children: list[str] = []
        if item_schema_name and item_schema_name in schemas:
            attrs, children = _attributes_from_item_schema(schemas, item_schema_name)

        # If the item schema is not available via the list op, look for one named <root>-item-response
        if not attrs:
            guess = f"{root}-item-response"
            if guess in schemas:
                attrs, children = _attributes_from_item_schema(schemas, guess)
        if not attrs:
            warnings.append(f"{book['book']}:{root} has no item schema")

        # description: operation description, then summary, then the collection schema description
        desc = (get_op.get("description") or "").strip()
        if not desc:
            desc = (get_op.get("summary") or "").strip()
        if not desc and "$ref" in schema_ref:
            coll = schemas.get(_ref_name(schema_ref["$ref"])) or {}
            desc = (coll.get("description") or "").strip()

        tags = get_op.get("tags") or []
        methods = sorted({m.upper() for m in ops if m.lower() in
                          ("get", "post", "put", "patch", "delete")})
        module = corpus_modules.get(root) or (tags[0] if tags else None)

        resources[root] = {
            "name": root,
            "title": (tags[0] if tags else root),
            "application": book["application"],
            "module": module,
            "path": list_path,
            "description": desc,
            "methods": methods,
            "attributes": attrs,
            "children": children,
            "children_detail": _compile_children(root, paths, schemas),
        }

    return resources, warnings


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--refresh", action="store_true", help="re-download the OpenAPI specs")
    args = ap.parse_args()

    SOURCES.mkdir(parents=True, exist_ok=True)
    if args.refresh:
        for f in SOURCES.glob("*_openapi.json"):
            f.unlink()

    corpus_modules = load_corpus_modules()
    all_resources: dict = {}
    warnings: list[str] = []
    book_meta: list[dict] = []

    for book in BOOKS:
        download(book)
        print(f"compiling {book['application']} / {book['book']} ...", flush=True)
        res, warn = compile_book(book, corpus_modules)
        warnings.extend(warn)
        for name, r in res.items():
            if name in all_resources:
                # same resource in two books — keep the first, note the second
                r["also_in"] = [book["book"]]
            else:
                all_resources[name] = r
        book_meta.append({
            "application": book["application"], "book": book["book"],
            "title": book["title"], "release": book["release"],
            "url": book["url"], "resource_count": len(res),
        })
        print(f"  {len(res)} resources")

    attribute_count = sum(len(r["attributes"]) for r in all_resources.values())
    queryable_count = sum(1 for r in all_resources.values()
                          for a in r["attributes"].values() if a.get("queryable"))

    catalogue = {
        "meta": {
            "generated": date.today().isoformat(),
            "release": "26D",
            "books": book_meta,
            "resource_count": len(all_resources),
            "attribute_count": attribute_count,
            "queryable_attribute_count": queryable_count,
        },
        "resources": all_resources,
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(catalogue, separators=(",", ":")))
    print(f"\nwrote {OUT}  ({OUT.stat().st_size:,} bytes)")
    print(f"  resources: {len(all_resources):,}   attributes: {attribute_count:,}   "
          f"queryable: {queryable_count:,}")
    if warnings:
        print(f"  warnings: {len(warnings)}")
        for w in warnings[:15]:
            print("   -", w)

    for probe in ("invoices", "purchaseOrders", "suppliers"):
        r = all_resources.get(probe)
        if r:
            print(f"  {probe}: {len(r['attributes'])} attrs, "
                  f"{sum(1 for a in r['attributes'].values() if a['queryable'])} queryable, "
                  f"{len(r.get('children_detail', []))} child collections")
        else:
            print(f"  {probe}: MISSING")
    return 0


if __name__ == "__main__":
    sys.exit(main())
