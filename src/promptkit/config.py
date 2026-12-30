"""Runtime configuration — read once from the environment.

Environment variables (all Fusion/DeepSeek ones are already set in the shell):

    IKS_FUSION_BASE_URL      https://<pod>.ds-fa.oraclepdemos.com
    IKS_FUSION_USERNAME      read-only user
    IKS_FUSION_PASSWORD      password
    DEEPSEEK_API_KEY         DeepSeek API key
    DEEPSEEK_MODEL           optional, default "deepseek-chat"
    DEEPSEEK_BASE_URL        optional, default "https://api.deepseek.com"
    PROMPTKIT_API_VERSION    optional, default "11.13.18.05"

Fusion REST root = <IKS_FUSION_BASE_URL>/fscmRestApi/resources/<version>
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # new-arch/

DEFAULT_API_VERSION = "11.13.18.05"
DEFAULT_DEEPSEEK_MODEL = "deepseek-chat"
DEFAULT_DEEPSEEK_BASE_URL = "https://api.deepseek.com"


class ConfigError(RuntimeError):
    """A required environment variable is missing."""


DEFAULT_MCP_URL = "http://127.0.0.1:8765/mcp"


@dataclass(frozen=True)
class Config:
    fusion_base: str               # .../fscmRestApi/resources/11.13.18.05
    fusion_user: str
    fusion_password: str
    deepseek_api_key: str
    deepseek_model: str = DEFAULT_DEEPSEEK_MODEL
    deepseek_base_url: str = DEFAULT_DEEPSEEK_BASE_URL
    catalogue_path: Path = ROOT / "data" / "catalogue.json"
    mcp_url: str = DEFAULT_MCP_URL   # the running FastMCP HTTP server
    page_size: int = 200           # practical max Fusion allows before it gets slow
    max_rows: int = 200_000        # safety cap for a single resource fetch
    timeout_sec: float = 120.0


def mcp_url() -> str:
    """The MCP server URL (env PROMPTKIT_MCP_URL, default http://127.0.0.1:8765/mcp)."""
    return (os.environ.get("PROMPTKIT_MCP_URL") or "").strip() or DEFAULT_MCP_URL


def mcp_host_port() -> tuple[str, int]:
    """host/port for running the server, from PROMPTKIT_MCP_HOST / PROMPTKIT_MCP_PORT."""
    host = (os.environ.get("PROMPTKIT_MCP_HOST") or "").strip() or "127.0.0.1"
    try:
        port = int(os.environ.get("PROMPTKIT_MCP_PORT") or "8765")
    except ValueError:
        port = 8765
    return host, port


def _require(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise ConfigError(
            f"environment variable {name} is not set — it is required to call Fusion"
        )
    return value


def load_config() -> Config:
    raw_base = _require("IKS_FUSION_BASE_URL").rstrip("/")
    version = os.environ.get("PROMPTKIT_API_VERSION") or DEFAULT_API_VERSION
    fusion_base = f"{raw_base}/fscmRestApi/resources/{version}"
    return Config(
        fusion_base=fusion_base,
        fusion_user=_require("IKS_FUSION_USERNAME"),
        fusion_password=_require("IKS_FUSION_PASSWORD"),
        deepseek_api_key=_require("DEEPSEEK_API_KEY"),
        deepseek_model=os.environ.get("DEEPSEEK_MODEL") or DEFAULT_DEEPSEEK_MODEL,
        deepseek_base_url=os.environ.get("DEEPSEEK_BASE_URL") or DEFAULT_DEEPSEEK_BASE_URL,
        mcp_url=mcp_url(),
    )
