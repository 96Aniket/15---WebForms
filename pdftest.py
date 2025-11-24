import os
import pyodbc
import pandas as pd
from docx import Document
from docx2pdf import convert

# === 1. Fetch DB Data ===
def fetch_monthly_report(n_reciptno):
    conn = pyodbc.connect(
        r"DRIVER={SQL Server};SERVER=DESKTOP-PE7348D\SQLEXPRESS;DATABASE=Dev_PIL_WebForm;UID=sa;PWD=Anu@96"
    )
    query = """
        SELECT s_rowno, s_index, s_sheetno, s_name, s_location, s_copy,
               s_preparedby, s_issuedby, s_asondate, s_issudate
        FROM tbl_monthly_report
        WHERE n_reciptno = ?
        ORDER BY s_rowno
    """
    df = pd.read_sql(query, conn, params=[n_reciptno])
    conn.close()
    return df

# === 2. Fill existing Word table ===
def fill_word_template(template_path, output_path, df):
    doc = Document(template_path)
    table = doc.tables[0]  # First table in Word

    col_mapping = [
        's_rowno', 's_index', 's_sheetno', 's_name', 's_location',
        's_copy', 's_preparedby', 's_issuedby', 's_asondate', 's_issudate'
    ]

    for row_idx in range(1, len(table.rows)):  # Skip header row (0)
        if row_idx - 1 < len(df):
            row_data = df.iloc[row_idx - 1]
            for col_idx, col_name in enumerate(col_mapping):
                if col_idx < len(table.rows[row_idx].cells):
                    table.rows[row_idx].cells[col_idx].text = str(row_data[col_name] or "")
        else:
            # Clear remaining placeholder rows
            for col_idx in range(len(table.rows[row_idx].cells)):
                table.rows[row_idx].cells[col_idx].text = ""

    doc.save(output_path)

# === 3. Convert Word to PDF ===
def word_to_pdf(word_path, pdf_path):
    convert(word_path, pdf_path)

# === Main ===
if __name__ == "__main__":
    n_reciptno = 173
    template_path = r"D:\Kosqu\project\test world file.docx"
    downloads_folder = os.path.join(os.path.expanduser("~"), "Downloads")
    output_word = os.path.join(downloads_folder, "monthly_report.docx")
    output_pdf = os.path.join(downloads_folder, "monthly_report.pdf")

    df = fetch_monthly_report(n_reciptno)

    if df.empty:
        print(f"❌ No data found for n_reciptno={n_reciptno}")
    else:
        fill_word_template(template_path, output_word, df)
        word_to_pdf(output_word, output_pdf)
        print(f"✅ Word filled: {output_word}")
        print(f"✅ PDF created: {output_pdf}")
