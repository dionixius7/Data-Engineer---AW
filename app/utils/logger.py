import logging
import os
from logging.handlers import RotatingFileHandler

import colorama
from colorama import Fore, Style
from app.config.settings import app_config
colorama.init(autoreset=True)


class _ColourFormatter(logging.Formatter):

    COLOURS = {
        logging.DEBUG:    Fore.CYAN,
        logging.INFO:     Fore.GREEN,
        logging.WARNING:  Fore.YELLOW,
        logging.ERROR:    Fore.RED,
        logging.CRITICAL: Fore.RED + Style.BRIGHT,
    }

    def format(self, record: logging.LogRecord) -> str:
        colour = self.COLOURS.get(record.levelno, "")
        message = super().format(record)
        return f"{colour}{message}{Style.RESET_ALL}"


def get_logger(name: str) -> logging.Logger:
    
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    level = getattr(logging, app_config.log_level.upper(), logging.INFO)
    logger.setLevel(level)

    fmt = logging.Formatter(
        "[%(asctime)s] %(levelname)-8s %(name)s – %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(_ColourFormatter(
        "[%(asctime)s] %(levelname)-8s %(name)s – %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    ))
    console_handler.setLevel(level)
    logger.addHandler(console_handler)

    # File handler (plain text, rotating)
    log_file = app_config.log_file
    os.makedirs(os.path.dirname(log_file) if os.path.dirname(log_file) else ".", exist_ok=True)
    file_handler = RotatingFileHandler(
        log_file, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
    )
    file_handler.setFormatter(fmt)
    file_handler.setLevel(level)
    logger.addHandler(file_handler)

    return logger
