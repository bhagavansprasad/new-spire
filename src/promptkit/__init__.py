"""promptkit — prompt → DeepSeek → LangGraph → FastMCP → Fusion REST → answer.

Public surface:

    from promptkit.config import load_config
    from promptkit.catalog import Catalog
    from promptkit.fusion import FusionClient
    from promptkit.graph import build_graph

Everything is driven by `data/catalogue.json` (compiled from the Oracle REST
documentation) — no Fusion module, resource or field name is hard-coded.
"""

__version__ = "0.1.0"
