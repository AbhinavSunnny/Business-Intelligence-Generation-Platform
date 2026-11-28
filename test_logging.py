
import logging

import pytest

from config import logging_config


# ============================================================
# 1. TEST ALL LOGGING LEVELS
# ============================================================

def test_logging_levels(caplog):

    logger = logging.getLogger("bi_platform_test")

    with caplog.at_level(logging.DEBUG, logger="bi_platform_test"):

        logger.debug("Debug message")
        logger.info("Business analysis request received")
        logger.warning("Industry information is missing")
        logger.error("OpenAI API request failed")
        logger.critical("Critical application failure")

    assert "Debug message" in caplog.text
    assert "Business analysis request received" in caplog.text
    assert "Industry information is missing" in caplog.text
    assert "OpenAI API request failed" in caplog.text
    assert "Critical application failure" in caplog.text

    assert len(caplog.records) == 5


# ============================================================
# 2. ISOLATED LOGGING CONFIGURATION
# ============================================================

@pytest.fixture
def isolated_logging(monkeypatch, tmp_path):

    root_logger = logging.getLogger()

    original_handlers = root_logger.handlers[:]
    original_level = root_logger.level

    # Remove existing handlers temporarily.
    for handler in original_handlers:
        root_logger.removeHandler(handler)

    test_log_file = tmp_path / "test_bi_platform.log"

    monkeypatch.setattr(
        logging_config,
        "LOG_FILE",
        test_log_file
    )

    yield test_log_file

    # Close handlers created during the test.
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
        handler.close()

    # Restore original logging configuration.
    for handler in original_handlers:
        root_logger.addHandler(handler)

    root_logger.setLevel(original_level)


# ============================================================
# 3. TEST FILE LOGGING
# ============================================================

def test_file_logging(isolated_logging):

    logging_config.setup_logging()

    logger = logging.getLogger("bi_platform_file_test")

    logger.info("Test message written to log file")

    # Flush handlers so data is written immediately.
    for handler in logging.getLogger().handlers:
        handler.flush()

    assert isolated_logging.exists()

    log_content = isolated_logging.read_text(
        encoding="utf-8"
    )

    assert "Test message written to log file" in log_content

    assert "INFO" in log_content


# ============================================================
# 4. TEST EXCEPTION LOGGING
# ============================================================

def test_exception_logging(caplog):

    logger = logging.getLogger("bi_platform_exception_test")

    with caplog.at_level(
        logging.ERROR,
        logger="bi_platform_exception_test"
    ):

        try:
            raise ValueError("Simulated application failure")

        except ValueError:
            logger.exception("Unexpected application error")

    assert "Unexpected application error" in caplog.text

    assert "Simulated application failure" in caplog.text

    exception_record = caplog.records[-1]

    assert exception_record.exc_info is not None

    assert exception_record.exc_info[0] is ValueError
