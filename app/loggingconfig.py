import logging
from pathlib import Path

PROJECT_MAP = Path(__file__).resolve().parent.parent
LOG_MAP = PROJECT_MAP / "logs"
LOG_MAP.mkdir(exist_ok=True)

logging.basicConfig(
    filename=LOG_MAP / "app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    encoding="utf-8",
    filemode="a"
)

logger = logging.getLogger("cbs_app")
