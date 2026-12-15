import os
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parents[2]
VERSION = (KIT_ROOT / "VERSION").read_text(encoding="utf-8").strip()

CTX_HOME = Path(os.environ.get("CTX_HOME", Path.home() / ".cursor" / "context-index"))
RULES_DIR = Path(os.environ.get("CTX_RULES", Path.home() / ".cursor" / "rules"))
MAP_PATH = RULES_DIR / "context-map.mdc"