# Fusion REST AI interface — generic design

**Status:** design only (no code yet).
**Date:** 2026-12-31.
**Scope:** an AI application that answers end-user prompts against **any module of any
Fusion application**, using **REST APIs only**. Nothing in the design is specific to a
module, an entity or a prompt.

**Stack (fixed):** DeepSeek (reasoning) · LangGraph (orchestration) · FastMCP (tool
layer) · Python (runtime) · FastAPI (ingress).

---

## 1. Principle — everything is driven by a catalogue, never by code

The graph contains **no module names, no prompt examples, no field names, no
endpoints**. All of that lives in a **catalogue** compiled from the given corpus:

| Catalogue part | Source file(s) | What it gives |
|---|---|---|
| Applications / modules | `rest_resources.json` `meta.modules`, tracking workbook `Modules` | the universe to reason over |
| **Callable surface** | `rest_resources.json` (548 resources, 3,266 attributes, 2,954 queryable, 1,023 GET ops) | one MCP tool per GET resource, with its real attribute names |
| **Dictionary / vocabulary** | `tables.json` (3,204), `views.json` (909), `pod_columns.csv` (168,705) | business-term → table/view/column, so prompts map to Fusion concepts, and "no REST route" is provable |
| **Route map (coverage + reason)** | `kg_module_route` rows in `<module>_routes.sql` (6,118 rows: 2,017 REST, 3,984 NONE with measured reason) | tells the app *which objects have a REST route and which do not, and why* → honest disclosure |
| **Declared joins** | `kg_module_compose` / `kg_module_compose_leg` (8 recipes, 18 legs) + shared attribute names | generic cross-resource joins (fan-out field, arg map, carry) |

Adding a Fusion application (e.g. Procurement) is a **data operation**: scrape its
REST book, compile the catalogue, restart. No graph code changes.

---

## 2. Two phases

```mermaid
flowchart LR
    subgraph Build time
      C1[dossiers/<app>/*.json<br/>tables/views/rest/pod] --> C2[Catalogue compiler]
      C2 --> C3[Tool registry<br/>FastMCP tool per GET resource]
      C2 --> C4[Semantic index<br/>resource+attribute descriptions]
      C2 --> C5[Coverage/disclosure table<br/>kg_module_route reasons]
      C2 --> C6[Join registry<br/>compose legs + shared keys]
    end
    subgraph Run time
      R1[Prompt] --> G[LangGraph] --> M[FastMCP tools] --> F[Fusion REST] --> G
    end
    C3 -.-> M
    C4 -.-> G
    C5 -.-> G
    C6 -.-> G
```

## 3. Build-time: the catalogue compiler

### 3.1 Tool registry — auto-generated from the REST catalogue

For every resource that has a **GET** operation (547 of 548) emit one MCP tool:

| Tool field | Derived from |
|---|---|
| name | `get_<resource>` (child resources: `get_<parent>_<child>`) |
| description | resource `description` + module + attribute summary |
| arguments | `q_clause` fields limited to **queryable** attributes; `fields`, `limit`, `offset`, `orderBy`; id/key argument for keyed GETs |
| return | rows + `hasMore` + `totalResults` + the raw request (provenance) |

Write operations (POST 319, PATCH 220, DELETE 132, PUT 28) are **excluded at compile
time** — the interface is strictly read-only.

### 3.2 Semantic index — turns an English prompt into candidate resources

One record per resource/attribute: name, title, description, module, data type. A
vector/lexical index over this corpus is what lets the graph narrow 548 resources (and
however many procurement adds) to a handful of candidates without hardcoding anything.

### 3.3 Coverage / disclosure table

From the route map, keep per object:
`object_name → route (REST / NONE) → measured reason`, plus the 2,954 queryable
attributes. This is what the app cites when a prompt asks for something REST cannot
reach: **a measured reason, not a guess**.

### 3.4 Join registry

Cross-resource joins come from two places:
- declared `kg_module_compose` legs (fan-out field, arg map, carry list) — the
  supplied, tested recipes;
- **generic discovery**: attributes shared by name across resources
  (`CreationDate` ×59, `LastUpdateDate` ×59, `CurrencyCode` ×19, `BusinessUnit` ×19,
  `Status` ×16 …), filtered by the join-key knowledge in the endpoint reference
  (e.g. supplier is `SupplierNumber` on `/invoices` but `SupplierId` on
  `/purchaseOrders` — the join key is **per edge**, never global).

---

## 4. Run-time: the LangGraph graph

State = `prompt`, `requirement`, `candidates[]`, `calls[]` (tool, endpoint, query,
status, rows), `result_table`, `answer`, `disclosure`.

```mermaid
flowchart TD
    P[prompt] --> I["① interpret — DeepSeek<br/>→ QuerySpec: target concepts,<br/>attributes, filters, grouping, window"]
    I --> R["② retrieve — deterministic<br/>semantic index → top-k resources"]
    R --> B["③ bind — DeepSeek (constrained to candidates)<br/>→ tool calls with real attribute names"]
    B --> V["④ validate — deterministic<br/>arg exists · field whitelisted · type · one q= clause · read-only · limit cap"]
    V --> X["⑤ execute — MCP client → FastMCP → REST<br/>pagination, quirks, retries"]
    X --> J["⑥ post-process — deterministic Python<br/>client-side filters · joins (join registry) · aggregation"]
    J --> S["⑦ synthesise — DeepSeek<br/>answer + table + provenance"]
    B -. nothing fits .-> D["⑧ disclose<br/>measured reason from route map"]
    X -. 0 rows / blocked .-> D
```

### 4.1 What the LLM does — and only this

| Node | LLM | Deterministic |
|---|---|---|
| ① interpret | yes | JSON-schema validation of the QuerySpec |
| ② retrieve | no | index lookup, top-k, module scoping |
| ③ bind | yes | candidate set is fixed; attribute names must exist in the candidate's attribute list |
| ④ validate | no | the whole gate |
| ⑤ execute | no | paging, retry, quirk middleware |
| ⑥ post-process | no | joins, filters, aggregates |
| ⑦ synthesise | yes | table attached unchanged; citation of calls |
| ⑧ disclose | no | reason string from the route map |

So the LLM never invents a resource or a field name: bind is constrained to the
retrieved candidates, and validate rejects anything not in the catalogue.

### 4.2 The query-spec contract (generic shape)

```
QuerySpec {
  intent:      list | count | aggregate | compare | lookup
  targets:     [ { concept: "supplier invoice", scope: hint } ]
  attributes:  [ "invoice number", "accounting period", ... ]
  filters:     [ { concept, operator, value } ]
  grouping:    [ ... ]
  window:      { from, to, period }
  limit
}
```

It names **business concepts only** — never endpoints or columns. Binding is the step
that maps concepts onto catalogued attributes.

## 5. Guardrails and seam handling (built in, from measured pod behaviour)

| Trap (measured) | Rule in the design |
|---|---|
| composite `q=` separator is `;`, not `AND`; wrong separator returns 200 with 0 rows | client sends ONE `q=` clause; everything else client-side |
| `fields=` with any invalid name fails (empty body; 500 on `/standardReceipts`) | project only fields from that resource's attribute list; drop `fields=` on any 500 |
| child paths 404 for unknown parent; single-record 404 | 404 → "no rows", never an error page |
| `orderBy` PascalCase only | normalise casing in the tool |
| default `limit` 10/25, practical max ~200 | paging tool with `truncated` flag |
| 401 `WWW-Authenticate: Basic realm="owsm"` | retry-after-delay; not a credential error |
| gzip responses | always decompress |
| REST applies data security (SQL does not) | "no rows visible to this user" is stated as such |
| fresh pod can return empty while loading | re-probe once before reporting empty |
| 396/548 resources carry no attribute metadata in the corpus | call `/describe` on the live pod at build time to fill the attribute lists |

## 6. Disclosure vs refusal

Every answer carries provenance: the endpoint(s) called, the exact query, HTTP status,
row count, timestamp. When no REST route exists for a requested concept, the app
answers with the **measured reason from the route map** (e.g. "no listable REST
resource maps `ARB_PAYMENT_AUDIT`; the Bill Management surface is one root —
`billManagementUsers`") rather than inventing data or silently returning nothing.

## 7. Extensibility contract — adding an application

1. Scrape the application's REST/table books into `docs/.../dossiers/<app>/`.
2. Run the catalogue compiler → tool registry / index / coverage / join registry grow.
3. Restart. The graph is unchanged. (This is how Procurement — `/purchaseOrders`,
   `/suppliers`, supplier sites, receipts — will be added; it is not in the current
   548-resource Financials catalogue.)

## 8. Known gaps to close before build

| Gap | Action |
|---|---|
| Procurement REST catalogue not present | scrape its farfa-style book (user confirmed details will be provided) |
| 396/548 resources lack attribute metadata | `/describe` enrichment against the live pod |
| Live pod URL + read-only credentials | to be provided by the user |
| DeepSeek endpoint (API vs local Ollama) | decide at build |

## 9. Non-goals (now)

- No SQL execution path in v1 (the tables/views/columns dictionary is used as
  vocabulary + disclosure evidence, not as a query engine).
- No writes to Fusion (the compiler drops every non-GET operation).

---

## 10. MCP server — a standalone HTTP service (not stdio, not in-process)

```
scripts/run_mcp_server.py  ──▶  FastMCP (Streamable HTTP)  ──▶  http://127.0.0.1:8765/mcp
                                                             ▲
scripts/promptkit.py  ──▶  fastmcp.Client(url)  ────────────┘   (HTTP, separate process)
```

* **Server**: `python scripts/run_mcp_server.py` (host/port `PROMPTKIT_MCP_HOST`,
  `PROMPTKIT_MCP_PORT`; default `127.0.0.1:8765`; path `/mcp`; transport `http`
  = Streamable HTTP).
* **Client**: `scripts/promptkit.py` connects to `PROMPTKIT_MCP_URL`
  (default `http://127.0.0.1:8765/mcp`) and **fails fast with exit 3** if the
  server is not reachable.
* **Tools exposed** (four, fixed — the catalogue grows, these do not):
  `find_resources`, `describe_resource`, `query_resource`, `disclose`.
* The server holds the Fusion REST client (credentials come from the server's
  environment) and reads `data/catalogue.json`; the CLI holds only the LangGraph
  graph + the DeepSeek client.

### Runbook

```
# terminal 1 — the MCP server (keep running)
python scripts/run_mcp_server.py

# terminal 2 — a prompt, end to end
python scripts/promptkit.py --run --prompt "Compare ordered vs invoiced for purchase order 162034."
python scripts/promptkit.py --run --prompt "..." --show-plan --show-usage
```
