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

    def as_dict(self) -> dict:
        return {"id": self.id, "resource": self.resource, "q": self.q,
                "fields": self.fields, "note": self.note,
                "fetch_all": self.fetch_all, "limit": self.limit}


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
