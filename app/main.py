from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from app.ui.main_window import MainWindow
from app.utils.logger import setup_logger


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("data-mask")
    logger = setup_logger()
    logger.info("启动程序")
    window = MainWindow(logger)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
