"""Fusion REST client — the only place that talks to the pod.

Read-only.  Implements the pod behaviours measured on this tenant:

  * pagination via limit/offset while `hasMore` is true (`totalResults=true`
    gives a full count on the first page);
  * a single `q=` clause per call — anything else is filtered client-side by
    the caller (a wrong separator silently returns 0 rows with HTTP 200);
  * `fields=` is strict: on an invalid name the response is empty (or HTTP 500
    on some resources) — a 500 with fields is retried once without fields;
  * 401 `WWW-Authenticate: Basic realm="owsm"` occurs transiently — retried;
  * 404 on a keyed/child path means "not found", not an error.
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

import httpx


class FusionError(RuntimeError):
    """A Fusion REST call failed."""


@dataclass
class FetchResult:
    resource: str
    q: str | None
    fields: str | None
    rows: list[dict]
    count: int | None
    total_results: int | None
    pages: int
    truncated: bool
    warning: str | None = None

    def as_dict(self) -> dict:
        return {
            "resource": self.resource,
            "q": self.q,
            "fields": self.fields,
            "rows": self.rows,
            "count": self.count,
            "total_results": self.total_results,
            "pages": self.pages,
            "truncated": self.truncated,
            "warning": self.warning,
        }


class FusionClient:
    def __init__(
        self,
        base_url: str,
        username: str,
        password: str,
        *,
        page_size: int = 200,
        max_rows: int = 200_000,
        timeout: float = 120.0,
        max_retries: int = 2,
    ):
        self.base_url = base_url.rstrip("/")
        self.page_size = page_size
        self.max_rows = max_rows
        self.max_retries = max_retries
        self._client = httpx.Client(
            auth=(username, password),
            timeout=timeout,
            headers={"Accept": "application/json"},
        )

    def close(self) -> None:
        self._client.close()

    # ---- one page ----

    def _get(self, resource: str, params: dict[str, Any]) -> dict:
        url = f"{self.base_url}/{resource}"
        last: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                r = self._client.get(url, params=params)
            except httpx.HTTPError as exc:  # network hiccup
                last = exc
                time.sleep(1.0 + attempt)
                continue
            if r.status_code == 200:
                return r.json()
            if r.status_code == 404:
                return {"items": [], "hasMore": False, "totalResults": 0, "_not_found": True}
            if r.status_code in (401, 429) or r.status_code >= 500:
                last = FusionError(f"HTTP {r.status_code} on /{resource}: {r.text[:200]}")
                time.sleep(1.0 + attempt * 2)
                continue
            raise FusionError(
                f"HTTP {r.status_code} on /{resource} params={params}: {r.text[:300]}"
            )
        raise FusionError(f"Fusion REST call failed after retries: {last}")

    # ---- one page as a dataclass ----

    def get_page(
        self,
        resource: str,
        *,
        q: str | None = None,
        fields: str | None = None,
        limit: int | None = None,
        offset: int = 0,
        order_by: str | None = None,
        total_results: bool = True,
        finder: str | None = None,
    ) -> tuple[list[dict], dict, str | None]:
        limit = limit or self.page_size
        params: dict[str, Any] = {"limit": limit, "offset": offset,
                                  "onlyData": "true"}
        if q:
            params["q"] = q
        if fields:
            params["fields"] = fields
        if order_by:
            params["orderBy"] = order_by
        if finder:
            params["finder"] = finder
        if total_results:
            params["totalResults"] = "true"
        try:
            body = self._get(resource, params)
            warning = None
        except FusionError as exc:
            # quirk: `fields=` invalid can 500 — retry once without projection
            if fields and "500" in str(exc):
                params.pop("fields", None)
                body = self._get(resource, params)
                warning = "fields= caused a 500; retried without projection"
            else:
                raise
        return list(body.get("items") or []), body, warning

    # ---- all pages ----

    def fetch_all(
        self,
        resource: str,
        *,
        q: str | None = None,
        fields: str | None = None,
        order_by: str | None = None,
        finder: str | None = None,
        max_rows: int | None = None,
    ) -> FetchResult:
        cap = max_rows or self.max_rows
        rows: list[dict] = []
        offset = 0
        pages = 0
        total: int | None = None
        count: int | None = None
        warning: str | None = None
        truncated = False

        while True:
            items, body, warn = self.get_page(
                resource, q=q, fields=fields, limit=self.page_size,
                offset=offset, order_by=order_by, finder=finder,
            )
            pages += 1
            if warn:
                warning = warn
            rows.extend(items)
            if total is None:
                total = body.get("totalResults")
            count = body.get("count")
            has_more = bool(body.get("hasMore"))
            if not items or not has_more:
                break
            offset += len(items)
            if len(rows) >= cap:
                truncated = True
                break

        return FetchResult(
            resource=resource, q=q, fields=fields, rows=rows,
            count=count, total_results=total, pages=pages,
            truncated=truncated, warning=warning,
        )
