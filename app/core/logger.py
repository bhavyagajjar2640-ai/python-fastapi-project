import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

LOG_DIRECTORY = Path("logs")
CST = timezone(timedelta(hours=-6), "CST")


class CSTFormatter(logging.Formatter):
    def formatTime(self, record, datefmt=None):
        dt = datetime.fromtimestamp(record.created, tz=CST)
        if datefmt:
            return dt.strftime(datefmt)
        return dt.isoformat()


class DailyCSTFileHandler(logging.Handler):
    def __init__(self, log_dir: Path):
        super().__init__()
        self.log_dir = log_dir
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.current_date: Optional[str] = None
        self.file_handler: Optional[logging.FileHandler] = None

    def emit(self, record):
        log_date = datetime.fromtimestamp(record.created, tz=CST).strftime("%Y-%m-%d")
        if self.current_date != log_date:
            self._switch_file(log_date)
        if self.file_handler:
            self.file_handler.emit(record)

    def _switch_file(self, log_date: str):
        if self.file_handler:
            self.file_handler.close()
        file_path = self.log_dir / f"app-{log_date}.log"
        is_new = not file_path.exists()
        
        self.file_handler = logging.FileHandler(file_path, mode="a", encoding="utf-8")
        self.file_handler.setFormatter(self.formatter)
        self.current_date = log_date
        
        if is_new:
            # Write a table header for new files
            separator = "+" + "-"*28 + "+" + "-"*10 + "+" + "-"*12 + "+" + "-"*42 + "+" + "-"*60 + "+"
            header = f"| {'Timestamp':<26} | {'Level':<8} | {'Logger':<10} | {'Source':<40} | {'Message':<58} |"
            with open(file_path, "a", encoding="utf-8") as f:
                f.write(separator + "\n")
                f.write(header + "\n")
                f.write(separator + "\n")

    def setFormatter(self, fmt):
        super().setFormatter(fmt)
        if self.file_handler:
            self.file_handler.setFormatter(fmt)

    def close(self):
        if self.file_handler:
            self.file_handler.close()
        super().close()


def setup_logger() -> logging.Logger:
    logger = logging.getLogger("app_logger")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        # Structured table format with fixed widths
        # Format: | Timestamp | Level | Logger | Source | Message |
        formatter = CSTFormatter(
            "| %(asctime)-26s | %(levelname)-8s | %(name)-10s | %(module)s:%(funcName)s:%(lineno)-4d | %(message)-58s |",
            "%Y-%m-%d %H:%M:%S %Z",
        )

        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(formatter)

        file_handler = DailyCSTFileHandler(LOG_DIRECTORY)
        file_handler.setFormatter(formatter)

        logger.addHandler(stream_handler)
        logger.addHandler(file_handler)

    logger.propagate = False
    return logger


logger = setup_logger()
