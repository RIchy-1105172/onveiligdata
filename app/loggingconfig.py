import logging
from pathlib import Path

PROJECT_MAP = Path(__file__).resolve().parent.parent
LOG_MAP = PROJECT_MAP / "logs"
LOG_MAP.mkdir(exist_ok=True)

logging.basicConfig(
    filename=LOG_MAP / "app.log",
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)

logger = logging.getLogger(__name__)