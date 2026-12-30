#!/usr/bin/env python3
"""promptkit.py — run a prompt end to end against Fusion REST.

    python scripts/promptkit.py --run --prompt "Compare ordered vs invoiced for purchase order 162034."

Flow:  prompt -> DeepSeek interpret -> FastMCP tools -> Fusion REST -> compute
       -> DeepSeek synthesize -> Answer + Summary

Options:
    --prompt TEXT ...    one or more prompts to run (in order)
    --show-plan          also print the chosen skill, parameters and REST calls
    --show-usage         also print DeepSeek token usage
"""
from __future__ import annotations

import argparse
import asyncio
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from promptkit.catalog import Catalog                    # noqa: E402
from promptkit.config import ConfigError, load_config    # noqa: E402
from promptkit.graph import ToolBox, build_graph         # noqa: E402
from promptkit.llm import DeepSeek                       # noqa: E402
from promptkit.output import render_answer, render_details  # noqa: E402


def _check_mcp(mcp_url: str) -> str | None:
    """Return None if the MCP server answers, else an error message."""
    try:
        tools = asyncio.run(ToolBox(mcp_url).ping())
    except Exception as exc:
        return (f"MCP server is not reachable at {mcp_url} ({type(exc).__name__}: {exc}).\n"
                f"Start it first:  python scripts/run_mcp_server.py\n"
                f"or point PROMPTKIT_MCP_URL at a running server.")
    if not tools:
        return f"MCP server at {mcp_url} exposes no tools"
    return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Run a prompt end to end against Fusion REST")
    ap.add_argument("--run", action="store_true", help="run the prompt(s) end to end")
    ap.add_argument("--prompt", nargs="+", required=True, help="one or more prompts")
    ap.add_argument("--show-plan", action="store_true",
                    help="print the chosen skill, parameters and REST calls")
    ap.add_argument("--show-usage", action="store_true", help="print DeepSeek token usage")
    ap.add_argument("--json", action="store_true", help="print the full state as JSON")
    args = ap.parse_args(argv)

    if not args.run:
        ap.error("use --run with --prompt")

    try:
        config = load_config()
    except ConfigError as exc:
        print(f"configuration error: {exc}", file=sys.stderr)
        return 2

    error = _check_mcp(config.mcp_url)
    if error:
        print(f"error: {error}", file=sys.stderr)
        return 3

    catalog = Catalog(config.catalogue_path)
    llm = DeepSeek(config.deepseek_api_key, config.deepseek_model, config.deepseek_base_url)
    graph = build_graph(catalog, config.mcp_url, llm)

    exit_code = 0
    try:
        for prompt in args.prompt:
            t0 = time.time()
            state = asyncio.run(graph.ainvoke({"prompt": prompt}))
            print(render_answer(state))
            if args.show_plan:
                print(render_details(state))
            if args.show_usage:
                u = llm.usage
                print(f"\nDeepSeek: {u.calls} call(s), {u.prompt_tokens} prompt tokens, "
                      f"{u.completion_tokens} completion tokens")
            print(f"({time.time() - t0:.1f}s)")
            print()
    except Exception as exc:  # surface the failure cleanly
        print(f"error: {exc}", file=sys.stderr)
        exit_code = 1
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
