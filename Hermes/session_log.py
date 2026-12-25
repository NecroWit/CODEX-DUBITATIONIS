"""Local diagnostic logs for the desktop application and live trial."""

from datetime import datetime, timezone
import logging
from pathlib import Path
from uuid import uuid4


def configure_logging() -> Path:
    directory = Path(__file__).with_name("logs")
    directory.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = directory / f"hermes-{stamp}-{uuid4().hex[:8]}.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s | %(message)s",
        handlers=[logging.FileHandler(path, encoding="utf-8"), logging.StreamHandler()],
        force=True,
    )
    logging.getLogger(__name__).info("Session log: %s", path)
    return path
