from __future__ import annotations

from PySide6.QtWidgets import QLabel, QPushButton, QTextEdit, QVBoxLayout, QWidget

from app.ui.widgets import CardFrame
from app.utils.logger import read_log_text


class LogPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(18)
        title = QLabel("操作日志")
        title.setObjectName("pageTitle")
        subtitle = QLabel("仅展示本地日志，不记录完整敏感数据。")
        subtitle.setObjectName("mutedText")
        subtitle.setWordWrap(True)
        card = CardFrame()
        self.text = QTextEdit()
        self.text.setReadOnly(True)
        refresh_btn = QPushButton("刷新日志")
        refresh_btn.setObjectName("secondaryButton")
        refresh_btn.clicked.connect(self.refresh)
        card.layout().addWidget(refresh_btn)
        card.layout().addWidget(self.text)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(card)
        self.refresh()

    def refresh(self) -> None:
        self.text.setPlainText(read_log_text())
