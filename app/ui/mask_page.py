from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.core.file_router import FileRouter
from app.core.mapping import save_mapping
from app.core.models import OutputBundle, ScanResult, SensitiveItem
from app.core.report import save_report
from app.ui.widgets import CardFrame
from app.utils.file_utils import build_output_path, ensure_output_dir
from app.utils.security import mask_for_log


class MaskPage(QWidget):
    HEADERS = ["是否脱敏", "原始值", "脱敏值", "敏感类型", "风险等级", "文件类型", "位置", "字段名", "处理方式"]

    def __init__(self, router: FileRouter, logger) -> None:
        super().__init__()
        self.router = router
        self.logger = logger
        self.file_path: str = ""
        self.output_dir: Path | None = None
        self.scan_result: ScanResult | None = None
        self.processor = None
        self.items: list[SensitiveItem] = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(18)

        title = QLabel("文件脱敏")
        title.setObjectName("pageTitle")
        subtitle = QLabel("本地扫描 Excel、Word、PDF、PPT 文件中的敏感信息，并生成脱敏版、映射表和报告。")
        subtitle.setObjectName("mutedText")
        subtitle.setWordWrap(True)

        info_card = CardFrame()
        info_grid = QGridLayout()
        info_grid.setHorizontalSpacing(16)
        info_grid.setVerticalSpacing(12)
        self.path_edit = QLineEdit()
        self.path_edit.setReadOnly(True)
        self.type_label = QLabel("-")
        self.compatibility_label = QLabel("-")
        self.compatibility_label.setWordWrap(True)
        self.stats_label = QLabel("敏感项统计：0")
        self.stats_label.setObjectName("metricText")
        info_grid.addWidget(QLabel("文件路径"), 0, 0)
        info_grid.addWidget(self.path_edit, 0, 1, 1, 3)
        info_grid.addWidget(QLabel("文件类型"), 1, 0)
        info_grid.addWidget(self.type_label, 1, 1)
        info_grid.addWidget(QLabel("兼容性状态"), 2, 0)
        info_grid.addWidget(self.compatibility_label, 2, 1, 1, 3)
        info_grid.addWidget(self.stats_label, 3, 0, 1, 4)
        info_card.layout().addLayout(info_grid)

        toolbar_card = CardFrame()
        button_row = QHBoxLayout()
        button_row.setSpacing(10)
        select_btn = QPushButton("选择文件")
        select_btn.setObjectName("primaryButton")
        select_btn.clicked.connect(self.select_file)
        select_output_btn = QPushButton("选择输出目录")
        select_output_btn.setObjectName("ghostButton")
        select_output_btn.clicked.connect(self.select_output_dir)
        scan_btn = QPushButton("开始扫描")
        scan_btn.setObjectName("secondaryButton")
        scan_btn.clicked.connect(self.scan_file)
        generate_btn = QPushButton("生成脱敏文件")
        generate_btn.setObjectName("primaryButton")
        generate_btn.clicked.connect(self.generate_outputs)
        open_btn = QPushButton("打开输出目录")
        open_btn.setObjectName("ghostButton")
        open_btn.clicked.connect(self.open_output_dir)
        button_row.addWidget(select_btn)
        button_row.addWidget(select_output_btn)
        button_row.addWidget(scan_btn)
        button_row.addWidget(generate_btn)
        button_row.addWidget(open_btn)
        button_row.addStretch(1)

        action_row = QHBoxLayout()
        action_row.setSpacing(10)
        select_all_btn = QPushButton("全选")
        select_all_btn.setObjectName("ghostButton")
        select_all_btn.clicked.connect(lambda: self.toggle_all(True))
        unselect_all_btn = QPushButton("取消全选")
        unselect_all_btn.setObjectName("ghostButton")
        unselect_all_btn.clicked.connect(lambda: self.toggle_all(False))
        delete_btn = QPushButton("删除误识别项")
        delete_btn.setObjectName("ghostButton")
        delete_btn.clicked.connect(self.delete_selected_rows)
        action_row.addWidget(select_all_btn)
        action_row.addWidget(unselect_all_btn)
        action_row.addWidget(delete_btn)
        action_row.addStretch(1)
        toolbar_card.layout().addLayout(button_row)
        toolbar_card.layout().addLayout(action_row)

        table_card = CardFrame()
        self.table = QTableWidget(0, len(self.HEADERS))
        self.table.setHorizontalHeaderLabels(self.HEADERS)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setFrameShape(QFrame.Shape.NoFrame)
        table_card.layout().addWidget(self.table)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(info_card)
        layout.addWidget(toolbar_card)
        layout.addWidget(table_card, 1)

    def select_file(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "选择待脱敏文件",
            "",
            "Supported Files (*.xlsx *.xls *.csv *.docx *.doc *.pdf *.pptx *.ppt)",
        )
        if not path:
            return
        self.file_path = path
        suffix, display_type = self.router.detect_type(path)
        self.path_edit.setText(path)
        self.type_label.setText(display_type if display_type != "未知" else suffix or "-")
        self.compatibility_label.setText(self.router.compatibility(path))
        self.output_dir = ensure_output_dir(Path(path))
        self.logger.info("选择文件 | name=%s | type=%s", Path(path).name, suffix.lstrip("."))

    def select_output_dir(self) -> None:
        directory = QFileDialog.getExistingDirectory(self, "选择输出目录")
        if directory:
            self.output_dir = Path(directory)

    def scan_file(self) -> None:
        if not self.file_path:
            QMessageBox.warning(self, "提示", "请先选择本地文件。")
            return
        try:
            self.processor = self.router.processor_for(self.file_path)
            self.scan_result = self.processor.scan(self.file_path)
            self.items = list(self.scan_result.items)
            self._render_items()
            self._update_stats()
            message = "\n".join(self.scan_result.warnings) if self.scan_result.warnings else "扫描完成。"
            QMessageBox.information(self, "扫描结果", message)
            self.logger.info("扫描完成 | file=%s | total=%s", Path(self.file_path).name, len(self.items))
        except Exception as exc:
            self.logger.error("扫描失败 | file=%s | error=%s", Path(self.file_path).name, exc)
            QMessageBox.critical(self, "扫描失败", str(exc))

    def generate_outputs(self) -> None:
        if not self.file_path or not self.scan_result or not self.processor:
            QMessageBox.warning(self, "提示", "请先完成扫描。")
            return
        self._pull_table_values()
        output_dir = ensure_output_dir(Path(self.file_path), str(self.output_dir) if self.output_dir else None)
        source = Path(self.file_path)
        masked_path = build_output_path(source, output_dir, "_masked")
        mapping_path = build_output_path(source, output_dir, "_mapping", ".json")
        report_path = build_output_path(source, output_dir, "_report", ".txt")
        try:
            masked_file = self.processor.export_masked(self.file_path, str(masked_path), self.items)
            save_mapping(mapping_path, source.name, source.suffix.lstrip("."), self.items)
            self.scan_result.items = self.items
            save_report(report_path, self.scan_result)
            bundle = OutputBundle(output_dir, masked_file, mapping_path, report_path)
            self.logger.info(
                "生成脱敏文件 | file=%s | masked=%s | output=%s",
                source.name,
                bundle.masked_file.name if bundle.masked_file else "none",
                str(bundle.output_dir),
            )
            QMessageBox.information(
                self,
                "完成",
                f"已生成输出文件：\n{bundle.masked_file.name if bundle.masked_file else ''}\n{bundle.mapping_file.name}\n{bundle.report_file.name}",
            )
        except Exception as exc:
            self.logger.error("生成脱敏文件失败 | file=%s | error=%s", source.name, exc)
            QMessageBox.critical(self, "生成失败", str(exc))

    def open_output_dir(self) -> None:
        if not self.output_dir:
            QMessageBox.warning(self, "提示", "当前没有可打开的输出目录。")
            return
        os.startfile(str(self.output_dir))

    def toggle_all(self, checked: bool) -> None:
        for row in range(self.table.rowCount()):
            widget = self.table.cellWidget(row, 0)
            if isinstance(widget, QCheckBox):
                widget.setChecked(checked)

    def delete_selected_rows(self) -> None:
        selected = sorted({index.row() for index in self.table.selectedIndexes()}, reverse=True)
        for row in selected:
            self.table.removeRow(row)
        self._pull_table_values()
        self._update_stats()

    def _render_items(self) -> None:
        self.table.setRowCount(0)
        for item in self.items:
            row = self.table.rowCount()
            self.table.insertRow(row)
            check = QCheckBox()
            check.setChecked(item.enabled)
            check.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            self.table.setCellWidget(row, 0, check)
            self.table.setItem(row, 1, QTableWidgetItem(item.original_value))
            self.table.setItem(row, 2, QTableWidgetItem(item.masked_value))
            self.table.setItem(row, 3, QTableWidgetItem(item.sensitive_type))
            self.table.setItem(row, 4, QTableWidgetItem(item.risk_level))
            self.table.setItem(row, 5, QTableWidgetItem(item.file_type))
            self.table.setItem(row, 6, QTableWidgetItem(item.location))
            self.table.setItem(row, 7, QTableWidgetItem(item.field_name))
            self.table.setItem(row, 8, QTableWidgetItem("占位符"))

    def _pull_table_values(self) -> None:
        items: list[SensitiveItem] = []
        for row in range(self.table.rowCount()):
            enabled_widget = self.table.cellWidget(row, 0)
            original = self.table.item(row, 1).text()
            masked = self.table.item(row, 2).text()
            sensitive_type = self.table.item(row, 3).text()
            risk_level = self.table.item(row, 4).text()
            file_type = self.table.item(row, 5).text()
            location = self.table.item(row, 6).text()
            field_name = self.table.item(row, 7).text()
            method = self.table.item(row, 8).text()
            items.append(
                SensitiveItem(
                    enabled=enabled_widget.isChecked() if isinstance(enabled_widget, QCheckBox) else True,
                    original_value=original,
                    masked_value=masked,
                    sensitive_type=sensitive_type,
                    risk_level=risk_level,
                    file_type=file_type,
                    location=location,
                    field_name=field_name,
                    method=method,
                )
            )
        self.items = items

    def _update_stats(self) -> None:
        self._pull_table_values()
        total = len(self.items)
        enabled = sum(1 for item in self.items if item.enabled)
        masked_preview = "、".join(mask_for_log(item.original_value) for item in self.items[:3]) if self.items else "-"
        self.stats_label.setText(f"敏感项统计：总数 {total}，已勾选 {enabled}，示例 {masked_preview}")
