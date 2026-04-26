from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import mysql.connector


# --- Database Connection ---
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",   # <-- your DB password
        database="library_db"
    )


# --- Fetch Data from Database ---
def fetch_data(table_name):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(f"SELECT * FROM {table_name}")
    data = cur.fetchall()
    headers = [desc[0] for desc in cur.description]
    conn.close()
    return headers, data


# --- Generate PDF ---
def generate_pdf(table_name):
    headers, data = fetch_data(table_name)

    # File name
    pdf_file = f"{table_name}_records.pdf"
    doc = SimpleDocTemplate(pdf_file, pagesize=landscape(A4))

    styles = getSampleStyleSheet()
    elements = []

    # Title
    title = Paragraph(f"<b>{table_name.upper()} RECORDS REPORT</b>", styles["Title"])
    elements.append(title)
    elements.append(Spacer(1, 12))

    # Create Table with headers + data
    table_data = [headers] + data
    table = Table(table_data, repeatRows=1)

    # Style
    style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#003366")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
    ])
    table.setStyle(style)

    elements.append(table)

    # Build PDF
    doc.build(elements)
    print(f"✅ PDF generated successfully: {pdf_file}")


# --- Main ---
if __name__ == "__main__":
    print("Choose a table to export:")
    print("1. Members\n2. Books\n3. Issues\n4. Users")
    choice = input("Enter choice (1-4): ")

    tables = { '1': 'members', '2': 'books', '3': 'issues', '4': 'users' }

    if choice in tables:
        generate_pdf(tables[choice])
    else:
        print("❌ Invalid choice.")
