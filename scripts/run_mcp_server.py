#!/usr/bin/env python3
"""run_mcp_server.py — start the promptkit FastMCP server as a standalone HTTP service.

    python scripts/run_mcp_server.py                 # http://127.0.0.1:8765/mcp
    python scripts/run_mcp_server.py --port 8765
    python scripts/run_mcp_server.py --host 0.0.0.0

Transport is Streamable HTTP (`--transport http`, FastMCP's default HTTP mode).
The client (scripts/promptkit.py) connects to this URL — no stdio, no in-process
server.  Run this in one terminal (or as a service) and promptkit in another.

The server exposes four fixed tools over the Fusion REST catalogue:
    find_resources, describe_resource, query_resource, disclose
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from promptkit.catalog import Catalog                 # noqa: E402
from promptkit.config import ConfigError, load_config, mcp_host_port  # noqa: E402
from promptkit.fusion import FusionClient              # noqa: E402
from promptkit.mcp_server import build_server          # noqa: E402


def main(argv: list[str] | None = None) -> int:
    default_host, default_port = mcp_host_port()
    ap = argparse.ArgumentParser(description="Run the promptkit FastMCP server (HTTP)")
    ap.add_argument("--host", default=default_host, help="bind host (default 127.0.0.1)")
    ap.add_argument("--port", type=int, default=default_port, help="bind port (default 8765)")
    ap.add_argument("--path", default="/mcp", help="Streamable HTTP path (default /mcp)")
    ap.add_argument("--transport", default="http", choices=["http", "streamable-http", "sse"])
    args = ap.parse_args(argv)

    try:
        config = load_config()
    except ConfigError as exc:
        print(f"configuration error: {exc}", file=sys.stderr)
        return 2

    catalog = Catalog(config.catalogue_path)
    fusion = FusionClient(
        config.fusion_base, config.fusion_user, config.fusion_password,
        page_size=config.page_size, max_rows=config.max_rows,
        timeout=config.timeout_sec,
    )
    server = build_server(catalog, fusion, max_rows=config.max_rows)

    print(f"promptkit MCP server -> http://{args.host}:{args.port}{args.path} "
          f"(transport={args.transport})", flush=True)
    print(f"  catalogue: {config.catalogue_path} "
          f"({catalog.meta.get('resource_count')} resources)", flush=True)
    try:
        server.run(transport=args.transport, host=args.host, port=args.port,
                   path=args.path, show_banner=False)
    finally:
        fusion.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
