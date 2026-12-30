"""Skill interface — one pluggable business computation.

A Skill is the only place that knows *what to compute*.  The generic runtime
(catalogue → MCP tools → REST → paging → LLM) knows nothing about a specific
question.  Adding a new capability = adding one Skill module to the registry.

Every skill:

  * declares a pydantic `params_model` — the slots the LLM fills;
  * `plan(params)` returns the REST reads (Step list);
  * `compute(rows, params)` turns fetched rows into a `facts` dict;
  * `answer_template(facts)` gives a deterministic fallback sentence.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel


@dataclass
class Step:
    """One planned read against a Fusion REST resource.

    fetch_all=False (default) -> read ONE page (fast: a "show me" question does
    not need the whole table).  fetch_all=True -> page through the whole
    collection (needed only when the computation must be exhaustive, e.g. a
    sum over every purchase order of a supplier).
    """
    id: str
    resource: str
    q: str | None = None
    fields: list[str] | None = None
    note: str = ""
    fetch_all: bool = False
    limit: int | None = None          # when fetch_all is False, the max rows wanted
    path: str | None = None            # child path template, e.g. /invoices/{id}/child/invoiceLines
    path_params: dict | None = None     # values for the {..} in `path`
    finder: str | None = None          # Fusion finder, e.g. AccountBalanceFinder;...
    # -- fan-out: repeat this step once per row of a previous step -----------------
    fanout_from: str | None = None      # the parent step id
    fanout_field: str | None = None     # the field on a parent row to use as the value
    fanout_param: str | None = None     # which {param} in `path` receives that value
    q_template: str | None = None       # or a `q` string with a {value} placeholder
    max_parents: int | None = None      # cap how many parents to fan out over
    tolerate_errors: bool = False       # skip a failing parent instead of aborting
    fanout_where: list[dict] | None = None  # AND-ed conditions selecting the parents
    result_where: list[dict] | None = None  # AND-ed conditions on the fetched rows

    def as_dict(self) -> dict:
        return {"id": self.id, "resource": self.resource, "q": self.q,
                "fields": self.fields, "note": self.note,
                "fetch_all": self.fetch_all, "limit": self.limit,
                "path": self.path, "path_params": self.path_params,
                "finder": self.finder,
                "fanout_from": self.fanout_from, "fanout_field": self.fanout_field,
                "fanout_param": self.fanout_param, "q_template": self.q_template,
                "max_parents": self.max_parents,
                "tolerate_errors": self.tolerate_errors,
                "fanout_where": self.fanout_where,
                "result_where": self.result_where}

    def resolved_path(self) -> str | None:
        """`path` with its {params} substituted, or None for a plain resource."""
        if not self.path:
            return None
        out = self.path
        for k, v in (self.path_params or {}).items():
            out = out.replace("{" + k + "}", str(v))
        return out


class SkillError(RuntimeError):
    """The skill cannot plan or compute for these parameters."""


class Skill:
    """Base class. Subclass and register in skills/__init__.py."""

    name: str = ""
    description: str = ""
    result_key: str = "result"          # the labelled result set in the output
    params_model: type[BaseModel] = BaseModel

    def plan(self, params: BaseModel) -> list[Step]:      # pragma: no cover
        raise NotImplementedError

    def compute(self, rows: dict[str, list[dict]], params: BaseModel) -> dict:  # pragma: no cover
        raise NotImplementedError

    def answer_template(self, facts: dict) -> str:        # pragma: no cover
        raise NotImplementedError

    # ---- helpers shared by skills ----

    def params_schema(self) -> dict:
        """A compact JSON schema of the slots, for the interpreter prompt."""
        try:
            return self.params_model.model_json_schema()
        except Exception:
            return {}


def as_dict(obj: Any) -> dict:
    if isinstance(obj, BaseModel):
        return obj.model_dump()
    return dict(obj)
