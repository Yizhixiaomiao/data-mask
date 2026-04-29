from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.core.literal_source_extractor import LiteralSourceExtractor
from app.ui.widgets import CardFrame


class RulesPage(QWidget):
    CUSTOM_HEADERS = ["启用", "规则名称", "正则表达式", "风险等级", "脱敏标签"]
    SOURCE_HEADERS = ["启用", "分组", "识别类型", "来源文件", "词条数量", "风险等级", "脱敏标签"]

    def __init__(self, detector) -> None:
        super().__init__()
        self.detector = detector
        self.extractor = LiteralSourceExtractor()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(18)

        title = QLabel("规则说明")
        title.setObjectName("pageTitle")
        subtitle = QLabel("默认规则用于常见业务场景。你可以手写正则规则，也可以直接导入 Excel、Word 等本地词表文件。")
        subtitle.setObjectName("mutedText")
        subtitle.setWordWrap(True)

        summary_card = CardFrame()
        self.content = QTextEdit()
        self.content.setReadOnly(True)
        summary_card.layout().addWidget(self.content)

        custom_card = CardFrame()
        custom_card.layout().addWidget(QLabel("自定义正则规则"))

        custom_actions = QHBoxLayout()
        add_btn = QPushButton("新增规则")
        add_btn.setObjectName("primaryButton")
        add_btn.clicked.connect(self.add_rule)
        delete_btn = QPushButton("删除选中")
        delete_btn.setObjectName("ghostButton")
        delete_btn.clicked.connect(self.delete_selected_rows)
        save_btn = QPushButton("保存规则")
        save_btn.setObjectName("secondaryButton")
        save_btn.clicked.connect(self.save_rules)
        reload_btn = QPushButton("重新加载")
        reload_btn.setObjectName("ghostButton")
        reload_btn.clicked.connect(self.reload_page)
        custom_actions.addWidget(add_btn)
        custom_actions.addWidget(delete_btn)
        custom_actions.addWidget(save_btn)
        custom_actions.addWidget(reload_btn)
        custom_actions.addStretch(1)

        self.custom_table = QTableWidget(0, len(self.CUSTOM_HEADERS))
        self.custom_table.setHorizontalHeaderLabels(self.CUSTOM_HEADERS)
        self.custom_table.horizontalHeader().setStretchLastSection(True)
        self.custom_table.verticalHeader().setVisible(False)
        self.custom_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.custom_table.setAlternatingRowColors(True)

        custom_tip = QLabel("建议自定义正则尽量写成有边界的模式，避免把标题序号、章节号、普通数字误识别为敏感项。")
        custom_tip.setObjectName("mutedText")
        custom_tip.setWordWrap(True)

        custom_card.layout().addLayout(custom_actions)
        custom_card.layout().addWidget(self.custom_table)
        custom_card.layout().addWidget(custom_tip)

        source_card = CardFrame()
        source_card.layout().addWidget(QLabel("外部词表脱敏"))

        source_actions = QHBoxLayout()
        import_btn = QPushButton("导入词表文件")
        import_btn.setObjectName("primaryButton")
        import_btn.clicked.connect(self.import_literal_source)
        delete_source_btn = QPushButton("删除选中词表")
        delete_source_btn.setObjectName("ghostButton")
        delete_source_btn.clicked.connect(self.delete_selected_sources)
        self.group_filter = QComboBox()
        self.group_filter.currentIndexChanged.connect(self.apply_group_filter)
        enable_group_btn = QPushButton("启用当前分组")
        enable_group_btn.setObjectName("ghostButton")
        enable_group_btn.clicked.connect(lambda: self.set_group_enabled(True))
        disable_group_btn = QPushButton("停用当前分组")
        disable_group_btn.setObjectName("ghostButton")
        disable_group_btn.clicked.connect(lambda: self.set_group_enabled(False))
        rename_group_btn = QPushButton("重命名分组")
        rename_group_btn.setObjectName("ghostButton")
        rename_group_btn.clicked.connect(self.rename_current_group)
        delete_group_btn = QPushButton("删除当前分组")
        delete_group_btn.setObjectName("ghostButton")
        delete_group_btn.clicked.connect(self.delete_current_group)
        source_actions.addWidget(import_btn)
        source_actions.addWidget(delete_source_btn)
        source_actions.addWidget(QLabel("分组"))
        source_actions.addWidget(self.group_filter)
        source_actions.addWidget(enable_group_btn)
        source_actions.addWidget(disable_group_btn)
        source_actions.addWidget(rename_group_btn)
        source_actions.addWidget(delete_group_btn)
        source_actions.addStretch(1)

        self.source_table = QTableWidget(0, len(self.SOURCE_HEADERS))
        self.source_table.setHorizontalHeaderLabels(self.SOURCE_HEADERS)
        self.source_table.horizontalHeader().setStretchLastSection(True)
        self.source_table.verticalHeader().setVisible(False)
        self.source_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.source_table.setAlternatingRowColors(True)

        source_tip = QLabel("将 Excel、Word、CSV、TXT、PDF、PPTX 中的文本导入为本地词表后，只要扫描文件中出现这些词条，就会直接按设定类型脱敏。分组后可以批量启用或停用。")
        source_tip.setObjectName("mutedText")
        source_tip.setWordWrap(True)

        source_card.layout().addLayout(source_actions)
        source_card.layout().addWidget(self.source_table)
        source_card.layout().addWidget(source_tip)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(summary_card)
        layout.addWidget(custom_card, 1)
        layout.addWidget(source_card, 1)

        self.reload_page()

    def reload_page(self) -> None:
        self.detector.reload_rules()
        self.content.setPlainText(self._build_text())
        self._load_custom_table()
        self._load_source_table()

    def add_rule(self) -> None:
        row = self.custom_table.rowCount()
        self.custom_table.insertRow(row)
        enabled = QCheckBox()
        enabled.setChecked(True)
        enabled.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.custom_table.setCellWidget(row, 0, enabled)
        self.custom_table.setItem(row, 1, QTableWidgetItem("自定义类型"))
        self.custom_table.setItem(row, 2, QTableWidgetItem(""))
        self.custom_table.setItem(row, 3, QTableWidgetItem("中"))
        self.custom_table.setItem(row, 4, QTableWidgetItem("自定义"))

    def delete_selected_rows(self) -> None:
        selected = sorted({index.row() for index in self.custom_table.selectedIndexes()}, reverse=True)
        for row in selected:
            self.custom_table.removeRow(row)

    def delete_selected_sources(self) -> None:
        selected = sorted({index.row() for index in self.source_table.selectedIndexes()}, reverse=True)
        for row in selected:
            self.source_table.removeRow(row)
        self._refresh_group_filter()
        self.apply_group_filter()

    def import_literal_source(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "导入词表文件",
            "",
            "Supported Files (*.xlsx *.xls *.csv *.docx *.txt *.pdf *.pptx)",
        )
        if not path:
            return

        current_group = self.current_group_name(default="默认分组")
        group_name, ok = QInputDialog.getText(self, "词表分组", "请输入分组名称：", text=current_group)
        if not ok or not group_name.strip():
            return
        default_name = Path(path).stem or "外部词表"
        rule_name, ok = QInputDialog.getText(self, "识别类型", "请输入这份词表对应的识别类型：", text=default_name)
        if not ok or not rule_name.strip():
            return
        label, ok = QInputDialog.getText(self, "脱敏标签", "请输入脱敏标签：", text=rule_name.strip())
        if not ok or not label.strip():
            return
        risk_level, ok = QInputDialog.getItem(self, "风险等级", "请选择风险等级：", ["中", "高", "低"], 0, False)
        if not ok:
            return

        try:
            terms = self.extractor.extract_terms(path)
        except Exception as exc:
            QMessageBox.critical(self, "导入失败", str(exc))
            return

        if not terms:
            QMessageBox.warning(self, "提示", "未从该文件中提取到可用词条。")
            return

        row = self.source_table.rowCount()
        self.source_table.insertRow(row)
        enabled = QCheckBox()
        enabled.setChecked(True)
        enabled.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        enabled.setProperty("terms", terms)
        self.source_table.setCellWidget(row, 0, enabled)
        self.source_table.setItem(row, 1, QTableWidgetItem(group_name.strip()))
        self.source_table.setItem(row, 2, QTableWidgetItem(rule_name.strip()))
        self.source_table.setItem(row, 3, QTableWidgetItem(path))
        self.source_table.setItem(row, 4, QTableWidgetItem(str(len(terms))))
        self.source_table.setItem(row, 5, QTableWidgetItem(risk_level))
        self.source_table.setItem(row, 6, QTableWidgetItem(label.strip()))
        self._refresh_group_filter(group_name.strip())
        self.apply_group_filter()

    def set_group_enabled(self, enabled: bool) -> None:
        group_name = self.current_group_name()
        if not group_name or group_name == "全部分组":
            QMessageBox.warning(self, "提示", "请先选择一个具体分组。")
            return
        for row in range(self.source_table.rowCount()):
            if self._row_group_name(row) != group_name:
                continue
            widget = self.source_table.cellWidget(row, 0)
            if isinstance(widget, QCheckBox):
                widget.setChecked(enabled)

    def rename_current_group(self) -> None:
        group_name = self.current_group_name()
        if not group_name or group_name == "全部分组":
            QMessageBox.warning(self, "提示", "请先选择一个具体分组。")
            return
        new_name, ok = QInputDialog.getText(self, "重命名分组", "请输入新的分组名称：", text=group_name)
        if not ok or not new_name.strip():
            return
        for row in range(self.source_table.rowCount()):
            if self._row_group_name(row) == group_name:
                self.source_table.item(row, 1).setText(new_name.strip())
        self._refresh_group_filter(new_name.strip())
        self.apply_group_filter()

    def delete_current_group(self) -> None:
        group_name = self.current_group_name()
        if not group_name or group_name == "全部分组":
            QMessageBox.warning(self, "提示", "请先选择一个具体分组。")
            return
        rows = [row for row in range(self.source_table.rowCount()) if self._row_group_name(row) == group_name]
        for row in reversed(rows):
            self.source_table.removeRow(row)
        self._refresh_group_filter()
        self.apply_group_filter()

    def apply_group_filter(self) -> None:
        selected_group = self.current_group_name(default="全部分组")
        for row in range(self.source_table.rowCount()):
            should_hide = selected_group != "全部分组" and self._row_group_name(row) != selected_group
            self.source_table.setRowHidden(row, should_hide)

    def save_rules(self) -> None:
        custom_rules: list[dict] = []
        for row in range(self.custom_table.rowCount()):
            enabled_widget = self.custom_table.cellWidget(row, 0)
            name_item = self.custom_table.item(row, 1)
            pattern_item = self.custom_table.item(row, 2)
            risk_item = self.custom_table.item(row, 3)
            label_item = self.custom_table.item(row, 4)

            name = name_item.text().strip() if name_item else ""
            pattern = pattern_item.text().strip() if pattern_item else ""
            risk_level = risk_item.text().strip() if risk_item else "中"
            mask_label = label_item.text().strip() if label_item else name

            if not name and not pattern:
                continue
            if not name or not pattern:
                QMessageBox.warning(self, "提示", "自定义规则的规则名称和正则表达式不能为空。")
                return
            if risk_level not in {"高", "中", "低"}:
                QMessageBox.warning(self, "提示", "风险等级只支持：高、中、低。")
                return
            custom_rules.append(
                {
                    "enabled": enabled_widget.isChecked() if isinstance(enabled_widget, QCheckBox) else True,
                    "name": name,
                    "pattern": pattern,
                    "risk_level": risk_level,
                    "mask_label": mask_label or name,
                }
            )

        literal_sources = self._collect_literal_sources()
        if literal_sources is None:
            return

        self.detector.rules_manager.save_custom_rules(custom_rules, literal_sources)
        self.detector.reload_rules()
        self.content.setPlainText(self._build_text())
        QMessageBox.information(self, "完成", "本地规则和外部词表已保存，后续扫描将按新规则生效。")

    def _load_custom_table(self) -> None:
        self.custom_table.setRowCount(0)
        for rule in self.detector.custom_rules:
            row = self.custom_table.rowCount()
            self.custom_table.insertRow(row)
            enabled = QCheckBox()
            enabled.setChecked(rule.get("enabled", True))
            enabled.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            self.custom_table.setCellWidget(row, 0, enabled)
            self.custom_table.setItem(row, 1, QTableWidgetItem(str(rule.get("name", ""))))
            self.custom_table.setItem(row, 2, QTableWidgetItem(str(rule.get("pattern", ""))))
            self.custom_table.setItem(row, 3, QTableWidgetItem(str(rule.get("risk_level", "中"))))
            self.custom_table.setItem(row, 4, QTableWidgetItem(str(rule.get("mask_label", rule.get("name", "")))))

    def _load_source_table(self) -> None:
        self.source_table.setRowCount(0)
        for source in self.detector.literal_sources:
            row = self.source_table.rowCount()
            self.source_table.insertRow(row)
            enabled = QCheckBox()
            enabled.setChecked(source.get("enabled", True))
            enabled.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            enabled.setProperty("terms", list(source.get("terms", [])))
            self.source_table.setCellWidget(row, 0, enabled)
            self.source_table.setItem(row, 1, QTableWidgetItem(str(source.get("group_name", "默认分组"))))
            self.source_table.setItem(row, 2, QTableWidgetItem(str(source.get("name", "外部词表"))))
            self.source_table.setItem(row, 3, QTableWidgetItem(str(source.get("source_path", source.get("source_name", "")))))
            self.source_table.setItem(row, 4, QTableWidgetItem(str(len(source.get("terms", [])))))
            self.source_table.setItem(row, 5, QTableWidgetItem(str(source.get("risk_level", "中"))))
            self.source_table.setItem(row, 6, QTableWidgetItem(str(source.get("mask_label", source.get("name", "")))))
        self._refresh_group_filter()
        self.apply_group_filter()

    def _collect_literal_sources(self) -> list[dict] | None:
        sources: list[dict] = []
        for row in range(self.source_table.rowCount()):
            enabled_widget = self.source_table.cellWidget(row, 0)
            group_item = self.source_table.item(row, 1)
            name_item = self.source_table.item(row, 2)
            source_item = self.source_table.item(row, 3)
            risk_item = self.source_table.item(row, 5)
            label_item = self.source_table.item(row, 6)

            group_name = group_item.text().strip() if group_item else "默认分组"
            name = name_item.text().strip() if name_item else ""
            source_path = source_item.text().strip() if source_item else ""
            risk_level = risk_item.text().strip() if risk_item else "中"
            mask_label = label_item.text().strip() if label_item else name
            terms = enabled_widget.property("terms") if isinstance(enabled_widget, QCheckBox) else []

            if not name or not source_path or not terms:
                continue
            if risk_level not in {"高", "中", "低"}:
                QMessageBox.warning(self, "提示", "词表风险等级只支持：高、中、低。")
                return None
            sources.append(
                {
                    "enabled": enabled_widget.isChecked() if isinstance(enabled_widget, QCheckBox) else True,
                    "group_name": group_name or "默认分组",
                    "name": name,
                    "source_name": Path(source_path).name,
                    "source_path": source_path,
                    "risk_level": risk_level,
                    "mask_label": mask_label or name,
                    "terms": list(terms),
                }
            )
        return sources

    def _refresh_group_filter(self, preferred: str | None = None) -> None:
        current = preferred or self.current_group_name(default="全部分组")
        groups = ["全部分组"]
        groups.extend(sorted({self._row_group_name(row) for row in range(self.source_table.rowCount()) if self._row_group_name(row)}))
        self.group_filter.blockSignals(True)
        self.group_filter.clear()
        self.group_filter.addItems(groups)
        index = self.group_filter.findText(current)
        self.group_filter.setCurrentIndex(index if index >= 0 else 0)
        self.group_filter.blockSignals(False)

    def _row_group_name(self, row: int) -> str:
        item = self.source_table.item(row, 1)
        return item.text().strip() if item else "默认分组"

    def current_group_name(self, default: str | None = None) -> str | None:
        text = self.group_filter.currentText().strip()
        if text:
            return text
        return default

    def _build_text(self) -> str:
        rules = self.detector.rules
        custom_rules = self.detector.custom_rules
        literal_sources = self.detector.literal_sources
        total_terms = sum(len(source.get("terms", [])) for source in literal_sources)
        group_count = len({str(source.get("group_name", "默认分组")).strip() or "默认分组" for source in literal_sources})
        lines = [
            "默认识别规则",
            "",
            "支持的敏感类型：",
            *[f"- {key}" for key in rules["risk_levels"].keys()],
            "",
            "默认脱敏规则：",
            *[f"- {k} -> [{v}001]" for k, v in rules["mask_labels"].items()],
            "",
            "识别优化说明：",
            "- 金额规则已收紧，不再把普通序号和裸数字默认识别为金额。",
            "- 合同/订单/工单/设备编号规则要求更明确的前缀与足够长的数字段。",
            "- 章节号、标题序号、低信息量文本会被优先排除。",
            "",
            "文件支持情况：",
            "- 强支持：xlsx、csv、docx、pdf（文本型）、pptx",
            "- 兼容提示：xls、doc、ppt 建议另存为新版格式后处理",
            "",
            "本地规则说明：",
            f"- 当前自定义正则数量：{len(custom_rules)}",
            f"- 当前外部词表数量：{len(literal_sources)}，分组数量：{group_count}，词条总数：{total_terms}",
            "- 保存位置：当前运行目录下的 config/custom_rules.json",
            "- 外部词表支持分组管理，可按分组批量启用、停用、重命名和删除。",
        ]
        return "\n".join(lines)
