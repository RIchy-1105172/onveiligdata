
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


LOG_MAP = Path(__file__).resolve().parent.parent / "logs"
LOG_MAP.mkdir(exist_ok=True)

LOG_BESTAND = LOG_MAP / "app.log"

bestand_handler = RotatingFileHandler(
    LOG_BESTAND,
    maxBytes=5 * 1024 * 1024,
    backupCount=3,
    encoding="utf-8",
)

console_handler = logging.StreamHandler()

logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s - %(levelname)s - "
        "%(name)s - %(message)s"
    ),
    handlers=[
        bestand_handler,
        console_handler,
    ],
    force=True,
)

logger = logging.getLogger("cbs_app")
