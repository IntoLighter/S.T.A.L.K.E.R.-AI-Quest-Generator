import logging
import platform
import sys
import time
import types
from collections.abc import Callable
from functools import wraps
from typing import Concatenate

import PySide6
from loguru import logger
from PySide6.QtCore import QMessageLogContext, QtMsgType, qInstallMessageHandler

from app.config.constants.main import constants_config

_QT_LEVELS = {
    QtMsgType.QtDebugMsg: "DEBUG",
    QtMsgType.QtInfoMsg: "INFO",
    QtMsgType.QtWarningMsg: "WARNING",
    QtMsgType.QtCriticalMsg: "ERROR",
    QtMsgType.QtFatalMsg: "CRITICAL",
}


class InterceptHandler(logging.Handler):
    """Redirect stdlib logging records to loguru."""

    def emit(self, record: logging.LogRecord) -> None:
        try:
            level: str | int = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        # Skip stdlib logging frames so loguru reports the original caller
        frame, depth = logging.currentframe(), 0
        while frame is not None and (
            depth == 0 or frame.f_code.co_filename == logging.__file__
        ):
            frame = frame.f_back
            depth += 1

        logger.opt(depth=depth, exception=record.exc_info).log(
            level, record.getMessage()
        )


def _qt_message_handler(
    mode: QtMsgType, context: QMessageLogContext, message: str
) -> None:
    logger.log(_QT_LEVELS.get(mode, "INFO"), "Qt [{}]: {}", context.category, message)


def setup_logging() -> None:
    """
    Configure loguru sinks and route stdlib and Qt logs into them.

    Must be called after QApplication is created and named, because the log
    path depends on QStandardPaths.
    """
    config = constants_config.logging

    logger.remove()

    # sys.stderr is None in a windowed PyInstaller build
    if sys.stderr is not None:
        logger.add(
            sys.stderr,
            level=config.console_level,
            format=config.format,
            backtrace=True,
            diagnose=True,
        )

    logger.add(
        constants_config.paths.log_path,
        level=config.file_level,
        format=config.format,
        rotation=config.rotation,
        retention=config.retention,
        encoding="utf-8",
        backtrace=True,
        # Users attach this file to bug reports, so do not dump local
        # variable values (API keys, prompts) into tracebacks
        diagnose=False,
    )

    logging.basicConfig(
        handlers=[InterceptHandler()], level=config.stdlib_level, force=True
    )
    qInstallMessageHandler(_qt_message_handler)


def log_environment() -> None:
    logger.info(
        "{} {} | Python {} | PySide6 {} | {} {} | frozen={}",
        constants_config.app.name,
        constants_config.app.version,
        platform.python_version(),
        PySide6.__version__,
        platform.system(),
        platform.version(),
        getattr(sys, "frozen", False),
    )


def log_unhandled_exception(
    exc_type: type[BaseException],
    exc_value: BaseException,
    exc_traceback: types.TracebackType | None,
) -> None:
    logger.opt(exception=(exc_type, exc_value, exc_traceback)).critical(
        "Unhandled exception"
    )


def log_execution[T, **P, R](
    func: Callable[Concatenate[T, P], R],
) -> Callable[Concatenate[T, P], R]:
    """Log timing and outcome for an instance method."""
    name = getattr(func, "__name__", type(func).__name__)

    @wraps(func)
    def wrapper(self: T, /, *args: P.args, **kwargs: P.kwargs) -> R:
        label = f"{type(self).__name__}.{name}"
        logger.opt(depth=1).info("{} started", label)
        start = time.perf_counter()

        try:
            result = func(self, *args, **kwargs)
        except Exception:
            # The exception itself is logged by whoever handles it
            elapsed = time.perf_counter() - start
            logger.opt(depth=1).warning("{} failed after {:.2f}s", label, elapsed)
            raise

        elapsed = time.perf_counter() - start
        logger.opt(depth=1).info("{} completed in {:.2f}s", label, elapsed)
        return result

    return wrapper
