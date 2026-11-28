
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


# ============================================================
# 1. LOG DIRECTORY
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[1]

LOG_DIR = BASE_DIR / "logs"

LOG_FILE = LOG_DIR / "bi_platform.log"


# ============================================================
# 2. LOG FORMAT
# ============================================================

LOG_FORMAT = (
    "%(asctime)s - "
    "%(name)s - "
    "%(levelname)s - "
    "%(message)s"
)


# ============================================================
# 3. LOGGING CONFIGURATION
# ============================================================

def setup_logging():

    logger = logging.getLogger()

    logger.setLevel(logging.INFO)

    LOG_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    formatter = logging.Formatter(LOG_FORMAT)

    # --------------------------------------------------------
    # CONSOLE HANDLER
    # --------------------------------------------------------

    has_console_handler = any(
        getattr(handler, "_bi_platform_handler_type", None)
        == "console"
        for handler in logger.handlers
    )

    if not has_console_handler:

        console_handler = logging.StreamHandler()

        console_handler.setLevel(logging.INFO)

        console_handler.setFormatter(formatter)

        console_handler._bi_platform_handler_type = "console"

        logger.addHandler(console_handler)

    # --------------------------------------------------------
    # ROTATING FILE HANDLER
    # --------------------------------------------------------

    has_file_handler = any(
        getattr(handler, "_bi_platform_handler_type", None)
        == "file"
        for handler in logger.handlers
    )

    if not has_file_handler:

        file_handler = RotatingFileHandler(
            LOG_FILE,
            maxBytes=5 * 1024 * 1024,
            backupCount=3,
            encoding="utf-8"
        )

        file_handler.setLevel(logging.INFO)

        file_handler.setFormatter(formatter)

        file_handler._bi_platform_handler_type = "file"

        logger.addHandler(file_handler)
