# data-mask

`data-mask` 是一个纯本地运行的 Windows 桌面端数据脱敏工具，使用 `Python + PySide6` 开发，不依赖前后端架构、不启动 Web 服务、不监听端口、不调用外部 AI API。应用用于在把业务文件交给 AI 分析之前，先在本机识别和替换敏感信息，并生成本地映射表供后续文本还原使用。

## 项目目录

```text
data-mask/
├── app/
│   ├── main.py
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
│   │   └── word_processor.py
│   ├── ui/
│   │   ├── about_page.py
│   │   ├── home_page.py
│   │   ├── log_page.py
│   │   ├── main_window.py
│   │   ├── mask_page.py
│   │   ├── restore_page.py
│   │   └── rules_page.py
│   └── utils/
│       ├── compatibility.py
│       ├── file_utils.py
│       ├── logger.py
│       ├── regex_rules.py
│       └── security.py
├── tests/
│   └── generate_sample_files.py
├── build_exe.bat
├── data-mask.spec
├── README.md
└── requirements.txt
```

## 已实现功能

- Windows 桌面 GUI，左侧菜单包含：首页、文件脱敏、文本还原、规则说明、操作日志、关于。
- 文件脱敏支持选择：`xlsx`、`xls`、`csv`、`docx`、`doc`、`pdf`、`pptx`、`ppt`。
- MVP 强支持：`xlsx`、`csv`、`docx`、文本型 `pdf`、`pptx`。
- 旧格式 `xls/doc/ppt` 提供兼容性提示，其中 `xls` 支持扫描，`doc/ppt` 建议先另存为新版格式后处理。
- 识别方式包含：正则规则、表头关键词、简单业务规则。
- 识别类型包含：手机号、身份证号、邮箱、固定电话、IP 地址、URL、银行卡号、客户名称、供应商名称、联系人、地址、合同编号、订单编号、工单编号、设备编号、金额、账号、密码。
- 扫描结果可在表格中勾选、取消、修改脱敏值、删除误识别项。
- 生成输出文件：
  - `原文件名_masked.原扩展名`
  - `原文件名_mapping.json`
  - `原文件名_report.txt`
- 文本还原页面支持加载 `mapping.json`，还原 AI 输出文本，并支持复制和导出 `txt`。
- 日志写入 `logs/data-mask.log`，日志中仅显示脱敏后的示例，不记录完整敏感值。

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

### 方式一：批处理脚本

```powershell
build_exe.bat
```

### 方式二：直接执行 PyInstaller

```powershell
python -m PyInstaller --noconfirm --clean --onefile --windowed --name data-mask --add-data "app\config\rules.json;app\config" app/main.py
```

打包完成后，目标文件为：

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

## 脱敏与还原说明

### 默认脱敏占位符

- 手机号 -> 手机号001
- 身份证号 -> 身份证001
- 邮箱 -> 邮箱001
- 固定电话 -> 电话001
- IP 地址 -> IP001
- URL -> URL001
- 银行卡号 -> 银行卡001
- 客户名称 -> 客户001
- 供应商名称 -> 供应商001
- 联系人 -> 联系人001
- 地址 -> 地址001
- 合同编号 -> 合同001
- 订单编号 -> 订单001
- 工单编号 -> 工单001
- 设备编号 -> 设备001
- 金额 -> 金额001
- 账号 -> 账号001
- 密码 -> 密码001

### 输出目录

默认输出到源文件同级目录下的：

```text
data-mask-output/
```

## 技术说明

- GUI：`PySide6`
- Excel：`openpyxl`、`xlrd`
- Word：`python-docx`
- PDF：`PyMuPDF`
- PPT：`python-pptx`
- 打包：`PyInstaller`

## 当前边界

- `pdf` 当前稳定支持文本型 PDF，扫描图片型或加密 PDF 会给出友好提示。
- `doc`、`ppt` 当前不做稳定写回，建议先另存为 `docx`、`pptx`。
- `xls` 当前支持扫描，不支持稳定写回，建议先另存为 `xlsx`。
- Word 段落替换会优先保证文本正确，复杂 run 样式可能有局部损失。
- PDF 脱敏通过覆盖原文并写入占位符完成，版面会尽量保留，但不承诺像 Office 文件那样精确保真。
