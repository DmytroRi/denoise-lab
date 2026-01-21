"""
╔════════════════════════════════════════════════════════════════════╗
║                       Denoise Laboratory                           ║
║                                                                    ║
║                 Entry point of the application                     ║
║                                                                    ║
║  Version :                                                         ║
║  License : MIT License                                             ║
║  Author  : Dmytro Riabchuk, Arne Abel                              ║
║  Email   : riabchuk.dmytro@gmail.com                               ║
║                                                                    ║
║  Copyright (C) 2025 Dmytro Riabchuk                                ║
║  Licensed under MIT License; see ../LICENSE.txt for details.       ║
╚════════════════════════════════════════════════════════════════════╝
"""

import logging
import sys
from pathlib import Path

# To Do: find a solid solution
if __package__ is None or __package__ == "":  # pragma: no cover - runtime import fix
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from denoise_lab.gui import MainWindow, QApplication

logger = logging.getLogger(__name__)


def main():
    """Main entry point of the application."""

    logger.info("Launching GUI")
    try:
        app = QApplication([])
        main_window = MainWindow()
        main_window.show_window()
        main_window.center_screen()
        logger.info("Entering Qt event loop")
        app.exec()
        logger.info("Application shutdown")
    except Exception:
        logger.exception("Fatal error while running the application")


if __name__ == "__main__":
    logger.info("Starting Application")
    main()
