"""
Logging Configuration
"""

import logging
from pathlib import Path

from config.config import LOG_DIR

LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(

    filename=LOG_DIR / "pipeline.log",

    level=logging.INFO,

    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)