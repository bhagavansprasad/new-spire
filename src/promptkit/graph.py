"""LangGraph state machine — prompt → interpret → MCP tools → REST → compute → answer.

    retrieve → interpret → plan → execute → compute → synthesize → finalize
                    │
                    └─(no skill fits)→ disclose → finalize

The LLM only does ONE thing: pick a skill and fill its slots (interpret).
Synthesis is LOCAL — the answer sentence is the skill's deterministic template
built from the computed facts, so no Fusion data is ever sent to the model.
Every number is produced in Python from live REST rows.
"""
from __future__ import annotations

import json
import re
from typing import Any, TypedDict

from fastmcp import Client
from langgraph.graph import END, StateGraph

from .catalog import Catalog
from .llm import DeepSeek, LLMError
from .skills import skills_prompt_block
from .skills.base import SkillError
from .skills import get_skill

_PO_RE = re.compile(r"purchase\s+order\s*(?:number|no\.?|#)?\s*([0-9]{2,})", re.IGNORECASE)


class State(TypedDict, total=False):
    prompt: str
    candidates: list[dict]
    choice: dict
    skill_name: str | None
    params: dict
    steps: list[dict]
    rows: dict[str, list[dict]]
    fetch_meta: dict
    facts: dict
    result_key: str
    answer: str
    disclosure: str | None
    summary: dict
    warnings: list[str]
    error: str | None


class ToolBox:
    """Async client for the promptkit FastMCP server (HTTP endpoint).

    The MCP server runs as its own process (scripts/run_mcp_server.py) and this
    client talks to it over Streamable HTTP — never stdio, never in-process.
    """

    def __init__(self, mcp_url: str):
        self._url = mcp_url

    async def call(self, tool: str, **kwargs) -> Any:
        async with Client(self._url) as client:
            result = await client.call_tool(tool, kwargs)
            if getattr(result, "is_error", False):
                raise RuntimeError(f"MCP tool {tool} failed: {result.content}")
            return result.data

    async def ping(self) -> list[str]:
        """List the tools exposed by the running server (connection check)."""
        async with Client(self._url) as client:
            tools = await client.list_tools()
            return [t.name for t in tools]


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------

def _resolved_path(step: dict) -> str | None:
    """`path` with its {params} substituted, or None for a plain resource read."""
    path = step.get("path")
    if not path:
        return None
    out = path
    for k, v in (step.get("path_params") or {}).items():
        out = out.replace("{" + k + "}", str(v))
    return out


def _match_condition(row: dict, cond: dict) -> bool:
    """One fan-out parent filter condition."""
    if "any_of" in cond:
        return any(_match_condition(row, c) for c in cond["any_of"])
    v = row.get(cond.get("field") or "")
    if "not_null" in cond:
        return bool(v) == bool(cond["not_null"])
    if "equals" in cond:
        return str(v or "").casefold() == str(cond["equals"]).casefold()
    if "not_equals" in cond:
        return str(v or "").casefold() != str(cond["not_equals"]).casefold()
    if "is_true" in cond:
        return bool(v) == bool(cond["is_true"])
    return True


def _parent_ok(row: dict, where: list[dict] | None) -> bool:
    return all(_match_condition(row, c) for c in (where or []))


def _candidate_block(candidates: list[dict]) -> str:
    lines = []
    for c in candidates[:10]:
        desc = (c.get("description") or "").replace("\n", " ")[:220]
        line = (f"- {c['resource']} [{c.get('module') or c.get('application') or ''}]"
                + (f": {desc}" if desc else ""))
        attrs = c.get("attributes") or []
        if attrs:
            line += "\n    attributes: " + ", ".join(attrs[:60])
        lines.append(line)
    return "\n".join(lines)


# --------------------------------------------------------------------------
# graph builder
# --------------------------------------------------------------------------

def build_graph(catalog: Catalog, mcp_url: str, llm: DeepSeek, *, debug: bool = False):
    toolbox = ToolBox(mcp_url)
    skills_block = skills_prompt_block()

    # ---------------- 1. retrieve -----------------------------------------
    async def retrieve(state: State) -> dict:
        matches = catalog.search(state["prompt"], limit=10)
        candidates = [{
            "resource": m.name,
            "title": m.resource.get("title"),
            "module": m.resource.get("module"),
            "application": m.resource.get("application"),
            "description": m.resource.get("description") or "",
            "attributes": list((m.resource.get("attributes") or {}))[:60],
        } for m in matches]
        return {"candidates": candidates}

    # ---------------- 2. interpret ----------------------------------------
    async def interpret(state: State) -> dict:
        system = (
            "You are the planning step of a Fusion Financials assistant.\n"
            "Choose exactly ONE skill from the list below and fill its parameters "
            "from the user's prompt.\n\n"
            f"Skills:\n{skills_block}\n\n"
            "Relevant Fusion REST resources retrieved from the documentation catalogue:\n"
            f"{_candidate_block(state.get('candidates', []))}\n\n"
            'Reply with a single JSON object only: '
            '{"skill": "<skill name>", "params": {...}, "reason": "<short>"}.\n'
            'If no skill can answer the prompt, reply {"skill": null, "reason": "..."}.'
        )
        user = state["prompt"]
        try:
            choice = llm.json_call(system, user, max_tokens=600)
        except (LLMError, Exception) as exc:      # fall back to a small heuristic
            choice = _heuristic_choice(state["prompt"])
            choice["reason"] = f"LLM interpretation failed ({exc}); heuristic fallback"

        skill_name = choice.get("skill")
        params = choice.get("params") or {}
        if skill_name and get_skill(skill_name) is None:
            skill_name, params = None, {}
        return {"choice": choice, "skill_name": skill_name, "params": params}

    # ---------------- 3. plan ---------------------------------------------
    async def plan(state: State) -> dict:
        skill = get_skill(state.get("skill_name") or "")
        if skill is None:
            return {"disclosure": state.get("choice", {}).get("reason")
                    or "no skill matched this prompt"}
        try:
            params = skill.params_model(**state.get("params", {}))
        except Exception as exc:                  # pydantic validation
            return {"disclosure": f"could not read the interpreted parameters: {exc}"}
        try:
            steps = skill.plan(params)
        except SkillError as exc:
            return {"disclosure": str(exc)}
        # validate every step's resource and its fields/filters against the catalogue
        warnings: list[str] = []
        for s in steps:
            res = catalog.get(s.resource)
            if res is None:
                if s.path:
                    # an undocumented endpoint read by path (e.g. contractLegalEntityLedgers)
                    warnings.append(
                        f"{s.resource} is not in the catalogue; reading by path {s.path}")
                    continue
                return {"disclosure": f"resource '{s.resource}' is not in the Fusion REST catalogue"}
            if s.path:
                # a child collection: its attributes live under the matching child record
                child = next((c for c in (res.get("children_detail") or [])
                              if c.get("path") == s.path), None)
                known = set((child or {}).get("attributes") or {})
                if child is None:
                    warnings.append(
                        f"unknown child path on {s.resource}: {s.path}")
            else:
                known = set((res.get("attributes") or {}))
            if s.fields and known:
                keep = [f for f in s.fields if f in known]
                dropped = [f for f in s.fields if f not in known]
                if dropped:
                    warnings.append(
                        f"dropped unknown field(s) on {s.resource}: {', '.join(dropped)}")
                s.fields = keep or None
        # same check for the parameter-level filters/fields (generic lookup skill)
        if isinstance(state.get("params"), dict):
            all_attrs: set[str] = set()
            for s in steps:
                all_attrs |= set(((catalog.get(s.resource) or {}).get("attributes") or {}))
            for fname in ("filters", "fields"):
                val = getattr(params, fname, None)
                if not val:
                    continue
                if fname == "filters" and isinstance(val, dict):
                    bad = [k for k in val if k not in all_attrs]
                    if bad:
                        warnings.append(f"dropped unknown filter(s): {', '.join(bad)}")
                        for k in bad:
                            val.pop(k, None)
                elif fname == "fields" and isinstance(val, list):
                    bad = [k for k in val if k not in all_attrs]
                    if bad:
                        warnings.append(f"dropped unknown field(s): {', '.join(bad)}")
                        setattr(params, "fields", [k for k in val if k in all_attrs])
        return {"steps": [s.as_dict() for s in steps], "params": params.model_dump(),
                "warnings": warnings}

    # ---------------- 4. execute ------------------------------------------
    async def _fetch(target, *, q=None, fields=None, fetch_all=False,
                     target_rows=200, path=None, finder=None, chunk=200):
        """Page one REST call in chunks; returns (rows, pages, total, truncated).

        Chunk size adapts to the row width: a narrow projection (a few fields)
        can safely return 500 rows per call (Fusion's cap), a wide one fewer —
        that keeps every MCP response well under the 1 MB stream limit while
        avoiding hundreds of tiny calls for big collections.
        """
        collected: list[dict] = []
        offset = 0
        pages = 0
        total = None
        truncated = False
        want = None if fetch_all else target_rows
        size = max(20, min(int(chunk or 200), 500))
        while True:
            res = await toolbox.call(
                "query_resource",
                resource=target,
                q=q,
                fields=fields,
                limit=size,
                offset=offset,
                fetch_all=False,
                path=path,
                finder=finder,
            )
            if isinstance(res, dict) and res.get("error"):
                raise RuntimeError(res["error"])
            items = res.get("rows", [])
            pages += 1
            if total is None:
                total = res.get("total_results")
            collected.extend(items)
            if not items or not res.get("has_more"):
                break
            # adapt: keep ~350 KB of rows per response
            try:
                per_row = max(1, len(json.dumps(items[:3])) // max(1, len(items[:3])))
                size = max(50, min(500, 350_000 // per_row))
            except Exception:
                pass
            offset += len(items)
            if want is not None and len(collected) >= want:
                if total is not None and total > len(collected):
                    truncated = True
                break
        if want is not None and len(collected) > want:
            collected = collected[:want]
            truncated = True
        return collected, pages, total, truncated

    async def execute(state: State) -> dict:
        """Fetch each planned step through the MCP server, chunked.

        Every MCP call returns at most CHUNK_ROWS rows — a full Fusion row runs
        to a few KB, so one large response would exceed the Streamable-HTTP
        stream limit (1 MB).  Chunking keeps every response small and lets an
        exhaustive scope (e.g. all POs of a supplier) page until hasMore is false.

        A step with `fanout_from` is repeated once per row of that parent step
        (e.g. the invoice lines of every invoice).  Each child row carries the
        parent value under `_parent` so the skill can group them.
        """
        rows: dict[str, list[dict]] = {}
        meta: dict[str, dict] = {}
        skipped: list[str] = []
        for step in state.get("steps", []):
            fields = ",".join(step["fields"]) if step.get("fields") else None
            fetch_all = bool(step.get("fetch_all"))
            target_rows = step.get("limit") or 200

            if not step.get("fanout_from"):
                collected, pages, total, truncated = await _fetch(
                    step["resource"], q=step.get("q"), fields=fields,
                    fetch_all=fetch_all, target_rows=target_rows,
                    path=_resolved_path(step), finder=step.get("finder"),
                )
                if step.get("result_where"):
                    collected = [r for r in collected
                                 if _parent_ok(r, step.get("result_where"))]
                rows[step["id"]] = collected
                meta[step["id"]] = {
                    "resource": step["resource"], "q": step.get("q"),
                    "rows": len(collected), "total_results": total,
                    "pages": pages, "truncated": truncated,
                }
                continue

            # ---- fan-out: one fetch per parent row ----
            parents = rows.get(step["fanout_from"]) or []
            parents = [p for p in parents if _parent_ok(p, step.get("fanout_where"))]
            cap = step.get("max_parents")
            if cap:
                parents = parents[:cap]
            collected: list[dict] = []
            pages = 0
            truncated = False
            for parent in parents:
                value = parent.get(step.get("fanout_field") or "")
                if value in (None, ""):
                    continue
                path = None
                if step.get("path"):
                    params = dict(step.get("path_params") or {})
                    if step.get("fanout_param"):
                        params[step["fanout_param"]] = value
                    path = step["path"]
                    for k, v in params.items():
                        path = path.replace("{" + k + "}", str(v))
                q = None
                if step.get("q_template"):
                    q = step["q_template"].format(value=value)
                elif step.get("q"):
                    q = step["q"]
                try:
                    got, pg, _t, tr = await _fetch(
                        step["resource"], q=q, fields=fields,
                        fetch_all=fetch_all, target_rows=target_rows,
                        path=path, finder=step.get("finder"),
                    )
                except Exception as exc:          # one bad parent must not kill the step
                    if step.get("tolerate_errors"):
                        skipped.append(f"{step['id']}[{value}]: {str(exc)[:120]}")
                        continue
                    raise
                pages += pg
                truncated = truncated or tr
                for r in got:
                    r = dict(r)
                    r["_parent"] = value
                    collected.append(r)
            if step.get("result_where"):
                collected = [r for r in collected
                             if _parent_ok(r, step.get("result_where"))]
            rows[step["id"]] = collected
            meta[step["id"]] = {
                "resource": step["resource"], "q": step.get("q_template") or step.get("q"),
                "rows": len(collected), "parents": len(parents),
                "pages": pages, "truncated": truncated,
                "skipped": len(skipped),
            }
        warnings = list(state.get("warnings") or [])
        if skipped:
            warnings.append(f"fan-out skipped {len(skipped)} parent(s): " + "; ".join(skipped[:3]))
        return {"rows": rows, "fetch_meta": meta, "warnings": warnings}

    # ---------------- 5. compute ------------------------------------------
    async def compute(state: State) -> dict:
        skill = get_skill(state.get("skill_name") or "")
        params = skill.params_model(**(state.get("params") or {}))
        facts = skill.compute(state.get("rows", {}), params)
        # attach the pod's own totals so a partial read is disclosed, not hidden
        meta = state.get("fetch_meta") or {}
        totals = {k: m.get("total_results") for k, m in meta.items()
                  if m.get("total_results") is not None}
        if totals:
            facts.setdefault("total_results_by_step", totals)
        return {"facts": facts, "result_key": skill.result_key}

    # ---------------- 6. synthesize — LOCAL, no LLM ------------------------
    async def synthesize(state: State) -> dict:
        """Build the answer locally from the computed facts.

        No LLM call: Fusion rows/facts never leave the process.  The wording is
        the skill's deterministic template, so the same facts always produce the
        same sentence.
        """
        skill = get_skill(state.get("skill_name") or "")
        facts = state.get("facts") or {}
        if skill is None:
            return {"answer": ""}
        return {"answer": skill.answer_template(facts)}

    # ---------------- 7. disclose -----------------------------------------
    async def disclose(state: State) -> dict:
        return {"answer": state.get("disclosure") or "This question cannot be answered from REST.",
                "facts": {}, "result_key": "none"}

    # ---------------- 8. finalize ----------------------------------------
    async def finalize(state: State) -> dict:
        steps = state.get("steps", [])
        rows = state.get("rows", {})
        records_returned = sum(len(v) for v in rows.values())
        result_key = state.get("result_key") or "result"
        result_records = 1 if state.get("facts") else 0
        summary = {
            "steps_planned": len(steps),
            "records_returned": records_returned,
            "result_key": result_key,
            "result_records": result_records,
            "synthesized_records": result_records,
        }
        return {"summary": summary}

    # ---------------- graph wiring ----------------------------------------
    g = StateGraph(State)
    g.add_node("retrieve", retrieve)
    g.add_node("interpret", interpret)
    g.add_node("plan", plan)
    g.add_node("execute", execute)
    g.add_node("compute", compute)
    g.add_node("synthesize", synthesize)
    g.add_node("disclose", disclose)
    g.add_node("finalize", finalize)

    g.set_entry_point("retrieve")
    g.add_edge("retrieve", "interpret")
    g.add_edge("interpret", "plan")

    def after_plan(state: State) -> str:
        return "disclose" if state.get("disclosure") else "execute"

    g.add_conditional_edges("plan", after_plan, {"disclose": "disclose", "execute": "execute"})
    g.add_edge("execute", "compute")
    g.add_edge("compute", "synthesize")
    g.add_edge("synthesize", "finalize")
    g.add_edge("disclose", "finalize")
    g.add_edge("finalize", END)

    return g.compile()


# --------------------------------------------------------------------------
# heuristic fallback (used only if the LLM interpretation errors out)
# --------------------------------------------------------------------------

def _heuristic_choice(prompt: str) -> dict:
    m = _PO_RE.search(prompt or "")
    if m:
        return {"skill": "compare_ordered_invoiced",
                "params": {"po_number": m.group(1)}, "reason": "heuristic: PO number"}
    m = re.search(r"\bfor\s+(.+?)\.?\s*$", prompt or "", re.IGNORECASE)
    if m and "ordered" in (prompt or "").lower():
        return {"skill": "compare_ordered_invoiced",
                "params": {"supplier": m.group(1).strip()}, "reason": "heuristic: supplier scope"}
    return {"skill": None, "reason": "no heuristic matched"}
