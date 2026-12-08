"""Move with Claude: painting. Claude Code paints on a browser canvas through this package."""

from pathlib import Path

APP = Path(__file__).resolve().parent.parent
OUT = APP / "out"
WEB = Path(__file__).resolve().parent / "web"
DEFAULT_PORT = 8770
