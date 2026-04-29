from __future__ import annotations

from pathlib import Path

import fitz
import openpyxl
from docx import Document
from pptx import Presentation


ROOT = Path(__file__).resolve().parent


def create_excel() -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "工单"
    ws.append(["客户名称", "联系人", "手机号", "工单编号", "地址", "金额"])
    ws.append(["河南示例有限公司", "张三", "13812345678", "GD20260427003", "河南省新乡市红旗区测试路66号", "120000元"])
    wb.save(ROOT / "sample_excel.xlsx")


def create_word() -> None:
    doc = Document()
    doc.add_heading("售后服务报告", 1)
    doc.add_paragraph("客户：河南示例有限公司，联系人：李四，手机号：13900001111。")
    table = doc.add_table(rows=2, cols=3)
    table.rows[0].cells[0].text = "订单编号"
    table.rows[0].cells[1].text = "邮箱"
    table.rows[0].cells[2].text = "地址"
    table.rows[1].cells[0].text = "DD20260427001"
    table.rows[1].cells[1].text = "service@example.com"
    table.rows[1].cells[2].text = "郑州市高新区科学大道88号"
    doc.save(ROOT / "sample_word.docx")


def create_pdf() -> None:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 100), "客户名称：河南示例有限公司")
    page.insert_text((72, 130), "银行卡号：6222000000000000000")
    page.insert_text((72, 160), "URL：https://example.com/order/GD20260427003")
    doc.save(ROOT / "sample_pdf.pdf")


def create_ppt() -> None:
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = "项目汇报"
    slide.placeholders[1].text = "客户001 对应真实客户为河南示例有限公司，设备编号 SB20260427001。"
    prs.save(ROOT / "sample_ppt.pptx")


def main() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    create_excel()
    create_word()
    create_pdf()
    create_ppt()
    print("Sample files generated in tests/")


if __name__ == "__main__":
    main()
