import logging
import json
import os
from datetime import datetime
from logging.handlers import RotatingFileHandler

class TimestampedRotatingFileHandler(RotatingFileHandler):
    """
    Custom rotating handler that renames rotated logs with timestamps.
    Example:
        pdfscan.log → pdfscan_2025-01-15_14-32-10.log
    """

    def doRollover(self):
        if self.stream:
            self.stream.close()
            self.stream = None

        # Build timestamped filename
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        base, ext = os.path.splitext(self.baseFilename)
        rotated_filename = f"{base}_{timestamp}{ext}"

        # Rename current log file
        if os.path.exists(self.baseFilename):
            os.rename(self.baseFilename, rotated_filename)

        # Reopen the log file
        self.mode = "w"
        self.stream = self._open()

def setup_logging(config):
    log_cfg = config["logging"]

    # Ensure log directory exists
    log_dir = os.path.dirname(log_cfg["log_file"])
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir, exist_ok=True)

    root_logger = logging.getLogger()
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    class JsonFormatter(logging.Formatter):
        def format(self, record):
            return json.dumps({
                "timestamp": self.formatTime(record, "%Y-%m-%d %H:%M:%S"),
                "level": record.levelname,
                "message": record.getMessage(),
                "module": record.module,
                "function": record.funcName,
                "line": record.lineno
            })

    handler = TimestampedRotatingFileHandler(
        log_cfg["log_file"],
        maxBytes=log_cfg["max_bytes"],
        backupCount=log_cfg["backup_count"]
    )
    handler.setFormatter(JsonFormatter())

    # Attach ONLY this handler
    root_logger.addHandler(handler)
    root_logger.setLevel(getattr(logging, log_cfg["level"].upper()))

    logging.info("Logging initialized with timestamped rotating JSON logs")
