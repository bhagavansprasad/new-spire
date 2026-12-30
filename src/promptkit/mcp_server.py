"""FastMCP server — the generic tool layer over the Fusion REST catalogue.

Four tools, fixed.  They never grow when a module is added: the catalogue
grows, the tools do not.

    find_resources(query, limit)          -> ranked candidate resources (BM25)
    describe_resource(resource)           -> the resource's attributes
    query_resource(resource, q, fields,   -> rows (paged); the REST call
                   limit, offset, fetch_all)
    disclose(resource, reason)            -> a recorded "cannot answer" note

Read-only: only GET list resources are callable; writing operations from the
OpenAPI spec are never exposed.
"""
from __future__ import annotations

from fastmcp import FastMCP

from .catalog import Catalog
from .fusion import FusionClient


def build_server(catalog: Catalog, fusion: FusionClient, *, max_rows: int = 200_000) -> FastMCP:
    mcp = FastMCP("promptkit-fusion")

    @mcp.tool()
    def find_resources(query: str, limit: int = 10) -> list[dict]:
        """Find Fusion REST resources (entities) whose name/description matches the query.

        Returns ranked candidates: resource name, description, application, module.
        """
        out = []
        for m in catalog.search(query, limit=limit):
            out.append({
                "resource": m.name,
                "score": m.score,
                "title": m.resource.get("title"),
                "application": m.resource.get("application"),
                "module": m.resource.get("module"),
                "description": (m.resource.get("description") or "")[:400],
                "attribute_count": len(m.resource.get("attributes") or {}),
            })
        return out

    @mcp.tool()
    def describe_resource(resource: str) -> dict:
        """Return the attribute list (name, type, description, queryable) for one Fusion REST resource."""
        d = catalog.describe(resource)
        if d is None:
            return {"error": f"resource '{resource}' is not in the catalogue"}
        # keep the payload compact: name + type + queryable + short description
        attrs = {}
        for aname, a in d["attributes"].items():
            attrs[aname] = {
                "type": a.get("type"),
                "queryable": bool(a.get("queryable")),
                "read_only": bool(a.get("read_only")),
                "description": (a.get("description") or "")[:200],
            }
        return {
            "resource": resource,
            "title": d.get("title"),
            "application": d.get("application"),
            "module": d.get("module"),
            "description": d.get("description"),
            "attributes": attrs,
            "children": d.get("children", []),
        }
    @mcp.tool()
    def query_resource(
        resource: str,
        q: str | None = None,
        fields: str | None = None,
        limit: int = 200,
        offset: int = 0,
        order_by: str | None = None,
        fetch_all: bool = True,
        path: str | None = None,
        finder: str | None = None,
    ) -> dict:
        """Query a Fusion REST resource (read-only GET).

        resource: a catalogue resource name, e.g. 'invoices', 'purchaseOrders'.
        q:        ONE Fusion query clause, e.g. "Supplier='Lee Supplies'".
                  Never join clauses with AND — a wrong separator returns 0 rows.
        fields:   comma-separated attribute names from describe_resource.
        path:     a child collection path with ids substituted, e.g.
                  '/invoices/300000123/child/invoiceLines'.  When given, the
                  request goes to that path instead of /{resource}.
        finder:   a Fusion finder, e.g.
                  'AccountBalanceFinder;accountCombination=..,accountingPeriod=..'
        fetch_all: page through the collection until hasMore is false.
        """
        if catalog.get(resource) is None and path is None:
            return {"error": f"resource '{resource}' is not in the catalogue",
                    "hint": "call find_resources first"}
        target = path or resource
        if not fetch_all:
            items, body, warn = fusion.get_page(
                target, q=q, fields=fields, limit=limit, offset=offset,
                order_by=order_by, finder=finder,
            )
            return {"resource": target, "q": q, "rows": items,
                    "count": body.get("count"), "has_more": bool(body.get("hasMore")),
                    "total_results": body.get("totalResults"), "warning": warn}
        res = fusion.fetch_all(target, q=q, fields=fields, order_by=order_by,
                               finder=finder, max_rows=max_rows)
        return res.as_dict()

    @mcp.tool()
    def disclose(resource: str | None, reason: str) -> dict:
        """Record that the question cannot be answered from REST, with the measured reason."""
        return {
            "disclosure": True,
            "resource": resource or "",
            "reason": reason,
        }

    return mcp
