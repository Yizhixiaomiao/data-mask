from __future__ import annotations

from PySide6.QtWidgets import QLabel, QTextEdit, QVBoxLayout, QWidget

from app.ui.widgets import CardFrame
from app.utils.file_utils import APP_VERSION


class AboutPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(18)
        title = QLabel("关于")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Windows 本地桌面端数据脱敏工具。")
        subtitle.setObjectName("mutedText")
        subtitle.setWordWrap(True)
        card = CardFrame()
        text = QTextEdit()
        text.setReadOnly(True)
        text.setPlainText(
            "\n".join(
                [
                    "应用名称：data-mask",
                    f"版本：v{APP_VERSION}",
                    "类型：Windows 本地桌面端工具",
                    "说明：支持 Excel、Word、PDF、PPT 文件脱敏与文本还原",
                    "安全声明：不上传文件、不调用外部 AI、不启动 Web 服务，所有处理均在本地完成。",
                    "兼容声明：按通用文件格式处理，不区分 Microsoft Office 或 WPS 来源。",
                ]
            )
        )
        card.layout().addWidget(text)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(card)
