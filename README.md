# data-mask

`data-mask` 是一个纯本地运行的 Windows 桌面端数据脱敏工具，使用 `Python + PySide6` 开发，不依赖前后端架构，不启动 Web 服务，不监听端口，不调用外部 AI API。它用于在把业务文件交给 AI 分析之前，先在本机识别和替换敏感信息，并生成本地映射表供后续文本还原使用。

## 项目定位

- 形态：Windows 本地桌面端 exe 应用
- GUI：`PySide6`
- 打包：`PyInstaller`
- 处理原则：所有文件和映射数据均在本地处理，不上传公网

## 项目目录

```text
data-mask/
├── app/
│   ├── main.py
│   ├── assets/
│   ├── config/
│   │   └── rules.json
│   ├── core/
│   │   ├── detector.py
│   │   ├── excel_processor.py
│   │   ├── file_router.py
│   │   ├── mapping.py
│   │   ├── masker.py
│   │   ├── models.py
│   │   ├── pdf_processor.py
│   │   ├── ppt_processor.py
│   │   ├── report.py
│   │   ├── restore.py
│   │   ├── rules_manager.py
│   │   └── word_processor.py
│   ├── ui/
│   │   ├── about_page.py
│   │   ├── home_page.py
│   │   ├── log_page.py
│   │   ├── main_window.py
│   │   ├── mask_page.py
│   │   ├── restore_page.py
│   │   ├── rules_page.py
│   │   └── widgets.py
│   └── utils/
│       ├── compatibility.py
│       ├── file_utils.py
│       ├── logger.py
│       ├── paths.py
│       ├── regex_rules.py
│       └── security.py
├── tests/
│   └── generate_sample_files.py
├── build_exe.bat
├── data-mask.spec
├── README.md
└── requirements.txt
```

## 当前功能

- Windows 桌面 GUI，左侧菜单包含：首页、文件脱敏、文本还原、规则说明、操作日志、关于。
- 文件脱敏支持选择：`xlsx`、`xls`、`csv`、`docx`、`doc`、`pdf`、`pptx`、`ppt`。
- MVP 强支持：`xlsx`、`csv`、`docx`、文本型 `pdf`、`pptx`。
- `xls` 支持扫描但不保证稳定写回；`doc`、`ppt` 当前仅提供兼容提示，建议先另存为新版格式。
- 识别方式包含：
  - 正则规则
  - 表头关键词识别
  - 正文上下文识别
  - 本地自定义正则规则
- 识别类型包含：
  - 手机号
  - 身份证号
  - 邮箱
  - 固定电话
  - IP 地址
  - URL
  - 银行卡号
  - 客户名称
  - 供应商名称
  - 联系人
  - 地址
  - 合同编号
  - 订单编号
  - 工单编号
  - 设备编号
  - 金额
  - 账号
  - 密码
- 扫描结果可在表格中：
  - 勾选或取消脱敏
  - 修改脱敏值
  - 删除误识别项
- 生成输出文件：
  - `原文件名_masked.原扩展名`
  - `原文件名_mapping.json`
  - `原文件名_report.txt`
- 文本还原页面支持加载 `mapping.json`，将 AI 输出中的占位符恢复成真实文本，并支持复制和导出 `txt`。
- 日志写入 `logs/data-mask.log`，不记录完整敏感值。

## 当前脱敏规则

默认占位符为带方括号形式，例如：

- `手机号` -> `[手机号001]`
- `客户名称` -> `[客户001]`
- `供应商名称` -> `[供应商001]`
- `工单编号` -> `[工单001]`

这样比裸文本占位符更容易区分，也更适合后续文本还原。

## 识别策略说明

当前版本已经针对“标题序号、章节号、普通编号被误识别”做过一轮收紧：

- `1.`、`1.2`、`3.2.1`、`第2章` 这类低信息量编号会优先排除。
- 金额规则不再默认把普通裸数字识别为金额。
- 合同/订单/工单/设备编号要求更接近真实业务编号格式。
- 对客户、供应商、联系人、地址等正文场景，增加了上下文识别，例如：
  - `客户：河南示例有限公司`
  - `供应商名称：华北设备服务公司`
  - `甲方：河南能源集团有限公司`
  - `联系人：张三`

## 自定义规则

规则说明页支持维护本地自定义规则：

- 可新增规则
- 可删除规则
- 可启用或停用规则
- 可设置规则名称、正则表达式、风险等级、脱敏标签

保存后会写入当前运行目录下的：

```text
config/custom_rules.json
```

后续扫描会自动加载这些自定义规则。

建议自定义规则尽量写成有边界的正则，避免把普通标题编号、章节序号或常见数字误识别成敏感内容。

## 运行方式

### 1. 安装依赖

```powershell
python -m pip install -r requirements.txt
```

### 2. 启动桌面程序

```powershell
python -m app.main
```

或：

```powershell
python app/main.py
```

## 打包 exe

### 方式一：使用批处理脚本

```powershell
build_exe.bat
```

### 方式二：直接执行 PyInstaller

```powershell
python -m PyInstaller --noconfirm --clean --onefile --windowed --name data-mask --add-data "app\config\rules.json;app\config" app/main.py
```

打包完成后生成：

```text
dist/data-mask.exe
```

## 测试样例文件

执行下面脚本会在 `tests/` 目录生成示例文件：

```powershell
python tests/generate_sample_files.py
```

生成内容包括：

- `sample_excel.xlsx`
- `sample_word.docx`
- `sample_pdf.pdf`
- `sample_ppt.pptx`

## 输出说明

默认输出目录为源文件同级目录下的：

```text
data-mask-output/
```

每次生成通常包含：

- 脱敏文件
- `mapping.json`
- `report.txt`

## 技术栈

- GUI：`PySide6`
- Excel：`openpyxl`、`xlrd`
- Word：`python-docx`
- PDF：`PyMuPDF`
- PPT：`python-pptx`
- 打包：`PyInstaller`

## 已知边界

- `pdf` 当前稳定支持文本型 PDF；扫描图片型或加密 PDF 会给出提示。
- `doc`、`ppt` 当前不做稳定写回，建议先另存为 `docx`、`pptx`。
- `xls` 当前支持扫描，不保证稳定写回，建议先另存为 `xlsx`。
- Word 段落替换优先保证文本正确，复杂 run 样式可能有局部损失。
- PDF 脱敏通过覆盖原文并写入占位符完成，版面会尽量保留，但不承诺像 Office 文件那样精确保真。
- 真实业务文档格式差异很大，客户名、供应商名、地址、编号类规则仍然需要结合样例持续调优。

## 安全说明

- 不上传原始文件
- 不调用外部 AI API
- 不启动 Web 服务
- 不监听端口
- 映射表仅保存在本地
- 还原结果仅建议在企业内部授权环境使用
