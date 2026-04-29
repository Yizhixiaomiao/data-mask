from __future__ import annotations

from pathlib import Path

from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.core.restore import restore_text
from app.ui.widgets import CardFrame


class RestorePage(QWidget):
    def __init__(self, logger) -> None:
        super().__init__()
        self.logger = logger
        self.mapping_path: str = ""

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(18)

        title = QLabel("文本还原")
        title.setObjectName("pageTitle")
        subtitle = QLabel("载入本地 mapping.json，将 AI 输出中的占位符恢复成真实业务数据。")
        subtitle.setObjectName("mutedText")
        subtitle.setWordWrap(True)

        self.mapping_label = QLabel("未选择 mapping.json")
        self.mapping_label.setObjectName("pathText")
        select_btn = QPushButton("选择 mapping.json")
        select_btn.setObjectName("primaryButton")
        select_btn.clicked.connect(self.select_mapping)

        mapping_card = CardFrame()
        mapping_card.layout().addWidget(select_btn)
        mapping_card.layout().addWidget(self.mapping_label)

        self.input_text = QTextEdit()
        self.input_text.setPlaceholderText("粘贴 AI 输出文本")
        self.output_text = QTextEdit()
        self.output_text.setPlaceholderText("还原结果")

        action_row = QHBoxLayout()
        restore_btn = QPushButton("还原")
        restore_btn.setObjectName("primaryButton")
        restore_btn.clicked.connect(self.restore)
        copy_btn = QPushButton("复制结果")
        copy_btn.setObjectName("secondaryButton")
        copy_btn.clicked.connect(self.copy_result)
        export_btn = QPushButton("导出结果")
        export_btn.setObjectName("ghostButton")
        export_btn.clicked.connect(self.export_result)
        clear_btn = QPushButton("清空")
        clear_btn.setObjectName("ghostButton")
        clear_btn.clicked.connect(self.clear_text)
        action_row.addWidget(restore_btn)
        action_row.addWidget(copy_btn)
        action_row.addWidget(export_btn)
        action_row.addWidget(clear_btn)
        action_row.addStretch(1)

        editor_card = CardFrame()
        editor_card.layout().addWidget(QLabel("AI 输出文本"))
        editor_card.layout().addWidget(self.input_text)
        editor_card.layout().addLayout(action_row)
        editor_card.layout().addWidget(QLabel("还原结果"))
        editor_card.layout().addWidget(self.output_text)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(mapping_card)
        layout.addWidget(editor_card, 1)

    def select_mapping(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "选择 mapping.json", "", "JSON Files (*.json)")
        if not path:
            return
        self.mapping_path = path
        self.mapping_label.setText(path)
        self.logger.info("选择映射表 | %s", Path(path).name)

    def restore(self) -> None:
        if not self.mapping_path:
            QMessageBox.warning(self, "提示", "请先选择 mapping.json。")
            return
        source_text = self.input_text.toPlainText().strip()
        if not source_text:
            QMessageBox.warning(self, "提示", "请输入需要还原的文本。")
            return
        result = restore_text(self.mapping_path, source_text)
        self.output_text.setPlainText(result)
        self.logger.info("执行文本还原 | mapping=%s", Path(self.mapping_path).name)
        QMessageBox.information(self, "安全提示", "还原后的真实结果仅可在企业内部授权环境使用。")

    def copy_result(self) -> None:
        QGuiApplication.clipboard().setText(self.output_text.toPlainText())

    def export_result(self) -> None:
        text = self.output_text.toPlainText()
        if not text.strip():
            QMessageBox.warning(self, "提示", "当前没有可导出的还原结果。")
            return
        path, _ = QFileDialog.getSaveFileName(self, "导出结果", "restore_result.txt", "Text Files (*.txt)")
        if not path:
            return
        Path(path).write_text(text, encoding="utf-8")
        self.logger.info("导出还原结果 | %s", Path(path).name)

    def clear_text(self) -> None:
        self.input_text.clear()
        self.output_text.clear()
