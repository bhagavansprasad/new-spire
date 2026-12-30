"""The Fusion REST catalogue — the single source of truth about what can be called.

The catalogue is compiled from the Oracle REST documentation (OpenAPI, 26D) by
`scripts/build_catalogue.py` into `data/catalogue.json`.  Nothing here knows
about a particular module or entity: it reads the catalogue and answers two
questions:

    catalog.get("invoices")          -> the resource record
    catalog.search("ap liability")   -> ranked candidate resources (BM25)

Tokenisation splits CamelCase and snake_case so `InvoiceAmount` reads as
`invoice amount`.
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

_CAMEL = re.compile(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")
_WORD = re.compile(r"[A-Za-z0-9]+")

# Business abbreviations -> words that appear in the Fusion docs.
DEFAULT_SYNONYMS: dict[str, list[str]] = {
    "ap": ["payables", "invoice", "supplier"],
    "ar": ["receivables", "customer"],
    "gl": ["ledger", "general ledger", "accounting"],
    "po": ["purchase order"],
    "purchase": ["purchase order"],
    "supplier": ["supplier", "vendor"],
    "vendor": ["supplier"],
    "liab": ["liability"],
    "liability": ["liability", "balance", "account"],
    "statement": ["statement", "transaction", "bank"],
    "reconciled": ["reconciliation", "clearing", "reconciled"],
    "unreconciled": ["clearing", "reconciled"],
    "invoiced": ["invoice"],
    "ordered": ["order", "ordered"],
    "payment": ["payment", "payables"],
    "payments": ["payment", "payables"],
}


def _norm(tok: str) -> str:
    """Crude singular normalisation so 'invoices' matches 'invoice'."""
    if len(tok) > 3 and tok.endswith("s") and not tok.endswith("ss"):
        return tok[:-1]
    return tok


def tokens(text: str) -> list[str]:
    """Lower-cased word tokens, CamelCase split, singular-normalised."""
    split = _CAMEL.sub(" ", text or "")
    return [_norm(w.lower()) for w in _WORD.findall(split)]


def _resource_text(name: str, res: dict) -> str:
    """The searchable text for one resource."""
    parts = [name, res.get("title") or "", res.get("description") or ""]
    attrs = res.get("attributes") or {}
    for aname, a in attrs.items():
        parts.append(aname)
        parts.append(a.get("title") or "")
        parts.append(a.get("description") or "")
    return _CAMEL.sub(" ", " ".join(parts))


@dataclass
class Match:
    name: str
    score: float
    resource: dict


class Catalog:
    """Loads `data/catalogue.json` and provides lookup + ranked search."""

    def __init__(self, path: str | Path, synonyms: dict[str, list[str]] | None = None):
        self.path = Path(path)
        if not self.path.exists():
            raise FileNotFoundError(
                f"catalogue not found at {self.path} — run scripts/build_catalogue.py"
            )
        data = json.loads(self.path.read_text())
        self.meta: dict = data.get("meta", {})
        self.resources: dict[str, dict] = data.get("resources", {})
        self.synonyms = dict(DEFAULT_SYNONYMS)
        if synonyms:
            self.synonyms.update(synonyms)

        # ---- BM25 index over every resource ----
        self._names: list[str] = list(self.resources)
        self._name_toks: list[set[str]] = [set(tokens(n)) for n in self._names]
        self._toks: list[list[str]] = []
        self._len: list[int] = []
        df: Counter = Counter()
        for name in self._names:
            t = tokens(_resource_text(name, self.resources[name]))
            self._toks.append(t)
            self._len.append(len(t))
            df.update(set(t))
        self._df = df
        self._avgdl = (sum(self._len) / len(self._len)) if self._len else 1.0
        self._N = len(self._names)

    # ---- lookup ----

    def get(self, name: str) -> dict | None:
        return self.resources.get(name)

    def names(self) -> list[str]:
        return list(self._names)

    def describe(self, name: str) -> dict | None:
        """The resource's attributes, for the LLM/lookup."""
        res = self.resources.get(name)
        if not res:
            return None
        return {
            "resource": name,
            "title": res.get("title"),
            "application": res.get("application"),
            "module": res.get("module"),
            "description": res.get("description"),
            "attributes": res.get("attributes", {}),
            "children": res.get("children", []),
            "children_detail": res.get("children_detail", []),
        }

    def child_attrs(self, name: str, child_path: str) -> dict:
        """Attributes of a child collection (matched by its path template)."""
        res = self.resources.get(name) or {}
        for c in res.get("children_detail") or []:
            if c.get("path") == child_path:
                return c.get("attributes") or {}
        return {}

    # ---- search ----

    def expand(self, query: str) -> list[str]:
        """Query tokens + synonym expansion."""
        base = tokens(query)
        out = list(base)
        for t in base:
            extra = self.synonyms.get(t)
            if extra:
                for phrase in extra:
                    out.extend(tokens(phrase))
        return out

    def search(self, query: str, limit: int = 10) -> list[Match]:
        """BM25-ranked candidate resources for a free-text query."""
        q = list(dict.fromkeys(self.expand(query)))  # dedupe, order-preserving
        if not q:
            return []
        qtoks = set(q)
        k1, b = 1.5, 0.3                      # light length normalisation
        NAME_BOOST = 12.0                     # a name token match is strong evidence
        scored: list[tuple[float, int]] = []
        for i, doc in enumerate(self._toks):
            if not doc:
                continue
            counts = Counter(doc)
            s = 0.0
            for w in q:
                c = counts.get(w)
                if not c:
                    continue
                df = self._df.get(w, 0)
                if df == 0:
                    continue
                idf = math.log(1 + (self._N - df + 0.5) / (df + 0.5))
                s += idf * (c * (k1 + 1)) / (c + k1 * (1 - b + b * self._len[i] / self._avgdl))
            # name-match boost: a query word that is part of the resource name
            # is strong evidence (e.g. "invoice" -> invoices)
            s += NAME_BOOST * len(qtoks & self._name_toks[i])
            if s > 0:
                scored.append((s, i))
        scored.sort(reverse=True)
        return [Match(self._names[i], round(s, 3), self.resources[self._names[i]])
                for s, i in scored[:limit]]
