#!/usr/bin/env python3
"""Scrape the Financials *Business Objects* book (`fabof`) for one module.

Window 03 stored the Assets business objects by hand and Window 05 recorded
that the 26D book publishes no Expenses-labelled objects (absence entry in
`business_objects.json`). This script generalises the extract: it reads the
`fabof` table of contents, keeps the pages whose href names the module, fetches
each page (cached under `temp/fabof_cache/`) and merges one object row per
business object into the application's `business_objects.json`.

Usage:
  python scripts/scrape_fabof_objects.py --module Payables
"""
from __future__ import annotations

import argparse
import html as H
import json
import re
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOSSIER = ROOT / "docs" / "fusion_applications" / "dossiers" / "financials"
CACHE = ROOT / "temp" / "fabof_cache"
BOOK = "Business Objects for Oracle Fusion Cloud Financials (fabof)"
DOC_ID = "G61322-01"
TOC_URL = "https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/toc.htm"
BASE = "https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/"
RELEASE = "26D"
UA = "spire-fabof-scraper/1.0 (investigation; Oracle docs 26D)"

_TAG = re.compile(r"<[^>]+>")
_WS = re.compile(r"\s+")


def _text(fragment: str) -> str:
    return _WS.sub(" ", H.unescape(_TAG.sub(" ", fragment))).strip()


def _fetch(url: str, cache: Path | None) -> str:
    if cache is not None and cache.exists():
        return cache.read_text(encoding="utf-8", errors="replace")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as r:
        data = r.read().decode("utf-8", "replace")
    if cache is not None:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(data, encoding="utf-8")
    return data


def _toc_links(toc: str, module: str) -> list[tuple[str, str]]:
    """Return [(href, title)] whose href names the module (case-insensitive)."""
    links = re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', toc, re.S)
    out = []
    for href, title in links:
        if module.casefold() in href.casefold():
            out.append((href, _text(title)))
    return out


def _parse_page(html: str, page_url: str) -> dict | None:
    h2 = re.search(r'<h2[^>]*>(.*?)</h2>', html, re.S)
    if not h2:
        return None
    name = _text(h2.group(1))
    # description: the first <p style="padding-right: 0px;"> inside <section>
    desc = ""
    m = re.search(r'<p style="padding-right:\s*0px;">(.*?)</p>', html, re.S)
    if m:
        desc = _text(m.group(1))

    views = []
    # each business view: <a id="a-bo-view-<view>" ...>view**</a>
    for vm in re.finditer(r'<a id="a-bo-view-([^"]+)"[^>]*>(.*?)</a>(.*?)(?=<li><a id="a-bo-view-|\Z)',
                          html, re.S):
        view_id = vm.group(1)
        body = vm.group(3)
        label_m = re.search(r'<h4>[^<]*Label[^<]*</h4>\s*(?:<p>)?(.*?)</(?:p|h4)>', body, re.S)
        ds_m = re.search(r'<h4>Data Source</h4>\s*(?:<p>)?(.*?)</(?:p|h4)>', body, re.S)
        vdesc_m = re.search(r'<p style="padding-right:\s*0px;">(.*?)</p>', body, re.S)
        views.append({
            "view": view_id,
            "label": _text(label_m.group(1)) if label_m else "",
            "description": _text(vdesc_m.group(1)) if vdesc_m else "",
            "data_source": _text(ds_m.group(1)) if ds_m else "",
        })

    fields = []
    for fm in re.finditer(r'<a class="collapsed"[^>]*href="#bv-([^"]+)"[^>]*>(.*?)</a>(.*?)(?=<li>|\Z)',
                          html, re.S):
        label = _text(fm.group(2))
        mname = re.match(r"([^\s(]+)\s*\(([^)]*)\)", label)
        if not mname:
            continue
        fname, ftype = mname.group(1), mname.group(2)
        body = fm.group(3)
        desc_m = re.search(r'<p>(.*?)</p>', body, re.S)
        lab_m = re.search(r'<p><b>Label</b></p>\s*<p>(.*?)</p>', body, re.S)
        props_m = re.search(r'<p><b>Properties</b></p>\s*<ul>(.*?)</ul>', body, re.S)
        props = []
        if props_m:
            props = [_text(x) for x in re.findall(r'<li[^>]*>(.*?)</li>', props_m.group(1), re.S)]
        fields.append({
            "name": fname,
            "type": ftype,
            "label": _text(lab_m.group(1)) if lab_m else "",
            "description": _text(desc_m.group(1)) if desc_m else "",
            "properties": props,
        })

    business_object = re.search(r'<title>(.*?)</title>', html, re.S)
    bo_match = re.search(r"bo_([A-Za-z0-9]+)_([A-Za-z0-9]+)\.html", page_url)
    bo_name = f"{bo_match.group(1)}_{bo_match.group(2)}" if bo_match else ""
    return {
        "business_object": bo_name,
        "name": name,
        "description": desc,
        "module": "",
        "business_views": views,
        "fields": fields,
        "page_url": page_url,
        "title": _text(business_object.group(1)) if business_object else "",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--module", required=True)
    ap.add_argument("--dossier", type=Path, default=DOSSIER / "business_objects.json")
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()

    toc = _fetch(TOC_URL, None if args.refresh else CACHE / "_toc.html")
    links = _toc_links(toc, args.module)
    print(f"fabof TOC: {len(links)} {args.module} page(s)")

    objects = []
    for href, title in links:
        cache = None if args.refresh else CACHE / href
        html = _fetch(BASE + href, cache)
        obj = _parse_page(html, BASE + href)
        if obj is None:
            print(f"  SKIP unparseable {href}")
            continue
        obj["module"] = args.module
        obj["title_zh"] = title
        objects.append(obj)
        print(f"  {obj['name']}: {len(obj['business_views'])} view(s), {len(obj['fields'])} field(s)")

    doc = json.loads(args.dossier.read_text())
    rows = doc.setdefault("objects", [])
    rows[:] = [r for r in rows if r.get("module") != args.module] + objects
    meta = doc.setdefault("meta", {})
    meta.setdefault("modules", [])
    if args.module not in meta["modules"]:
        meta["modules"].append(args.module)
    counts = meta.setdefault("counts_by_module", {})
    counts[args.module] = len(objects)
    meta["object_count"] = len(rows)
    meta["fetched"] = date.today().isoformat()
    args.dossier.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    print(f"merged {len(objects)} {args.module} object(s); total {len(rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
