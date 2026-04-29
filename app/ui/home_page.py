from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from app.ui.widgets import CardFrame


class HomePage(QWidget):
    navigate_mask = Signal()
    navigate_restore = Signal()
    navigate_rules = Signal()

    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(20)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        hero = CardFrame()
        hero_layout = hero.layout()

        eyebrow = QLabel("LOCAL DESKTOP PRIVACY TOOL")
        eyebrow.setObjectName("eyebrow")
        title = QLabel("data-mask")
        title.setObjectName("pageTitle")
        subtitle = QLabel("用 AI 前先脱敏，脱敏后再分析，结果回来可还原，全程本地更安全。")
        subtitle.setObjectName("heroText")
        subtitle.setWordWrap(True)

        mask_btn = QPushButton("开始文件脱敏")
        mask_btn.setObjectName("primaryButton")
        restore_btn = QPushButton("文本结果还原")
        restore_btn.setObjectName("secondaryButton")
        rules_btn = QPushButton("查看规则说明")
        rules_btn.setObjectName("ghostButton")
        mask_btn.clicked.connect(self.navigate_mask.emit)
        restore_btn.clicked.connect(self.navigate_restore.emit)
        rules_btn.clicked.connect(self.navigate_rules.emit)

        actions = QHBoxLayout()
        actions.setSpacing(12)
        actions.addWidget(mask_btn)
        actions.addWidget(restore_btn)
        actions.addWidget(rules_btn)
        actions.addStretch(1)

        hero_layout.addWidget(eyebrow)
        hero_layout.addWidget(title)
        hero_layout.addWidget(subtitle)
        hero_layout.addLayout(actions)

        highlights = CardFrame()
        highlights_layout = highlights.layout()
        highlights_layout.addWidget(QLabel("本地处理"))
        detail = QLabel("不上传原始文件，不调用外部 AI API，不启动 Web 服务，不监听端口。")
        detail.setObjectName("mutedText")
        detail.setWordWrap(True)
        highlights_layout.addWidget(detail)

        flow = CardFrame()
        flow_layout = flow.layout()
        flow_layout.addWidget(QLabel("使用流程"))
        flow_text = QLabel("选择业务文件 -> 扫描敏感项 -> 生成脱敏版与 mapping.json -> AI 分析后再还原结果")
        flow_text.setObjectName("mutedText")
        flow_text.setWordWrap(True)
        flow_layout.addWidget(flow_text)

        layout.addWidget(hero)
        layout.addWidget(highlights)
        layout.addWidget(flow)
        layout.addStretch(1)
