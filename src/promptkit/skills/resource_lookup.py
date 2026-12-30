"""Generic skill: show / list records of ONE Fusion REST resource.

The fallback for "Show me the invoices", "List suppliers in ...", "Show supplier
payments with payment date, amount" — any single-resource read with optional
equality filters and a requested column list.

Filters: the FIRST filter goes into the single `q=` clause (one clause per call
is the reliable shape on this pod); any remaining filters are applied
client-side.  `fields` are the columns the user asked for — any attribute in
the resource's describe (the pod is the whitelist, not a hardcoded list).
"""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, field_validator

from .base import Skill, SkillError, Step


class ResourceLookupParams(BaseModel):
    resource: str = Field(
        description="Catalogue resource name, e.g. 'invoices', 'suppliers', 'purchaseOrders'."
    )
    filters: dict[str, str] = Field(
        default_factory=dict,
        description="Equality filters: attribute name -> value, e.g. {\"Supplier\": \"Lee Supplies\"}.",
    )
    fields: list[str] = Field(
        default_factory=list,
        description="Columns the user asked to see (attribute names). Empty = default projection.",
    )
    limit: int = Field(default=200, description="Max records to return.")

    @field_validator("fields", mode="before")
    @classmethod
    def _coerce_fields(cls, v):
        """The interpreter can emit fields as one comma-separated string."""
        if isinstance(v, str):
            return [x.strip() for x in v.split(",") if x.strip()]
        return v

    @field_validator("filters", mode="before")
    @classmethod
    def _coerce_filters(cls, v):
        if v is None:
            return {}
        if isinstance(v, list):
            # e.g. [{"attribute": "Supplier", "value": "Lee Supplies"}]
            out = {}
            for item in v:
                if isinstance(item, dict):
                    k = item.get("attribute") or item.get("name") or item.get("field")
                    if k:
                        out[str(k)] = str(item.get("value", ""))
            return out
        return v


class ResourceLookup(Skill):
    name = "resource_lookup"
    description = (
        "Show / list / find records of ONE Fusion REST resource (e.g. invoices, "
        "suppliers, purchase orders, payments), with optional equality filters and "
        "a requested column list. Use for any single-entity 'show me ...' question."
    )
    result_key = "records"
    params_model = ResourceLookupParams

    def plan(self, params: ResourceLookupParams) -> list[Step]:
        if not params.resource:
            raise SkillError("resource_lookup needs a resource name")
        filters = {k: str(v) for k, v in (params.filters or {}).items() if v not in (None, "")}
        q = None
        if filters:
            # ONE clause only; the rest are applied client-side by the runtime
            attr, val = next(iter(filters.items()))
            safe = str(val).replace("'", "''")
            q = f"{attr}='{safe}'"
        fields = list(params.fields) if params.fields else None
        return [Step("records", params.resource, q=q, fields=fields,
                     note=f"{params.resource} lookup", limit=params.limit)]

    def compute(self, rows: dict[str, list[dict]], params: ResourceLookupParams) -> dict:
        data = rows.get("records") or []
        filters = {k: str(v) for k, v in (params.filters or {}).items() if v not in (None, "")}
        # client-side filtering for any filter beyond the one sent as q=
        if len(filters) > 1:
            first = next(iter(filters))
            for attr, val in list(filters.items())[1:]:
                data = [r for r in data
                        if str(r.get(attr) or "").casefold() == str(val).casefold()]
        limit = params.limit or 200
        truncated = len(data) > limit
        data = data[:limit]
        return {
            "resource": params.resource,
            "filters": filters,
            "count": len(data),
            "truncated": truncated,
            "records": data,
        }

    def answer_template(self, facts: dict) -> str:
        res = facts.get("resource", "records")
        n = facts.get("count", 0)
        total = None
        for v in (facts.get("total_results_by_step") or {}).values():
            if isinstance(v, int) and (total is None or v > total):
                total = v
        if not n:
            return f"No {res} record matched."
        if total and total > n:
            return (f"Showing the first {n:,} of {total:,} {res} record(s) "
                    f"— narrow the question with a filter to see more.")
        if facts.get("truncated"):
            return f"Returned {n:,} {res} record(s) (truncated to the requested limit)."
        return f"Returned {n:,} {res} record(s)."
