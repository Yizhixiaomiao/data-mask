# data-mask

`data-mask` 是一个纯本地运行的 Windows 桌面端数据脱敏工具，使用 `Python + PySide6` 开发，不依赖前后端架构，不启动 Web 服务，不监听端口，不调用外部 AI API。

它的目标是在把业务文件交给 AI 分析之前，先在本机识别并替换敏感信息，生成本地映射表，后续再把 AI 输出文本还原回来。

## 项目定位

- 形态：Windows 本地桌面端 exe 应用
- GUI：`PySide6`
- 打包：`PyInstaller`
- 原则：所有文件、映射、日志都在本地处理，不上传公网

## 当前能力

- 左侧菜单包含：首页、文件脱敏、文本还原、规则说明、操作日志、关于
- 文件脱敏支持：`xlsx`、`xls`、`csv`、`docx`、`doc`、`pdf`、`pptx`、`ppt`
- MVP 强支持：`xlsx`、`csv`、`docx`、文本型 `pdf`、`pptx`
- `xls` 支持扫描但不保证稳定写回
- `doc`、`ppt` 当前仅提供兼容提示，建议先另存为新版格式

## 识别方式

- 正则规则
- 表头关键词识别
- 正文上下文识别
- 本地自定义正则规则
- 本地外部词表脱敏

## 支持的敏感类型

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

## 当前脱敏规则

默认占位符为带中括号形式，例如：

- `手机号` -> `[手机号001]`
- `客户名称` -> `[客户001]`
- `供应商名称` -> `[供应商001]`
- `工单编号` -> `[工单001]`

## 外部词表脱敏

规则说明页除了支持手写正则，还支持导入本地词表文件。

支持导入的词表文件：

- `xlsx`
- `xls`
- `csv`
- `docx`
- `txt`
- `pdf`
- `pptx`

导入后：

- 你可以为这份词表指定“识别类型”
- 可以指定“分组名称”
- 可以指定风险等级
- 可以指定脱敏标签
- 词表内容会保存到 `config/custom_rules.json`
- 之后只要扫描文件中出现词表里的文本，就会直接按设定类型脱敏

这个模式适合业务人员快速维护“客户名单、供应商名单、联系人名单、内部术语名单”等场景，不需要自己写正则。

当词表越来越多时，规则页还支持：

- 按分组筛选
- 批量启用当前分组
- 批量停用当前分组
- 重命名当前分组
- 删除当前分组

## 识别策略说明

当前版本已经针对“标题序号、章节号、普通编号误识别”为敏感内容做过收紧：

- `1.`、`1.2`、`3.2.1`、`第2章` 这类低信息量编号会优先排除
- 金额规则不会把普通裸数字默认识别为金额
- 合同/订单/工单/设备编号要求更接近真实业务编号格式
- 客户、供应商、联系人、地址等正文场景优先采用上下文识别

## 输出文件

默认在源文件同级目录生成：

```text
data-mask-output/
```

典型输出包括：

- `原文件名_masked.原扩展名`
- `原文件名_mapping.json`
- `原文件名_report.txt`

## 自定义规则保存位置

```text
config/custom_rules.json
```

这个文件同时保存：

- 自定义正则规则
- 外部词表规则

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
python -m PyInstaller --noconfirm --clean --onefile --windowed --optimize 2 --name data-mask --add-data "app\config\rules.json;app\config" --exclude-module tkinter --exclude-module unittest --exclude-module test --exclude-module pydoc --exclude-module pdb --exclude-module PyQt5 --exclude-module PyQt6 --exclude-module PySide2 --exclude-module matplotlib --exclude-module numpy --exclude-module pandas --exclude-module scipy --exclude-module torch --exclude-module IPython app/main.py
```

打包完成后生成：

```text
dist/data-mask.exe
```

## 测试样例文件

执行下面脚本会在 `tests/` 目录生成样例文件：

```powershell
python tests/generate_sample_files.py
```

## 技术栈

- GUI：`PySide6`
- Excel：`openpyxl`、`xlrd`
- Word：`python-docx`
- PDF：`PyMuPDF`
- PPT：`python-pptx`
- 打包：`PyInstaller`

## 体积说明

当前项目是 `PySide6 + onefile` 的 Windows 桌面打包方案，exe 体积天然会偏大，不会小到几十 MB。

本项目已经做过两类精简：

- 移除未使用依赖 `xlwt`
- 在 PyInstaller 中排除一批无关模块

如果后续还要继续减体积，方向通常只有两类：

- 改成 `onedir` 打包
- 继续替换更轻的 GUI 方案

但这两类都会改变当前交付形态或技术栈，不属于这次改动范围。

## 已知边界

- `pdf` 当前稳定支持文本型 PDF
- 扫描图片型或加密 PDF 会给出提示
- `doc`、`ppt` 当前不做稳定写回，建议先另存为 `docx`、`pptx`
- `xls` 当前支持扫描，不保证稳定写回，建议先另存为 `xlsx`
- Word 复杂 run 样式在替换后可能有局部损失
- PDF 脱敏通过覆盖原文并写入占位符完成，不承诺像 Office 文件那样精确保真

## 安全说明

- 不上传原始文件
- 不调用外部 AI API
- 不启动 Web 服务
- 不监听端口
- 映射表仅保存在本地
- 还原结果仅建议在企业内部授权环境使用
