from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.ui.widgets import CardFrame


class RulesPage(QWidget):
    CUSTOM_HEADERS = ["启用", "规则名称", "正则表达式", "风险等级", "脱敏标签"]

    def __init__(self, detector) -> None:
        super().__init__()
        self.detector = detector

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(18)

        title = QLabel("规则说明")
        title.setObjectName("pageTitle")
        subtitle = QLabel("默认规则用于常见业务场景。你可以在下面新增或修改自定义正则规则。")
        subtitle.setObjectName("mutedText")
        subtitle.setWordWrap(True)

        summary_card = CardFrame()
        self.content = QTextEdit()
        self.content.setReadOnly(True)
        summary_card.layout().addWidget(self.content)

        custom_card = CardFrame()
        custom_card.layout().addWidget(QLabel("自定义规则"))

        action_row = QHBoxLayout()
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
        action_row.addWidget(add_btn)
        action_row.addWidget(delete_btn)
        action_row.addWidget(save_btn)
        action_row.addWidget(reload_btn)
        action_row.addStretch(1)

        self.custom_table = QTableWidget(0, len(self.CUSTOM_HEADERS))
        self.custom_table.setHorizontalHeaderLabels(self.CUSTOM_HEADERS)
        self.custom_table.horizontalHeader().setStretchLastSection(True)
        self.custom_table.verticalHeader().setVisible(False)
        self.custom_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.custom_table.setAlternatingRowColors(True)

        tip = QLabel("建议自定义规则尽量写成有边界的正则，避免把标题序号、章节号、普通数字误识别为敏感项。")
        tip.setObjectName("mutedText")
        tip.setWordWrap(True)

        custom_card.layout().addLayout(action_row)
        custom_card.layout().addWidget(self.custom_table)
        custom_card.layout().addWidget(tip)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(summary_card)
        layout.addWidget(custom_card, 1)

        self.reload_page()

    def reload_page(self) -> None:
        self.detector.reload_rules()
        self.content.setPlainText(self._build_text())
        self._load_custom_table()

    def add_rule(self) -> None:
        row = self.custom_table.rowCount()
        self.custom_table.insertRow(row)
        enabled = QCheckBox()
        enabled.setChecked(True)
        enabled.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.custom_table.setCellWidget(row, 0, enabled)
        self.custom_table.setItem(row, 1, QTableWidgetItem("自定义类型"))
        self.custom_table.setItem(row, 2, QTableWidgetItem(r""))
        self.custom_table.setItem(row, 3, QTableWidgetItem("中"))
        self.custom_table.setItem(row, 4, QTableWidgetItem("自定义"))

    def delete_selected_rows(self) -> None:
        selected = sorted({index.row() for index in self.custom_table.selectedIndexes()}, reverse=True)
        for row in selected:
            self.custom_table.removeRow(row)

    def save_rules(self) -> None:
        payload: list[dict] = []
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
            payload.append(
                {
                    "enabled": enabled_widget.isChecked() if isinstance(enabled_widget, QCheckBox) else True,
                    "name": name,
                    "pattern": pattern,
                    "risk_level": risk_level,
                    "mask_label": mask_label or name,
                }
            )

        self.detector.rules_manager.save_custom_rules(payload)
        self.detector.reload_rules()
        self.content.setPlainText(self._build_text())
        QMessageBox.information(self, "完成", "自定义规则已保存，后续扫描将按新规则生效。")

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

    def _build_text(self) -> str:
        rules = self.detector.rules
        custom_rules = self.detector.custom_rules
        lines = [
            "默认识别规则",
            "",
            "支持的敏感类型：",
            *[f"- {key}" for key in rules["risk_levels"].keys()],
            "",
            "默认脱敏规则：",
            *[f"- {k} -> [{v}001]" for k, v in rules["mask_labels"].items()],
            "",
            "本次优化说明：",
            "- 金额规则已收紧，不再把普通序号和裸数字默认识别为金额。",
            "- 合同/订单/工单/设备编号规则要求更明确的前缀与足够长的数字段。",
            "- 章节号、标题序号、低信息量文本会被优先排除。",
            "",
            "文件支持情况：",
            "- 强支持：xlsx、csv、docx、pdf（文本型）、pptx",
            "- 兼容提示：xls、doc、ppt 建议另存为新版格式后处理",
            "",
            "自定义规则说明：",
            f"- 当前自定义规则数量：{len(custom_rules)}",
            "- 保存位置：当前运行目录下的 config/custom_rules.json",
            "- 自定义规则默认也会生成类似 [标签001] 的脱敏占位符",
        ]
        return "\n".join(lines)
