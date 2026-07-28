"""
=========================================================
CEP Logger Engine

Version : 0.0.3
=========================================================
"""

import logging
from pathlib import Path


class CEPLogger:

    def __init__(self):

        self.logger = logging.getLogger("CEP")

        self.logger.setLevel(logging.INFO)

        if self.logger.handlers:
            return

        log_folder = Path("logs")

        log_folder.mkdir(exist_ok=True)

        logfile = log_folder / "cep.log"

        handler = logging.FileHandler(
            logfile,
            encoding="utf-8"
        )

        formatter = logging.Formatter(

            "%(asctime)s | %(levelname)s | %(message)s"

        )

        handler.setFormatter(formatter)

        self.logger.addHandler(handler)

    def info(self, message):

        self.logger.info(message)

    def warning(self, message):

        self.logger.warning(message)

    def error(self, message):

        self.logger.error(message)
