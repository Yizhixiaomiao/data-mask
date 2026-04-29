from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QStackedWidget,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from app.core.detector import SensitiveDataDetector
from app.core.file_router import FileRouter
from app.ui.about_page import AboutPage
from app.ui.home_page import HomePage
from app.ui.log_page import LogPage
from app.ui.mask_page import MaskPage
from app.ui.restore_page import RestorePage
from app.ui.rules_page import RulesPage


class MainWindow(QMainWindow):
    MENU_ITEMS = ["首页", "文件脱敏", "文本还原", "规则说明", "操作日志", "关于"]

    def __init__(self, logger) -> None:
        super().__init__()
        self.logger = logger
        self.setWindowTitle("data-mask")
        self.resize(QSize(1360, 860))

        detector = SensitiveDataDetector(Path(__file__).resolve().parent.parent / "config" / "rules.json")
        router = FileRouter(detector)

        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(224)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(18, 18, 18, 18)
        sidebar_layout.setSpacing(8)

        brand = QLabel("data-mask")
        brand.setObjectName("brandTitle")
        brand.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        brand_subtitle = QLabel("Local masking for AI workflows")
        brand_subtitle.setObjectName("brandSubtitle")

        self.menu = QListWidget()
        for text in self.MENU_ITEMS:
            QListWidgetItem(text, self.menu)

        sidebar_layout.addWidget(brand)
        sidebar_layout.addWidget(brand_subtitle)
        sidebar_layout.addWidget(self.menu, 1)

        self.stack = QStackedWidget()
        self.stack.setObjectName("contentStack")
        self.home_page = HomePage()
        self.mask_page = MaskPage(router, logger)
        self.restore_page = RestorePage(logger)
        self.rules_page = RulesPage(detector)
        self.log_page = LogPage()
        self.about_page = AboutPage()

        self.stack.addWidget(self.home_page)
        self.stack.addWidget(self.mask_page)
        self.stack.addWidget(self.restore_page)
        self.stack.addWidget(self.rules_page)
        self.stack.addWidget(self.log_page)
        self.stack.addWidget(self.about_page)
        layout.addWidget(sidebar)
        layout.addWidget(self.stack, 1)
        self.setCentralWidget(container)

        status_bar = QStatusBar()
        status_bar.showMessage("就绪")
        self.setStatusBar(status_bar)

        self.menu.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.menu.currentRowChanged.connect(self._refresh_on_tab_change)
        self.menu.setCurrentRow(0)

        self.home_page.navigate_mask.connect(lambda: self.menu.setCurrentRow(1))
        self.home_page.navigate_restore.connect(lambda: self.menu.setCurrentRow(2))
        self.home_page.navigate_rules.connect(lambda: self.menu.setCurrentRow(3))

        self.setStyleSheet(
            """
            QMainWindow, QWidget {
                background: #0d1117;
                color: #e6edf3;
                font-size: 13px;
            }
            QWidget#sidebar {
                background: #0a0f14;
                border-right: 1px solid #1f2937;
            }
            QLabel#brandTitle {
                font-size: 22px;
                font-weight: 700;
                color: #f0f6fc;
                padding-top: 6px;
            }
            QLabel#brandSubtitle, QLabel#mutedText, QLabel#pathText {
                color: #8b949e;
            }
            QLabel#eyebrow {
                color: #7ee787;
                font-size: 11px;
                font-weight: 700;
                letter-spacing: 1px;
            }
            QLabel#pageTitle {
                font-size: 28px;
                font-weight: 700;
                color: #f0f6fc;
            }
            QLabel#heroText {
                color: #c9d1d9;
                font-size: 15px;
                line-height: 1.5;
            }
            QLabel#metricText {
                color: #7ee787;
                font-weight: 600;
            }
            QStatusBar {
                background: #0a0f14;
                color: #8b949e;
                border-top: 1px solid #1f2937;
            }
            QStackedWidget#contentStack {
                background: #0d1117;
            }
            QFrame#card {
                background: #11161d;
                border: 1px solid #1f2937;
                border-radius: 14px;
            }
            QListWidget {
                background: transparent;
                color: #9da7b3;
                border: none;
                outline: none;
                padding-top: 18px;
            }
            QListWidget::item {
                padding: 12px 14px;
                margin: 2px 0;
                border-radius: 10px;
            }
            QListWidget::item:hover {
                background: #11161d;
                color: #e6edf3;
            }
            QListWidget::item:selected {
                background: #1a2330;
                color: #f0f6fc;
                border: 1px solid #2f81f7;
            }
            QPushButton {
                border-radius: 10px;
                padding: 9px 16px;
                border: 1px solid #30363d;
                background: #161b22;
                color: #e6edf3;
            }
            QPushButton:hover {
                background: #1c2128;
                border-color: #3d444d;
            }
            QPushButton#primaryButton {
                background: #238636;
                border-color: #2ea043;
                color: #ffffff;
            }
            QPushButton#primaryButton:hover {
                background: #2ea043;
            }
            QPushButton#secondaryButton {
                background: #1f6feb;
                border-color: #2f81f7;
                color: #ffffff;
            }
            QPushButton#secondaryButton:hover {
                background: #2f81f7;
            }
            QPushButton#ghostButton {
                background: transparent;
                color: #c9d1d9;
            }
            QLineEdit, QTextEdit, QTableWidget {
                background: #0b1016;
                color: #e6edf3;
                border: 1px solid #30363d;
                border-radius: 10px;
                selection-background-color: #264f78;
                selection-color: #ffffff;
            }
            QLineEdit {
                min-height: 18px;
                padding: 10px 12px;
            }
            QTextEdit {
                padding: 10px 12px;
            }
            QTableWidget {
                gridline-color: #1f2937;
                alternate-background-color: #0f141b;
            }
            QHeaderView::section {
                background: #161b22;
                color: #9fb0c3;
                padding: 8px;
                border: none;
                border-bottom: 1px solid #1f2937;
            }
            QScrollBar:vertical {
                background: #0d1117;
                width: 12px;
                margin: 2px;
            }
            QScrollBar::handle:vertical {
                background: #30363d;
                border-radius: 6px;
                min-height: 28px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical,
            QScrollBar:horizontal, QScrollBar::handle:horizontal,
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal,
            QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {
                background: none;
                border: none;
            }
            """
        )

    def _refresh_on_tab_change(self, index: int) -> None:
        if index == 4:
            self.log_page.refresh()
