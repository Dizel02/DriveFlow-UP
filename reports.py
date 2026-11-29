import os
from datetime import datetime
from docx import Document
from docx.shared import Pt
from fpdf import FPDF


def _get_cyrillic_font():
    win_arial = r"C:\Windows\Fonts\arial.ttf"
    if os.path.exists(win_arial):
        return win_arial
    return None


def export_table_txt(filepath, title, author_fio, headers, rows):
    now_str = datetime.now().strftime("%d.%m.%Y %H:%M")
    lines = [
        "====================================================================",
        f"АВТОШКОЛА «DRIVEFLOW» — {title.upper()}",
        f"Дата формирования: {now_str}",
        f"Сформировал: {author_fio}",
        f"Всего записей: {len(rows)}",
        "====================================================================",
        " | ".join(headers),
        "--------------------------------------------------------------------",
    ]
    for r in rows:
        lines.append(" | ".join(str(x) for x in r))
    lines.append("====================================================================")

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def export_table_docx(filepath, title, author_fio, headers, rows):
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)

    heading = doc.add_heading(f"Автошкола «DriveFlow» — {title}", level=1)
    heading.runs[0].font.name = "Times New Roman"

    meta = doc.add_paragraph()
    meta.add_run(f"Дата формирования: {datetime.now().strftime('%d.%m.%Y %H:%M')}\n")
    meta.add_run(f"Сформировал: {author_fio}\n")
    meta.add_run(f"Количество записей: {len(rows)}")

    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = str(h)

    for r in rows:
        row_cells = table.add_row().cells
        for i, val in enumerate(r):
            row_cells[i].text = str(val)

    doc.add_paragraph(f"\nПодпись ответственного лица: ________________ / {author_fio} /")
    doc.save(filepath)


def export_table_pdf(filepath, title, author_fio, headers, rows):
    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.add_page()

    font_path = _get_cyrillic_font()
    if font_path:
        pdf.add_font("ArialCyr", "", font_path)
        pdf.set_font("ArialCyr", size=14)
    else:
        pdf.set_font("Helvetica", size=14)

    pdf.cell(0, 10, f"Автошкола «DriveFlow» — {title}", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font_size(10)
    pdf.cell(0, 6, f"Дата формирования: {datetime.now().strftime('%d.%m.%Y %H:%M')} | Сформировал: {author_fio}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    col_w = 275 / max(1, len(headers))
    pdf.set_fill_color(230, 238, 250)
    for h in headers:
        pdf.cell(col_w, 8, str(h)[:23], border=1, fill=True)
    pdf.ln()

    for r in rows:
        for val in r:
            pdf.cell(col_w, 7, str(val)[:23], border=1)
        pdf.ln()

    pdf.ln(6)
    pdf.cell(0, 8, f"Подпись ответственного: _____________________ / {author_fio} /")
    pdf.output(filepath)


def export_payment_receipt_docx(filepath, payment_data, author_fio):
    p_id, st_fio, group_name, amount, disc_name, p_date, status = payment_data
    doc = Document()
    doc.add_heading(f"КВИТАНЦИЯ ОБ ОПЛАТЕ ОБУЧЕНИЯ № {p_id}", level=1)
    doc.add_paragraph("Организация: Автошкола «DriveFlow» (ОГБПОУ Кострома)")
    doc.add_paragraph(f"Дата платежа: {p_date}")
    doc.add_paragraph(f"Курсант: {st_fio}")
    doc.add_paragraph(f"Учебная группа: {group_name}")
    doc.add_paragraph(f"Примененная льгота/скидка: {disc_name}")
    doc.add_paragraph(f"Итоговая оплаченная сумма: {amount} руб.")
    doc.add_paragraph(f"Статус платежа: {status}")
    doc.add_paragraph(f"\nПринял сотрудник: ________________ / {author_fio} /")
    doc.add_paragraph(f"Подпись курсанта: ________________ / {st_fio} /")
    doc.save(filepath)
