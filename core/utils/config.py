import os
from pathlib import Path


def load_env(path: str | None = None) -> dict:
    """
    Minimal .env loader (no external deps).
    - Ignores blank lines and comments.
    - Supports KEY=VALUE with optional quotes.
    - Does not overwrite existing environment variables.
    """
    base_dir = Path(__file__).resolve().parents[2]
    env_path = Path(path) if path else base_dir / ".env"

    if not env_path.exists():
        return {}

    loaded = {}
    for raw_line in env_path.read_text().splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if "#" in value:
            value = value.split("#", 1)[0].rstrip()
        value = value.strip('"').strip("'")
        if not key:
            continue
        if key not in os.environ:
            os.environ[key] = value
        loaded[key] = value

    return loaded
