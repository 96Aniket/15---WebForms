from flask import Blueprint, render_template, send_file, session
from Execute.executeSql import get_connection
import io
from reportlab.platypus import ( # type: ignore
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image , KeepTogether
)
from reportlab.lib.pagesizes import landscape , A4 ,portrait # type: ignore
from reportlab.lib import colors # type: ignore
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle # type: ignore
from reportlab.lib.units import inch , mm # type: ignore

 
download_bp = Blueprint('download_bp',__name__)

# Define standard colors for all table headers
PRIMARY_HEADER_COLOR = colors.HexColor('#0066CC')    # Main header color
SECONDARY_HEADER_COLOR = colors.HexColor('#99CCFF')  # Secondary header color

# aniket
page_width, _ = landscape(A4)
left_margin = right_margin = 36  # half-inch margins
available_width = page_width - left_margin - right_margin
 
 
# Define tables
TABLES = [
    (   # table 1---(Code Wrote By Aditya Budkewar)
        "tbl_monthly_report",
        "Pipeline Integrity Monthly Report",
        [
            ("s_rowno", "Sr.No", 55),
            ("s_index", "Index", 100),
            ("s_sheetno", "Sheet No", 55),
            ("s_name", "Name", 100),
            ("s_location", "Location", 80),
            ("s_copy", "Copy", 50),
        ]
    ),
    (   # table 2---(Code Wrote By Aditya Budkewar)
        "tbl_summary",
        "Executive Summary",
        [
            ("s_rowno", "Sr.No", 40),
            ("s_description", "Description", 450),
        ]
    ),
    (   # table 5
        "dbo.tbl_rou_issues",
        "List of ROU Issues",
        [
            ("s_chainagekp", "Chainage KP", 90),
            ("s_reporteddate", "Reported Date", 90),
            ("s_village", "Village", 80),
            ("s_district", "District", 90),
            ("s_typeofissue", "Type of Issue", 100),
            ("s_detailsofissue", "Details of Issue", 150),
            ("s_area", "Area", 80),
            ("s_category", "Category", 90),
            ("s_status", "Status", 80),
        ]
    ),


    (   # table 6
        "tbl_tracking_issues",
        "Tracking & Trend in RoU Issues",
        [
            ("s_rowno", "Sl No", 30),
            ("s_jurisdiction", "Jurisdiction", 60),
 
            ("s_cat1_previous", "Cat1 - Previous Month balance", 50),
            ("s_cat1_new", "Cat1 - New Issues", 40),
            ("s_cat1_resolved", "Cat1 - Issues resolved", 50),
            ("s_cat1_pending", "Cat1 - Pending", 40),
 
            ("s_cat2_previous", "Cat2 - Previous Month balance", 50),
            ("s_cat2_new", "Cat2 - New Issues", 40),
            ("s_cat2_resolved", "Cat2 - Issues resolved", 50),
            ("s_cat2_pending", "Cat2 - Pending", 40),
 
            ("s_cat3_previous", "Cat3 - Previous Month balance", 50),
            ("s_cat3_new", "Cat3 - New Issues", 40),
            ("s_cat3_resolved", "Cat3 - Issues resolved", 50),
            ("s_cat3_pending", "Cat3 - Pending", 40),
 
            ("s_cat4_previous", "Cat4 - Previous Month balance", 50),
            ("s_cat4_new", "Cat4 - New Issues", 40),
            ("s_cat4_resolved", "Cat4 - Issues resolved", 50),
            ("s_cat4_pending", "Cat4 - Pending", 40),
 
            ("s_cumu_previous", "Cumulative - Previous Month balance", 60),
            ("s_cumu_new", "Cumulative - New Issues", 50),
            ("s_cumu_resolved", "Cumulative - Issues resolved", 60),
            ("s_cumu_pending", "Cumulative - Pending", 50),

            ("new_issues_this_month", "New Issues This Month", 80),
            ("issues_resolved_this_month", "Resolved Issues This Month", 80),
            ("general_note", "General Note", 100), 
            ("category_details", "Category Details", 100), 
            ("extra_note", "Extra Note", 100),

            ("b_img1", "Image 1", 80),
            ("b_img2", "Image 2", 80),
        ]
    ),
    #Table-7 -(By Aditya)
    (
        "tbl_pi_index",
        "PIPELINE INTEGRITY INDEX", # This is the main title
        [
            ("s_rowtitle", "Management", 2*inch),
            ("s_activity", "Activity", 2.5*inch),
            ("s_weightage", "Weightage", 1*inch),
            ("s_achived", "Achieved", 1*inch),
            ("s_remarks", "Remarks", 2*inch),
        ]
    ),

    (   # table 8
    "tbl_pp_summary",
    "Pipeline Patrolling Summary Pre-monsoon Line walk 2024",
    [
        ("s_rowno", "Sr.No", 55),
        ("s_area", "Area", 100),
        ("s_fromchainage", "From Chainage", 100),
        ("s_tochainage", "To Chainage", 100),
        ("s_mainlinekm", "Mainline KM", 80),
        ("s_spurlinekm", "Spurline KM", 80),
        ("s_totalkm", "Total KM", 80),
        ("s_completed", "Completed KM", 90),
        ("s_linewalkcompleted", "Line Walk % Completed", 110),
        ("s_remark", "Remarks", 120),
        ("s_total", "Total", 80),
        ("s_completedkmtotal", "Completed KM Total", 120),
        ("s_linewalktotal", "Line Walk Total", 100),
        ("s_heading", "Heading", 120),
    ]
),
(       # table 9
        "tbl_imp_monitoring",
        "Integrity Management Programmed Monitoring",
        [
            ("s_srnumber", "Sl.", 0.4*inch),
            ("s_dateofissue", "Date of issue reported", 0.7*inch),
            ("s_segments", "Segments", 2.3*inch),
            ("s_risklevel", "Risk level", 0.5*inch),
            ("s_controlmeasuresadopted", "Control Measures adopted/proposed", 2.3*inch),
            ("s_presentstatus", "Present Status", 2.3*inch),
            ("s_presentrisklevel", "Present Risk Level", 0.5*inch),
            ("s_responsibility", "Responsibility", 0.6*inch),
            ("s_targetdate", "Target Date", 0.6*inch),
            ("s_remark", "Remark", 0.5*inch),
        ]
    ),
    ( # table 11
        "tbl_pa_program",
        "Public Awareness Program",
        [ # This mapping matches the 21 columns of the main grid in the design
            ("s_category", "Category of PAP", 2.5*inch),
            ("s_cs01schedule", "Sch", 0.4*inch), ("s_cs01status", "St", 0.4*inch),
            ("s_cs02schedule", "Sch", 0.4*inch), ("s_cs02status", "St", 0.4*inch),
            ("s_cs03schedule", "Sch", 0.4*inch), ("s_cs03status", "St", 0.4*inch),
            ("s_cs04schedule", "Sch", 0.4*inch), ("s_cs04status", "St", 0.4*inch),
            ("s_cs05schedule", "Sch", 0.4*inch), ("s_cs05status", "St", 0.4*inch),
            ("s_cs06schedule", "Sch", 0.4*inch), ("s_cs06status", "St", 0.4*inch),
            ("s_cs07schedule", "Sch", 0.4*inch), ("s_cs07status", "St", 0.4*inch),
            ("s_cs08schedule", "Sch", 0.4*inch), ("s_cs08status", "St", 0.4*inch),
            ("s_cs09schedule", "Sch", 0.4*inch), ("s_cs09status", "St", 0.4*inch),
            ("s_cs10schedule", "Sch", 0.4*inch), ("s_cs10status", "St", 0.4*inch),
        ]
    ),
(   # table 12
    "tbl_departmental_kpi",                    
    "Pipeline Infrastructure Limited Major Departmental KPI ",                    
    [
        ("s_rowno", "Sr.No", 55),
        ("s_objective", "Objective", 120),
        ("s_parameter", "Parameter", 120),
        ("s_targets", "Targets", 90),
        ("s_apr", "Apr", 60),
        ("s_may", "May", 60),
        ("s_jun", "Jun", 60),
        ("s_jul", "Jul", 60),
        ("s_aug", "Aug", 60),
        ("s_sept", "Sept", 60),
        ("s_oct", "Oct", 60),
        ("s_nov", "Nov", 60),
        ("s_dec", "Dec", 60),
        ("s_jan", "Jan", 60),
        ("s_feb", "Feb", 60),
        ("s_mar", "Mar", 60),
        ("s_cumulative", "Cumulative", 100),
        ("s_frequency", "Frequency", 90),
    ]
),
(   # table 13 
    "tbl_guardtrackingstatus",                
    "Guard Tracking Status",                  
    [
        # ("s_rowno", "Sr.No", 55),
        ("s_cs", "CS", 80),
        ("s_tlpcovered", "TLP Covered", 100),
        ("s_tlpnotcovered", "TLP Not Covered", 110),
        ("s_totaltlp", "Total TLP", 100),
        ("s_covered", "Covered", 90),
        ("s_notcovered", "Not Covered", 100),
        ("s_remark", "Remarks", 120),
    ]
),
(   # table 14
    "tbl_moisture",
    "Pipeline Infrastructure Limited Moisture and CO₂ Values (Gas Quality Report)",
    [
        # ("s_rowno", "Sr.No", 55),
        # ("n_reciptno", "Receipt No", 100),
        ("s_date", "Date", 80),
        ("s_ctm1moisture", "CTM1 Moisture", 100),
        ("s_ctm1co2", "CTM1 CO2", 90),
        ("s_ctm3moisture", "CTM3 Moisture", 100),
        ("s_ctm3co2", "CTM3 CO2", 90),
        ("s_shellmorawater_dp", "Shell Mora Water DP", 120),
        ("s_shellmoraco2", "Shell Mora CO2", 100),
        ("s_gailoduruwater_dp", "Gailoduru Water DP", 120),
        ("s_gailoduruco2", "Gailoduru CO2", 100),
        ("s_ongc1water_dp", "ONGC1 Water DP", 100),
        ("s_ongc1co2", "ONGC1 CO2", 90),
        ("s_ongc2water_dp", "ONGC2 Water DP", 100),
        ("s_ongc2co2", "ONGC2 CO2", 90),
        ("s_ongc3water_dp", "ONGC3 Water DP", 100),
        ("s_ongc3co2", "ONGC3 CO2", 90),
        ("s_cs", "CS", 80),
    ]
),
(   # table 15
    "tbl_moisturetable2",
    "Gas Quality Report",
    [
        # ("s_rowno", "Sr.No", 55),
        # ("n_reciptno", "Receipt No", 100),
        ("s_gassource", "Gas Source", 120),
        ("s_wdpdegreecelsius", "Water dew pt(Degree Celsius)0 °C", 100),
        ("s_co2mol", "CO2 6% moL", 100),
        # ("d_crdate", "Created Date", 110),
    ]
),  
]
 
# Styles
styles = getSampleStyleSheet()
 
title_style = ParagraphStyle(
    'TitleStyle',
    parent=styles['Title'],
    fontName='Helvetica-Bold',
    fontSize=16,
    leading=20,
    alignment=1,
    spaceAfter=12,
    textColor=colors.HexColor("#2c3e50")
)
 
table_header_style = ParagraphStyle(
    'TableHeader',
    fontName='Helvetica-Bold',
    fontSize=9,
    alignment=1,
    textColor=colors.white,
    leading=11,
)
 
table_cell_style = ParagraphStyle(
    'TableCell',
    fontName='Helvetica',
    fontSize=8,
    alignment=0,
    leading=10,
)
 
caption_style = ParagraphStyle(
    'Caption',
    fontName='Helvetica-Oblique',
    fontSize=7,
    alignment=1,
    textColor=colors.HexColor("#666666"),
)
 
 
# Header / Footer
def header_footer(canvas, doc):
    canvas.saveState()
    page_width, page_height = landscape(A4)  # Get landscape dimensions
 
    # Draw page number at bottom right
    canvas.setFont('Helvetica', 9)
    page_num_text = f"Page {doc.page}"
    canvas.drawRightString(
        page_width - 0.5 * inch,  # 0.5 inch from right edge
        0.5 * inch,                # 0.5 inch from bottom edge
        page_num_text
    )
    
    canvas.restoreState()
 
def create_paragraph(text, style):
    return Paragraph(str(text) if text is not None else "", style)
 
# Fetching data
def fetch_images(n_reciptno):
    conn = get_connection()
    cursor = conn.cursor()
    query = "SELECT s_img_no, s_img_name, s_section, b_image FROM tbl_images WHERE n_reciptno = ?"
    cursor.execute(query, (n_reciptno,))
    rows = cursor.fetchall()
    conn.close()
    return rows
 
def fetch_table_data(table_name, column_names, n_reciptno):
    conn = get_connection()
    cursor = conn.cursor()
    col_list = ", ".join(f"[{col}]" for col in column_names)
    query = f"SELECT {col_list} FROM {table_name} WHERE n_reciptno = ?"
    cursor.execute(query, (n_reciptno,))
    rows = cursor.fetchall()
    conn.close()
    return rows
 
def fetch_footer_details(n_reciptno):
    conn = get_connection()
    cursor = conn.cursor()
    query = """
        SELECT TOP 1 s_preparedby, s_issuedby, s_asondate, s_issudate
        FROM tbl_monthly_report
        WHERE n_reciptno = ?
    """
    cursor.execute(query, (n_reciptno,))
    row = cursor.fetchone()
    conn.close()
    return row if row else (None, None, None, None)
 
 
 
# Main table

def create_table(title, columns, rows, available_width):
    headers = [create_paragraph(col[1], table_header_style) for col in columns]
    col_widths = [col[2] for col in columns]
 
    data = [headers]
    for row in rows:
        data.append([create_paragraph(cell, table_cell_style) for cell in row])
 
    if title == "Pipeline Integrity Monthly Report":
        # ===== Custom header bars =====
        blue_header = Table(
            [[Paragraph("<b>Pipeline Infrastructure Limited (PIL)</b>", ParagraphStyle(
                name='BlueHeader', fontName='Helvetica-Bold', fontSize=11,
                textColor=colors.white, alignment=1
            ))]],
            colWidths=[available_width]
        )
        blue_header.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), PRIMARY_HEADER_COLOR),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
 
        gray_subheader = Table(
            [[Paragraph("<b>Pipeline Integrity Monthly Report</b>", ParagraphStyle(
                name='GraySubHeader', fontName='Helvetica-Bold', fontSize=10,
                alignment=1, textColor=colors.black
            ))]],
            colWidths=[available_width]
        )
        gray_subheader.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), SECONDARY_HEADER_COLOR),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
 
        # ===== Main table styling =====
        table = Table(data, colWidths=col_widths, repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), SECONDARY_HEADER_COLOR),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8.5),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('VALIGN', (0, 0), (-1, 0), 'MIDDLE'),
 
            ('BOX', (0, 0), (-1, -1), 1.2, colors.black),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
 
            ('ALIGN', (0, 1), (0, -1), 'CENTER'),   # Sr No
            ('ALIGN', (2, 1), (2, -1), 'CENTER'),   # Sheet No
            ('ALIGN', (5, 1), (5, -1), 'CENTER'),   # Copy
            ('VALIGN', (0, 1), (-1, -1), 'MIDDLE'),
 
            ('LEFTPADDING', (0, 0), (-1, -1), 5),
            ('RIGHTPADDING', (0, 0), (-1, -1), 5),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
 
        # ===== Return all combined elements =====
        return [
            blue_header,
            gray_subheader,
            Spacer(1, 6),
           
            table,
            Spacer(1, 10),
        ]
    else:
        # Default style for other tables
        table = Table(data, colWidths=col_widths, repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_HEADER_COLOR),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BOX', (0, 0), (-1, -1), 1, PRIMARY_HEADER_COLOR),
        ]))
        return [Paragraph(title, title_style), Spacer(1, 6), table, Spacer(1, 10)]

# this is table 5 code start aniket -------------------------------

def create_rou_issues_table(title, columns, rows):
    # --- 1. Define Styles ---
    title_style = ParagraphStyle(
        name='ROUTitle',
        fontName='Helvetica-Bold',
        fontSize=11,
        alignment=1,  # Center
        spaceAfter=8
    )

    header_style = ParagraphStyle(
        name='ROUHeader',
        fontName='Helvetica-Bold',
        fontSize=9,
        alignment=1,  # Center aligned
        textColor=colors.white
    )

    cell_center_style = ParagraphStyle(
        name='ROUCellCenter',
        fontName='Helvetica',
        fontSize=8,
        alignment=1,  # Center aligned
        leading=10,
    )

    cell_left_style = ParagraphStyle(
        name='ROUCellLeft',
        fontName='Helvetica',
        fontSize=8,
        alignment=0,  # Left aligned
        leading=10,
    )

    # --- 2. Prepare table data with Paragraph objects ---
    headers = [Paragraph(col[1], header_style) for col in columns]
    col_widths = [col[2] for col in columns]

    data = [headers]

    for row in rows:
        formatted_row = []
        for i, cell_text in enumerate(row):
            if i == 5:  # 'Details of Issue' column
                p = Paragraph(str(cell_text) if cell_text else "", cell_left_style)
            else:
                p = Paragraph(str(cell_text) if cell_text else "", cell_center_style)
            formatted_row.append(p)
        data.append(formatted_row)

    # --- 3. Calculate available width with 10% margins (5% each side) ---
    total_page_width = 841.89  # A4 landscape width in points
    left_margin = total_page_width * 0.05
    right_margin = total_page_width * 0.05
    usable_width = total_page_width - (left_margin + right_margin)  # 90% usable width

    # Scale column widths to fit within available width
    total_col_width = sum(col_widths)
    scale_factor = usable_width / total_col_width
    adjusted_col_widths = [w * scale_factor for w in col_widths]

    # --- 4. Create the Table object with adjusted widths ---
    table = Table(data, colWidths=adjusted_col_widths, repeatRows=1)
    table.hAlign = 'CENTER'  # Center the table horizontally

    # --- 5. Define the TableStyle ---
    header_color = PRIMARY_HEADER_COLOR  # Blue header background

    table.setStyle(TableStyle([
        # Header
        ('BACKGROUND', (0, 0), (-1, 0), header_color),
        ('VALIGN', (0, 0), (-1, 0), 'MIDDLE'),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),

        # Borders and grid
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BOX', (0, 0), (-1, -1), 1.5, PRIMARY_HEADER_COLOR),

        # Row alignment and padding
        ('VALIGN', (0, 1), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),

        # Alternating row colors
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F9F9F9')]),
    ]))

    # --- 6. Return layout elements ---
    return [Paragraph(title, title_style), Spacer(1, 6), table, Spacer(1, 10)]

# this is table 5 end code ----------------------------------------


# this is table 6 code start aniket -------------------------------

def create_tracking_issues_table(title, columns, rows):
   
    # --- 1. Define Styles ---
    main_title_style = ParagraphStyle(
        name='MainTitle', fontName='Helvetica-Bold', fontSize=10,
        alignment=1, textColor=colors.white, leading=12
    )
    subtitle_style = ParagraphStyle(
        name='SubTitle', fontName='Helvetica-Bold', fontSize=9,
        alignment=1, textColor=colors.black, leading=11
    )
    header_style = ParagraphStyle(
        name='TrackingHeader', fontName='Helvetica-Bold', fontSize=6,
        alignment=1, textColor=colors.black, leading=7, wordWrap='CJK'
    )
    cell_center_style = ParagraphStyle(
        name='TrackingCellCenter', fontName='Helvetica', fontSize=6,
        alignment=1, leading=7
    )
    jurisdiction_style = ParagraphStyle(
        name='JurisdictionStyle', fontName='Helvetica-Bold', fontSize=6,
        alignment=0, leading=7
    )
    total_style = ParagraphStyle(
        name='TotalStyle', fontName='Helvetica-Bold', fontSize=6,
        alignment=1, leading=7
    )
    note_style = ParagraphStyle(
        name='NoteStyle', fontName='Helvetica', fontSize=6,
        alignment=0, leading=8, leftIndent=4, rightIndent=4
    )
   
    # --- 2. Build Header Rows ---
    row1 = [Paragraph("ROU Issues (FY 2025-26)", main_title_style)] + [''] * 21
    row2 = [Paragraph("Tracking & Trend in RoU Issues", subtitle_style)] + [''] * 21
    row3 = [
        Paragraph("Sl No", header_style),
        Paragraph("Jurisdiction", header_style),
        Paragraph("Cat-I: Illegal Work", header_style), '', '', '',
        Paragraph("Cat-II: Third Party Damage", header_style), '', '', '',
        Paragraph("Cat-III: Encroachments", header_style), '', '', '',
        Paragraph("Cat-IV: Incomplete ROU Restoration / Washout outs", header_style), '', '', '',
        Paragraph("Cumulative as on date", header_style), '', '', '',
    ]
    row4 = [
        '', '',
        Paragraph("Previous<br/>Month<br/>balance", header_style),
        Paragraph("New<br/>Issues", header_style),
        Paragraph("Issues<br/>resolved", header_style),
        Paragraph("Pending @<br/>end of<br/>Aug-25", header_style),
        Paragraph("Previous<br/>Month<br/>balance", header_style),
        Paragraph("New<br/>Issues", header_style),
        Paragraph("Issues<br/>resolved", header_style),
        Paragraph("Pending @<br/>end of<br/>Aug-25", header_style),
        Paragraph("Previous<br/>Month<br/>balance", header_style),
        Paragraph("New<br/>Issues", header_style),
        Paragraph("Issues<br/>resolved", header_style),
        Paragraph("Pending @<br/>end of<br/>Aug-25", header_style),
        Paragraph("Previous<br/>Month<br/>balance", header_style),
        Paragraph("New<br/>Issues", header_style),
        Paragraph("Issues<br/>resolved", header_style),
        Paragraph("Pending @<br/>end of<br/>Aug-25", header_style),
        Paragraph("Previous<br/>Month<br/>balance", header_style),
        Paragraph("New<br/>issues", header_style),
        Paragraph("Issues<br/>resolved", header_style),
        Paragraph("Pending @<br/>end of<br/>Aug-25", header_style),
    ]
 
    data = [row1, row2, row3, row4]
 
    # --- 3. Process Data Rows ---
    total_row_data = None
    image1_data = None
    image2_data = None
    new_issues_text = ""
    resolved_issues_text = ""
    general_note_text = ""
    category_details_text = ""
    extra_note_text = ""
   
    for row in rows:
        # Check if total row
        is_total = str(row[1]).strip().lower() == 'total' if len(row) > 1 and row[1] else False
       
        # Extract only the first 22 columns for table display
        formatted_row = []
        for i in range(22):
            cell_text = row[i] if i < len(row) else ""
           
            if i == 0:  # Sl No
                p = Paragraph(str(cell_text) if cell_text else "", total_style if is_total else cell_center_style)
            elif i == 1:  # Jurisdiction
                p = Paragraph(str(cell_text) if cell_text else "", total_style if is_total else jurisdiction_style)
            else:  # Data columns
                p = Paragraph(str(cell_text) if cell_text else "", total_style if is_total else cell_center_style)
            formatted_row.append(p)
       
        # Extract notes and images from columns 22-28
        if len(row) > 22:
            if row[22]:  # new_issues_this_month
                new_issues_text = str(row[22])
            if row[23]:  # issues_resolved_this_month
                resolved_issues_text = str(row[23])
            if row[24]:  # general_note
                general_note_text = str(row[24])
            if row[25]:  # category_details
                category_details_text = str(row[25])
            if row[26]:  # extra_note
                extra_note_text = str(row[26])
            if len(row) > 27 and row[27] and isinstance(row[27], bytes):  # b_img1
                image1_data = row[27]
            if len(row) > 28 and row[28] and isinstance(row[28], bytes):  # b_img2
                image2_data = row[28]
       
        if is_total:
            total_row_data = formatted_row
        else:
            data.append(formatted_row)
   
    # Add total row at the end
    if total_row_data:
        data.append(total_row_data)
 
    # --- 4. Column Widths ---
    col_widths = [25, 65] + [33]*20  # Sl No + Jurisdiction + 20 data cols
 
    # --- 5. Main Table ---
    table = Table(data, colWidths=col_widths, repeatRows=4)
    table.hAlign = 'CENTER'
 
    # --- 6. Colors ---
    dark_blue = PRIMARY_HEADER_COLOR
    light_blue = SECONDARY_HEADER_COLOR
    light_gray = colors.HexColor('#F0F0F0')
    border_color = colors.black
 
    total_row_index = len(data) - 1
 
    table.setStyle(TableStyle([
        # Spans
        ('SPAN', (0, 0), (-1, 0)),
        ('SPAN', (0, 1), (-1, 1)),
        ('SPAN', (0, 2), (0, 3)),
        ('SPAN', (1, 2), (1, 3)),
        ('SPAN', (2, 2), (5, 2)),
        ('SPAN', (6, 2), (9, 2)),
        ('SPAN', (10, 2), (13, 2)),
        ('SPAN', (14, 2), (17, 2)),
        ('SPAN', (18, 2), (21, 2)),
        # Background
        ('BACKGROUND', (0, 0), (-1, 0), dark_blue),
        ('BACKGROUND', (0, 1), (-1, 1), light_blue),
        ('BACKGROUND', (0, 2), (-1, 3), light_gray),
        ('BACKGROUND', (0, total_row_index), (-1, total_row_index), light_gray),
        # Text color
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('TEXTCOLOR', (0, 1), (-1, 1), colors.black),
        ('TEXTCOLOR', (0, 2), (-1, 3), colors.black),
        # Alignment
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (1, 4), (1, -1), 'LEFT'),
        # Fonts
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, 1), 9),
        ('FONTNAME', (0, 2), (-1, 3), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 2), (-1, 3), 6),
        ('FONTNAME', (0, 4), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 4), (-1, -1), 6),
        ('FONTNAME', (0, total_row_index), (-1, total_row_index), 'Helvetica-Bold'),
        # Borders
        ('BOX', (0, 0), (-1, -1), 1.5, border_color),
        ('GRID', (0, 2), (-1, -1), 0.5, border_color),
        ('LINEBELOW', (0, 1), (-1, 1), 1.2, border_color),
        ('LINEBELOW', (0, 3), (-1, 3), 1.2, border_color),
        ('LINEABOVE', (0, total_row_index), (-1, total_row_index), 1.2, border_color),
        # Padding
        ('TOPPADDING', (0, 0), (-1, 0), 5),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 5),
        ('TOPPADDING', (0, 1), (-1, 1), 3),
        ('BOTTOMPADDING', (0, 1), (-1, 1), 3),
        ('TOPPADDING', (0, 2), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 2), (-1, -1), 2),
        ('LEFTPADDING', (0, 0), (-1, -1), 1),
        ('RIGHTPADDING', (0, 0), (-1, -1), 1),
    ]))
 
    # --- 7. Dynamic Notes Section ---
    notes_data = []
   
    # Row 1: New issues reported this month (full width)
    if new_issues_text:
        notes_data.append([
            Paragraph(f"<b>New issues reported this month:</b><br/>{new_issues_text}", note_style),
            Paragraph("", note_style)
        ])
   
    # Row 2: Issues resolved this month (full width)
    if resolved_issues_text:
        notes_data.append([
            Paragraph(f"<b>Issues resolved this month:</b><br/>{resolved_issues_text}", note_style),
            Paragraph("", note_style)
        ])
   
    # Row 3: Extra note (full width)
    if extra_note_text:
        notes_data.append([
            Paragraph(extra_note_text, note_style),
            Paragraph("", note_style)
        ])
   
    # Row 4: Note header (full width)
    if category_details_text:
        notes_data.append([
            Paragraph("<b>Note</b><br/><b>Details of categories:</b>", note_style),
            Paragraph("", note_style)
        ])
   
    # Row 5+: Category details (each category gets its own row, spanning full width)
    if category_details_text:
        # Split by category if formatted with line breaks or use as-is
        categories = category_details_text.split('\n') if '\n' in category_details_text else [category_details_text]
        for cat in categories:
            if cat.strip():
                notes_data.append([
                    Paragraph(cat.strip(), note_style),
                    Paragraph("", note_style)
                ])
   
    # Create notes table only if there's data
    result = [table]
    if notes_data:
        result.append(Spacer(1, 2))
        notes_table = Table(notes_data, colWidths=[sum(col_widths)/2, sum(col_widths)/2])
       
        # Build style list dynamically
        style_list = [
            ('BOX', (0, 0), (-1, -1), 1.2, border_color),
            ('GRID', (0, 0), (-1, -1), 0.8, border_color),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 4),
            ('RIGHTPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]
       
        # Span rows 2 onwards across both columns (for Note and categories)
        if len(notes_data) > 1:
            for i in range(1, len(notes_data)):
                style_list.append(('SPAN', (0, i), (-1, i)))
       
        notes_table.setStyle(TableStyle(style_list))
        result.append(notes_table)
 
    # --- 8. Images Section ---
    if image1_data or image2_data:
        result.append(Spacer(1, 2))
        image_row = []
       
        if image1_data:
            try:
                img_buffer1 = io.BytesIO(image1_data)
                pdf_img1 = Image(img_buffer1, width=3*inch, height=2*inch)
                image_row.append(pdf_img1)
            except:
                image_row.append(Paragraph("Image 1 not available", note_style))
        else:
            image_row.append(Paragraph("", note_style))
       
        if image2_data:
            try:
                img_buffer2 = io.BytesIO(image2_data)
                pdf_img2 = Image(img_buffer2, width=3*inch, height=2*inch)
                image_row.append(pdf_img2)
            except:
                image_row.append(Paragraph("Image 2 not available", note_style))
        else:
            image_row.append(Paragraph("", note_style))
       
        images_table = Table([image_row], colWidths=[sum(col_widths)/2, sum(col_widths)/2])
        images_table.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 1.2, border_color),
        ('GRID', (0, 0), (-1, -1), 0.8, border_color),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))

        result.append(images_table)
 
    result.append(Spacer(1, 2))
    return result

# this is table 6 end code ----------------------------------------


# This is for tbl_pi_index design(Start table7  Code By Aditya Budkewar)----------------------------------------------------------------------------

def create_pi_index_layout(title, columns, all_db_rows):
    """
    Builds the PDF layout for the Pipeline Integrity Index (Table 7)
    where the image height matches exactly with the left table height dynamically.
    """
    if not all_db_rows:
        return []

    # --- 1. Define Page Widths ---
    total_width = 10.69 * inch  # Total available width
    left_col_width = total_width * 0.70   # 70% for the table
    right_col_width = total_width * 0.30  # 30% for the image

    # --- 2. Styles ---
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('Title', fontName='Helvetica-Bold', fontSize=10, textColor=colors.white, alignment=1)
    header_style = ParagraphStyle('Header', fontName='Helvetica-Bold', fontSize=8, alignment=1, textColor=colors.black)
    cell_style = ParagraphStyle('Cell', fontName='Helvetica', fontSize=8, alignment=0, leading=10, leftIndent=4)
    cell_center_style = ParagraphStyle('CellCenter', fontName='Helvetica', fontSize=8, alignment=1, leading=10)
    total_style_right = ParagraphStyle('TotalRight', fontName='Helvetica-Bold', fontSize=8, alignment=2, rightIndent=4)
    total_style_center = ParagraphStyle('TotalCenter', fontName='Helvetica-Bold', fontSize=8, alignment=1)
    note_style = ParagraphStyle('Note', fontName='Helvetica', fontSize=8, alignment=0, leftIndent=6, spaceBefore=4)
    note_header_style = ParagraphStyle('NoteHeader', fontName='Helvetica-Bold', fontSize=8, alignment=0, leftIndent=0)

    # --- 3. Extract Notes & Image ---
    image_data_raw = None
    note1_text = ""
    note2_text = ""

    if all_db_rows:
        first_row = all_db_rows[0]
        image_data_raw = first_row[11]  # s_img
        note1_text = first_row[9] or ""  # s_note1
        note2_text = first_row[10] or ""  # s_note2

    # --- 4. Build Left Table (Data + Title) ---
    title_text = f"<b>{title} - {session.get('month', '')} {session.get('year', '')}</b>"
    title_table = Table([[Paragraph(title_text, title_style)]], colWidths=[left_col_width])
    title_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#0b5394")),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))

    # --- Main Data Table ---
    table_data = []
    style_commands = [
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('BOX', (0,0), (-1,-1), 1, colors.black),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('ALIGN', (0,0), (-1,0), 'CENTER'),
        ('TOPPADDING', (0,1), (-1,-1), 8),
        ('BOTTOMPADDING', (0,1), (-1,-1), 8),
    ]

    # Column headers
    col_headers = [
        Paragraph(columns[0][1], header_style),
        Paragraph(columns[1][1], header_style),
        Paragraph(columns[2][1], header_style),
        Paragraph(columns[3][1], header_style),
        Paragraph(columns[4][1], header_style),
    ]
    table_data.append(col_headers)

    total_weightage = 0.0
    total_achieved = 0.0

    for row in all_db_rows:
        management_text = str(row[1] or '')
        activity_text = str(row[2] or '')
        weightage_text = str(row[3] or '0')
        achieved_text = str(row[4] or '0')
        remarks_text = str(row[5] or '')

        table_data.append([
            Paragraph(management_text, cell_center_style),
            Paragraph(activity_text, cell_style),
            Paragraph(weightage_text, cell_center_style),
            Paragraph(achieved_text, cell_center_style),
            Paragraph(remarks_text, cell_style),
        ])

        try:
            total_weightage += float(weightage_text)
            total_achieved += float(achieved_text)
        except ValueError:
            pass

    # --- Total Row ---
    total_weightage_formatted = f"{total_weightage:g}"
    total_achieved_formatted = f"{total_achieved:g}"
    table_data.append([
        Paragraph("<b>Total Score</b>", total_style_right),
        '',
        Paragraph(f"<b>{total_weightage_formatted}</b>", total_style_center),
        Paragraph(f"<b>{total_achieved_formatted}</b>", total_style_center),
        ''
    ])
    style_commands.extend([
        ('SPAN', (0, -1), (1, -1)),
        ('ALIGN', (0, -1), (0, -1), 'RIGHT'),
        ('ALIGN', (2, -1), (3, -1), 'CENTER'),
        ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
    ])

    # --- Column widths ---
    col_widths_from_mapping = [c[2] for c in columns]
    scale_factor = left_col_width / sum(col_widths_from_mapping)
    final_col_widths = [w * scale_factor for w in col_widths_from_mapping]

    main_table = Table(table_data, colWidths=final_col_widths, repeatRows=1)
    main_table.setStyle(TableStyle(style_commands))

    # --- Measure total height of the left column ---
    temp_left_column = Table([[title_table], [main_table]], colWidths=[left_col_width])
    temp_left_column.setStyle(TableStyle([
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
    ]))
    _, total_left_height = temp_left_column.wrap(0, 0)

    # --- 5. Build Right Column (Image same height as table) ---
    right_column_elements = []
    if image_data_raw:
        try:
            img_buffer = io.BytesIO(image_data_raw)
            temp_img = Image(img_buffer)

            # Maintain aspect ratio
            img_aspect = temp_img.imageWidth / float(temp_img.imageHeight)
            img_width = total_left_height * img_aspect
            img_height = total_left_height

            # Limit width if needed
            if img_width > right_col_width:
                img_width = right_col_width
                img_height = img_width / img_aspect

            # Reapply exact height match
            img_height = total_left_height

            image_element = Image(img_buffer, width=img_width, height=img_height)
            image_element.hAlign = 'CENTER'
            image_element.vAlign = 'TOP'

            right_column_elements.append(image_element)
        except Exception as e:
            print(f"⚠️ Could not process image for Table 7: {e}")
            right_column_elements.append(Paragraph("Image could not be loaded", cell_style))
    else:
        right_column_elements.append(Paragraph("Image not found", cell_style))

    # --- 6. Combine Left and Right Columns ---
    combined_layout = Table(
        [[ [title_table, main_table], right_column_elements ]],
        colWidths=[left_col_width, right_col_width]
    )
    combined_layout.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ('BOX', (0,0), (-1,-1), 1, colors.black),
    ]))

    # --- 7. Notes Section ---
    notes_elements = [Paragraph("NOTES:", note_header_style)]
    if note1_text:
        notes_elements.append(Paragraph(note1_text, note_style))
    if note2_text:
        notes_elements.append(Paragraph(note2_text, note_style))

    notes_table = Table([[notes_elements]], colWidths=[total_width])
    notes_table.setStyle(TableStyle([
        ('BOX', (0,0), (-1,-1), 1, colors.black),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))

    # --- 8. Return Final Layout ---
    return [KeepTogether(combined_layout), Spacer(1, 6), KeepTogether(notes_table)]

# (End For Table7-Aditya Budkewar)----------------------------------------------------------------------------------------------------


# this is table 8 code start aniket -------------------------------

def create_pipeline_patrolling_table(title, columns, rows, month, year):
    # ---------------- Styles ----------------
    main_title_style = ParagraphStyle('MainTitle', fontName='Helvetica-Bold', fontSize=12,
                                      textColor=colors.white, alignment=1, leading=14)
    header_style = ParagraphStyle('Header', fontName='Helvetica-Bold', fontSize=9,
                                  textColor=colors.black, alignment=1)
    cell_style = ParagraphStyle('Cell', fontName='Helvetica', fontSize=8, alignment=1, leading=10)
    remark_cell_style = ParagraphStyle('RemarkCell', fontName='Helvetica', fontSize=8, alignment=0, leading=10)
    total_style = ParagraphStyle('Total', fontName='Helvetica-Bold', fontSize=9, alignment=1)

    # ---------------- Title ----------------
    month_short = (month[:3] if month else '')
    title_text = f"Pipeline Patrolling Summary - {month_short}-{year}<br/>(Pre Monsoon Linewalk Yr. {year})"
    title_paragraph = Paragraph(title_text, main_title_style)

    # ---------------- Columns & widths ----------------
    filtered_columns = [col for col in columns if col[1].lower() not in
                        ['total', 'completed km total', 'line walk total', 'heading']]
    header_labels = [str(col[1]) for col in filtered_columns]
    column_headers = [Paragraph(col[1], header_style) for col in filtered_columns]
    original_widths = [float(col[2]) for col in filtered_columns]
    ncols = len(filtered_columns)

    # ---------------- Fit into landscape A4 ----------------
    page_width, _ = landscape(A4)
    left_margin = page_width * 0.05
    right_margin = page_width * 0.05
    usable_width = page_width - (left_margin + right_margin)
    total_original_width = sum(original_widths) if original_widths else usable_width
    scale_factor = usable_width / total_original_width if total_original_width > usable_width else 1.0
    col_widths = [max(30, w * scale_factor) for w in original_widths]

    # ---------------- Data structure ----------------
    data = [[title_paragraph] + [None] * (ncols - 1)]
    data.append(column_headers)
    totals = [0.0] * ncols

    # ---------------- Helper function ----------------
    def parse_numeric(val):
        if val is None:
            raise ValueError
        s = str(val).strip().replace(',', '')
        if s == '':
            raise ValueError
        if '%' in s:
            s = s.replace('%', '')
        return float(s)

    # ---------------- Identify column indexes ----------------
    total_km_idx = completed_km_idx = percent_idx = None
    for i, h in enumerate(header_labels):
        name = h.lower().strip()
        if "total" in name and "km" in name:
            total_km_idx = i
        elif "completed" in name and "km" in name:
            completed_km_idx = i
        elif "%" in name or "line walk" in name:
            percent_idx = i

    # ---------------- Fill table rows ----------------
    for row in rows:
        r = list(row)
        if len(r) < ncols:
            r += [''] * (ncols - len(r))
        elif len(r) > ncols:
            r = r[:ncols]

        # Auto-calculate Line Walk % Completed
        if total_km_idx is not None and completed_km_idx is not None and percent_idx is not None:
            try:
                total_val = parse_numeric(r[total_km_idx])
                completed_val = parse_numeric(r[completed_km_idx])
                if total_val > 0:
                    r[percent_idx] = f"{round((completed_val / total_val) * 100, 2)}%"
            except Exception:
                pass

        formatted = []
        for i, cell in enumerate(r):
            # Add up totals for numeric columns
            try:
                val = parse_numeric(cell)
                if i == total_km_idx:
                    totals[total_km_idx] += val
                elif i == completed_km_idx:
                    totals[completed_km_idx] += val
            except Exception:
                pass

            # Format cell text
            if i == ncols - 1:
                formatted.append(Paragraph(str(cell), remark_cell_style))
            else:
                formatted.append(Paragraph(str(cell), cell_style))
        data.append(formatted)

    # ---------------- Total Row ----------------
    total_row = [Paragraph("", total_style) for _ in range(ncols)]
    total_row[0] = Paragraph("Total", total_style)

    # Add totals for Total KM and Completed KM
    if total_km_idx is not None:
        total_row[total_km_idx] = Paragraph(str(round(totals[total_km_idx], 2)), total_style)
    if completed_km_idx is not None:
        total_row[completed_km_idx] = Paragraph(str(round(totals[completed_km_idx], 2)), total_style)

    # Calculate overall Line Walk % Completed
    if percent_idx is not None and total_km_idx is not None and completed_km_idx is not None:
        if totals[total_km_idx] > 0:
            percent_val = (totals[completed_km_idx] / totals[total_km_idx]) * 100
            total_row[percent_idx] = Paragraph(f"{round(percent_val, 2)}%", total_style)

    data.append(total_row)

    # ---------------- Table Styling ----------------
    table = Table(data, colWidths=col_widths, repeatRows=2)
    table.hAlign = 'CENTER'
    table.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 0.7, colors.black),
        ('BOX', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('SPAN', (0, 0), (-1, 0)),
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_HEADER_COLOR),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('TOPPADDING', (0, 0), (-1, 0), 8),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor('#D9D9D9')),
        ('ALIGN', (0, 1), (-1, 1), 'CENTER'),
        ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, 1), 9),
        ('TOPPADDING', (0, 1), (-1, 1), 4),
        ('BOTTOMPADDING', (0, 1), (-1, 1), 4),
        ('BACKGROUND', (0, 2), (-1, -2), colors.white),
        ('ALIGN', (0, 2), (-2, -2), 'CENTER'),
        ('ALIGN', (-1, 2), (-1, -2), 'LEFT'),
        ('FONTNAME', (0, 2), (-1, -2), 'Helvetica'),
        ('FONTSIZE', (0, 2), (-1, -2), 8),
        ('TOPPADDING', (0, 2), (-1, -2), 3),
        ('BOTTOMPADDING', (0, 2), (-1, -2), 3),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#D9D9D9')),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('ALIGN', (0, -1), (-1, -1), 'CENTER'),
        ('FONTSIZE', (0, -1), (-1, -1), 9),
        ('TOPPADDING', (0, -1), (-1, -1), 5),
        ('BOTTOMPADDING', (0, -1), (-1, -1), 5),
        ('ALIGN', (0, 2), (0, -1), 'CENTER'),
        ('ALIGN', (1, 2), (2, -1), 'CENTER'),
        ('ALIGN', (3, 2), (7, -1), 'CENTER'),
    ]))

    return [table, Spacer(1, 12)]

# this is table 8 end code ----------------------------------------


# (Start For Table9-Aditya Budkewar)--------------------------------------------------------------------------------------------------
 
def create_imp_monitoring_table(title, columns, rows):
    """
    Creates the specially designed PDF section for Integrity Management Monitoring (Table 9).
    """
    if not rows:
        return []
 
    elements = []
   
    # --- 1. Create the Main Blue Title Bar ---
    header_style = ParagraphStyle('Header', fontName='Helvetica-Bold', fontSize=10, textColor=colors.white, alignment=0) # Left-aligned
    title_text = f"<b>{title} as on {session.get('month', '')}-{session.get('year', '')}</b>"
    title_table = Table([[Paragraph(title_text, header_style)]], colWidths=[10.76*inch])
    title_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), PRIMARY_HEADER_COLOR),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6), ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    elements.append(title_table)
 
    # --- 2. Build the Main Table Data ---
    table_data = []
   
    # Use Paragraphs for headers to allow text wrapping
    header_p_style = ParagraphStyle('header_p', fontName='Helvetica-Bold', fontSize=8, alignment=1)
    col_headers = [Paragraph(col[1], header_p_style) for col in columns]
    table_data.append(col_headers)
 
    # Use Paragraphs for data cells to allow wrapping and alignment
    cell_p_style = ParagraphStyle('cell_p', fontName='Helvetica', fontSize=8, alignment=0) # Left-aligned
    for row in rows:
        table_data.append([Paragraph(str(cell), cell_p_style) for cell in row])
       
    # --- 3. Create and Style the Table ---
    col_widths = [col[2] for col in columns]
    main_table = Table(table_data, colWidths=col_widths, repeatRows=1)
   
    main_table.setStyle(TableStyle([
        # General Styles
        ('GRID', (0,0), (-1,-1), 1, colors.black),
        ('BOX', (0,0), (-1,-1), 1, colors.black),
        ('VALIGN', (0,0), (-1,-1), 'TOP'), # Align all text to the top of the cell
        ('LEFTPADDING', (0,0), (-1,-1), 4),
        ('RIGHTPADDING', (0,0), (-1,-1), 4),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
 
        # Header Row Style
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
 
        # Alternating Row Colors (starting from the first data row)
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f2f2f2")]),
    ]))
    elements.append(main_table)
           
    return elements
 
# (End For Table9-Aditya Budkewar)----------------------------------------------------------------------------------------


#(---------------------Code Start For Table 11 By Aditya)-----------
 
def create_pa_program_layout(title, columns, all_db_rows):
    """
    Creates the complex PDF layout for Public Awareness Program (Table 11),
    placing the images in a separate section at the bottom (same as tracking issues layout),
    and calculating BOTH total rows live from the data.
    """
    if not all_db_rows:
        return []

    # --- 1. Styles ---
    title_style = ParagraphStyle('Title', fontName='Helvetica-Bold', fontSize=10, textColor=colors.white, alignment=1)
    header_style = ParagraphStyle('Header', fontName='Helvetica-Bold', fontSize=7, alignment=1)
    cell_style = ParagraphStyle('Cell', fontName='Helvetica', fontSize=7, alignment=1, leading=9)
    category_cell_style = ParagraphStyle('CategoryCell', fontName='Helvetica', fontSize=7, alignment=0, leading=9, leftIndent=4)
    total_cell_style = ParagraphStyle('TotalCell', fontName='Helvetica-Bold', fontSize=7, alignment=1)
    total_text_style = ParagraphStyle('TotalText', fontName='Helvetica-Bold', fontSize=7, alignment=2, rightIndent=4)

    # --- 2. Title Bar ---
    total_table_width = sum(c[2] for c in columns)
    title_text = f"<b>{title} - {session.get('month', '')} {session.get('year', '')}</b>"
    title_table = Table([[Paragraph(title_text, title_style)]], colWidths=[total_table_width])
    title_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#0066CC")),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('BOX', (0, 0), (-1, -1), 1, colors.black),
    ]))

    # --- 3. Table Data Setup ---
    table_data = []
    style_commands = [
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('BOX', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BACKGROUND', (0, 0), (-1, 1), colors.lightgrey),
        ('ALIGN', (1, 0), (-1, 1), 'CENTER'),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ('LEFTPADDING', (0, 0), (-1, -1), 3),
        ('RIGHTPADDING', (0, 0), (-1, -1), 3),
        ('SPAN', (0, 0), (0, 1)),
        ('SPAN', (1, 0), (2, 0)), ('SPAN', (3, 0), (4, 0)), ('SPAN', (5, 0), (6, 0)),
        ('SPAN', (7, 0), (8, 0)), ('SPAN', (9, 0), (10, 0)), ('SPAN', (11, 0), (12, 0)),
        ('SPAN', (13, 0), (14, 0)), ('SPAN', (15, 0), (16, 0)), ('SPAN', (17, 0), (18, 0)),
        ('SPAN', (19, 0), (20, 0)),
    ]

    # --- Header Rows ---
    header_row1 = [Paragraph(columns[0][1], header_style)]
    for i in range(1, 11):
        header_row1.extend([Paragraph(f"<b>CS{i:02d}</b>", header_style), ''])
    table_data.append(header_row1)

    header_row2 = ['']
    for _ in range(10):
        header_row2.extend([Paragraph("Schedule", header_style), Paragraph("Status", header_style)])
    table_data.append(header_row2)

    # --- 4. Data Rows ---
    column_sums = [0.0] * 20
    grand_total_schedule = 0.0
    grand_total_status = 0.0

    for row in all_db_rows:
        data_row = [Paragraph(str(row[3] or ''), category_cell_style)]
        for i in range(4, 24):
            val_str = str(row[i] or '0')
            data_row.append(Paragraph(val_str, cell_style))
            try:
                val_num = float(val_str)
                column_sums[i - 4] += val_num
                if (i - 4) % 2 == 0:
                    grand_total_schedule += val_num
                else:
                    grand_total_status += val_num
            except (ValueError, TypeError):
                pass
        table_data.append(data_row)

    # --- 5. TOTAL Row ---
    total_row = [Paragraph("<b>TOTAL</b>", total_text_style)]
    for s in column_sums:
        total_row.append(Paragraph(f"{s:g}", total_cell_style))
    table_data.append(total_row)

    # --- 6. TOTAL’S Row (only one total cell after label) ---
    final_grand_total = sum(column_sums)
    totals_row = [
        Paragraph("<b>TOTAL'S</b>", total_text_style),
        Paragraph(f"{final_grand_total:g}", total_cell_style),
    ]
    # Fill rest of columns with blanks
    totals_row.extend([''] * (len(columns) - len(totals_row)))
    table_data.append(totals_row)

    # --- Style the last TOTAL’S row (background + alignment) ---
    style_commands.extend([
        ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),   # restore color
        ('ALIGN', (1, -1), (1, -1), 'CENTER'),                 # total value centered
        ('SPAN', (2, -1), (-1, -1)),                           # span remaining empty cells
        ('GRID', (0, -1), (-1, -1), 0.5, colors.black),
    ])

    # --- 7. Build Main Table ---
    col_widths = [col[2] for col in columns]
    main_table = Table(table_data, colWidths=col_widths, repeatRows=2)
    main_table.setStyle(TableStyle(style_commands))

    # --- 8. Image Section (same as tracking issues) ---
    image1_data = all_db_rows[0][27] if len(all_db_rows[0]) > 27 else None
    image2_data = all_db_rows[0][28] if len(all_db_rows[0]) > 28 else None
    elements = [title_table, main_table]

    if image1_data or image2_data:
        elements.append(Spacer(1, 4))
        border_color = colors.black
        total_width = sum(c[2] for c in columns)
        half_width = total_width / 2
        img_width = half_width - 10
        img_height = 2.0 * inch

        image_row = []

        # --- Image 1 ---
        if image1_data:
            try:
                img_buf1 = io.BytesIO(image1_data)
                pdf_img1 = Image(img_buf1, width=img_width, height=img_height)
                pdf_img1.hAlign = 'CENTER'
                image_row.append(pdf_img1)
            except Exception:
                image_row.append(Paragraph("Image 1 not available", cell_style))
        else:
            image_row.append(Paragraph("", cell_style))

        # --- Image 2 ---
        if image2_data:
            try:
                img_buf2 = io.BytesIO(image2_data)
                pdf_img2 = Image(img_buf2, width=img_width, height=img_height)
                pdf_img2.hAlign = 'CENTER'
                image_row.append(pdf_img2)
            except Exception:
                image_row.append(Paragraph("Image 2 not available", cell_style))
        else:
            image_row.append(Paragraph("", cell_style))

        # --- Image Table ---
        images_table = Table([image_row], colWidths=[half_width, half_width])
        images_table.setStyle(TableStyle([
            ('BOX', (0, 0), (-1, -1), 1.2, border_color),
            ('GRID', (0, 0), (-1, -1), 0.8, border_color),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))

        elements.append(images_table)
        elements.append(Spacer(1, 2))

    # --- 9. Return all elements ---
    return elements

#(-----------------------------Code End Table-11-------------------------------------------------------------------


# this is table 12 code start aniket ------------------------------

def create_departmental_kpi_table(title, columns, rows, available_width=None):

    # --- Define styles ---
    header_style = ParagraphStyle(
        name='HeaderStyle',
        fontName='Helvetica-Bold',
        fontSize=8,
        alignment=1,
        textColor=colors.white,
        leading=10
    )

    cell_style = ParagraphStyle(
        name='CellStyle',
        fontName='Helvetica',
        fontSize=7,
        alignment=1,
        textColor=colors.black,
        leading=9
    )

    objective_style = ParagraphStyle(
        name='ObjectiveStyle',
        fontName='Helvetica',
        fontSize=7,
        alignment=0,
        textColor=colors.black,
        leading=9,
        leftIndent=2,
        rightIndent=2
    )

    parameter_style = ParagraphStyle(
        name='ParameterStyle',
        fontName='Helvetica',
        fontSize=7,
        alignment=0,
        textColor=colors.black,
        leading=9,
        leftIndent=2,
        rightIndent=2
    )

    # --- Apply 10% horizontal margin ---
    if available_width:
        inner_width = available_width * 0.8   # 80% usable width
        left_margin = available_width * 0.1   # 10% margin on each side

        # Define proportional column widths based on inner_width
        col_widths = [
            inner_width * 0.04,   # S.No
            inner_width * 0.16,   # Objective
            inner_width * 0.16,   # Parameter
            inner_width * 0.08,   # Targets
        ] + [inner_width * 0.0467] * 12       # Months (12 × 4.67%)
    else:
        col_widths = [col[2] for col in columns]
        left_margin = 0

    # --- Build header row ---
    headers = [Paragraph(col[1], header_style) for col in columns]
    data = [headers]

    # --- Build data rows ---
    for row in rows:
        row_cells = []
        for idx, cell in enumerate(row):
            if cell is None:
                cell = ""
            if idx == 1:
                p = Paragraph(str(cell), objective_style)
            elif idx == 2:
                p = Paragraph(str(cell), parameter_style)
            else:
                p = Paragraph(str(cell), cell_style)
            row_cells.append(p)
        data.append(row_cells)

    # --- Create Table ---
    table = Table(
        data,
        colWidths=col_widths,
        repeatRows=1,
        hAlign='CENTER',     # Center the table (respects margin visually)
    )

    # --- Table Style ---
    table_style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0066CC')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('VALIGN', (0, 0), (-1, 0), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BOX', (0, 0), (-1, -1), 1, colors.black),
        ('ALIGN', (0, 1), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 1), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 2),
        ('RIGHTPADDING', (0, 0), (-1, -1), 2),
        ('ALIGN', (1, 1), (1, -1), 'LEFT'),
        ('ALIGN', (2, 1), (2, -1), 'LEFT'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 7),
    ])
    table.setStyle(table_style)

    # --- Title ---
    title_paragraph = Paragraph(
        "<b>Pipeline Infrastructure Limited</b><br/><b>Major Departmental KPI-2025-26</b>",
        ParagraphStyle(
            name='TableTitle',
            fontSize=12,
            fontName='Helvetica-Bold',
            textColor=colors.HexColor("#000000"),
            alignment=1,
            spaceAfter=8,
            spaceBefore=6
        )
    )

    # --- Add spacers and margins visually ---
    return [
        Spacer(1, 10),
        title_paragraph,
        Spacer(1, 10),
        table,
        Spacer(1, 10)
    ]

# this is end code of table 12 ------------------------------------

  
# this is table 13 code start aniket ------------------------------

def create_guard_tracking_table(title, columns, rows):
    # Style for the table header
    header_style = ParagraphStyle(
        name='GuardHeader',
        fontName='Helvetica-Bold',
        fontSize=9,
        alignment=1,  # Center aligned
        textColor=colors.white
    )

    # Style for most data cells (center aligned)
    cell_center_style = ParagraphStyle(
        name='GuardCellCenter',
        fontName='Helvetica',
        fontSize=8,
        alignment=1,  # Center aligned
        leading=10,
    )

    # Style for the 'Remark' column (left aligned)
    cell_left_style = ParagraphStyle(
        name='GuardCellLeft',
        fontName='Helvetica',
        fontSize=8,
        alignment=0,  # Left aligned
        leading=10,
    )

    # --- 2. Prepare table data with Paragraph objects ---

    # Create the header row using the header_style
    headers = [Paragraph(col[1], header_style) for col in columns]
    col_widths = [col[2] for col in columns] # Get column widths from mapping
    
    # Initialize data list with the formatted headers
    data = [headers]

    # Process each row of data from the database
    for row in rows:
        formatted_row = []
        # Loop through each cell in the row
        for i, cell_text in enumerate(row):
            # The last column ('Remark') should be left-aligned
            if i == len(row) - 1:
                p = Paragraph(str(cell_text) if cell_text is not None else "", cell_left_style)
            # All other columns should be center-aligned
            else:
                p = Paragraph(str(cell_text) if cell_text is not None else "", cell_center_style)
            formatted_row.append(p)
        data.append(formatted_row)

    # --- 3. Create the Table object ---
    table = Table(data, colWidths=col_widths, repeatRows=1)

    # --- 4. Define the TableStyle ---
    
    # Define the custom background colors from the image
    beige_color = colors.HexColor('#FEF2E6') # For 'TLP Covered' and '% Covered' columns
    pink_color = colors.HexColor('#FCE8E7')   # For 'TLP not covered' column
    header_color = colors.HexColor('#0066CC') # Header background color

    table.setStyle(TableStyle([
        # Header Styles
        ('BACKGROUND', (0, 0), (-1, 0), header_color),
        ('VALIGN', (0, 0), (-1, 0), 'MIDDLE'), # Vertical alignment for header
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),

        # General Table Styles
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey), # Light grey grid lines
        ('BOX', (0, 0), (-1, -1), 1, colors.black),  # Black border around the table
        ('VALIGN', (0, 1), (-1, -1), 'TOP'), # Top-align data for better text wrapping
        
        # Column-specific background colors (applies from the first data row to the last)
        ('BACKGROUND', (1, 1), (1, -1), beige_color),    # 'TLP Covered' column
        ('BACKGROUND', (2, 1), (2, -1), pink_color),     # 'TLP not covered' column
        ('BACKGROUND', (4, 1), (4, -1), beige_color),    # '% Covered' column
        
        # Padding for all cells
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
    ]))

    # --- 5. Return all elements to be drawn on the PDF ---
    # Follows the standard pattern of Title, Spacer, Table, Spacer
    return [Paragraph(title, title_style), Spacer(1, 6), table, Spacer(1, 10)]

# this is end code of table 13 ------------------------------------


# this is table 14 code start aniket ------------------------------

def create_moisture_table(title, columns, rows):

    # ---- Footer Style ----
    footer_style = ParagraphStyle(
        'Footer',
        fontName='Helvetica',
        fontSize=7,
        alignment=0,
        textColor=colors.white,
        leading=9
    )

    # ---- Colors ----
    dark_blue = colors.HexColor('#0066CC')
    medium_blue = colors.HexColor('#0066CC')
    light_blue = colors.HexColor('#0066CC')
    border_color = colors.HexColor("#000000")  # Pure black border

    # ---- Headers ----
    header1 = ['Date', 'CS01 CTM 1', '', 'CS01 CTM 3', '', 'Shell Mora', '',
               'GAIL Oduru', '', 'ONGC M-98/2', '',
               'ONGC M-98/2 Field-2', '', 'ONGC M-HPHT Field', '']

    header2 = ['', 'Moisture', 'CO2',
               'Moisture', 'CO2',
               'Water\nDew\nPoint', 'CO2',
               'Water\nDew\nPoint', 'CO2',
               'Water\nDew\nPoint', 'CO2',
               'Water\nDew\nPoint', 'CO2',
               'Moisture', 'CO2']

    header3 = ['', 'ppm', 'Mol%',
               'ppm', 'Mol%',
               '(°C)', 'Mol%',
               '(°C)', 'Mol%',
               '(°C)', 'Mol%',
               '(°C)', 'Mol%',
               'ppm', 'Mol%']

    note_row1 = ['', 'Gas quality specifications as per NGPL Access Code', '', '', '', '', '', '', '', '', '', '', '', '', '']
    note_row2 = ['', 'Water dew pt (Degree Celsius, max): 0 °C', '', '', '', '', '', '', '', '', '', '', '', '', '']
    note_row3 = ['', 'CO2: 1.0 mol% - 6 mol% for CO2', '', '', '', '', '', '', '', '', '', '', '', '', '']

    # ---- Prepare Data Rows ----
    data_rows = []
    for row in rows:
        row_data = [str(cell) if cell is not None else '' for cell in row]
        while len(row_data) < 15:
            row_data.append('')
        data_rows.append(row_data[:15])


    # ---- Calculate Average Row ----
    if data_rows:
        # 🧮 Calculate average for numeric columns
        averages = []
        for i in range(15):
            if i == 0:
                averages.append('Avg')
            else:
                values = []
                for row in data_rows:
                    try:
                        val = float(row[i])
                        values.append(val)
                    except (ValueError, TypeError):
                        pass
                avg_val = round(sum(values) / len(values), 2) if values else ''
                averages.append(str(avg_val))

        # ✅ Append Average row
        data_rows.append(averages)

        # ✅ Check if Deg C row already exists
        deg_c_from_data = next((r for r in rows if str(r[0]).strip().lower() == "deg c"), None)
        if deg_c_from_data:
            # Convert to list and pad to 15 columns
            deg_c_row = [str(cell) if cell is not None else '' for cell in deg_c_from_data]
            while len(deg_c_row) < 15:
                deg_c_row.append('')
            data_rows.append(deg_c_row[:15])
        else:
            # Fallback if no Deg C data provided
            deg_c_row = ['Deg C'] + [''] * 14
            data_rows.append(deg_c_row)


    # ---- Combine All Rows ----
    table_data = [header1, header2, header3, note_row1, note_row2, note_row3] + data_rows

    # ---- Column Widths ----
    col_widths = [0.84 * inch] + [0.66 * inch] * 14

    # ---- Create Table ----
    table = Table(table_data, colWidths=col_widths, repeatRows=6)
    table.hAlign = 'CENTER'

    # ---- Table Style ----
    table.setStyle(TableStyle([

        # ========== SPANNING ==========
        ('SPAN', (0, 0), (0, 5)),
        ('SPAN', (1, 0), (2, 0)), ('SPAN', (3, 0), (4, 0)), ('SPAN', (5, 0), (6, 0)),
        ('SPAN', (7, 0), (8, 0)), ('SPAN', (9, 0), (10, 0)), ('SPAN', (11, 0), (12, 0)), ('SPAN', (13, 0), (14, 0)),
        ('SPAN', (1, 3), (14, 3)), ('SPAN', (1, 4), (14, 4)), ('SPAN', (1, 5), (14, 5)),

        # ========== COLORS ==========
        ('BACKGROUND', (0, 0), (-1, 0), dark_blue),
        ('BACKGROUND', (0, 1), (-1, 1), medium_blue),
        ('BACKGROUND', (0, 2), (-1, 2), light_blue),
        ('BACKGROUND', (0, 3), (-1, 5), dark_blue),
        ('TEXTCOLOR', (0, 0), (-1, 5), colors.white),

        # ========== ALIGNMENT ==========
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (1, 3), (14, 5), 'LEFT'),

        # ========== FONTS ==========
        ('FONTNAME', (0, 0), (-1, 2), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (0, 5), 10),
        ('FONTSIZE', (1, 0), (-1, 0), 9),
        ('FONTSIZE', (1, 1), (-1, 1), 8),
        ('FONTSIZE', (1, 2), (-1, 2), 8),
        ('FONTNAME', (1, 3), (14, 5), 'Helvetica'),
        ('FONTSIZE', (1, 3), (14, 5), 7),
        ('FONTNAME', (0, 6), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 6), (-1, -1), 8),

        # ========== HEADER BORDER (Black Outline) ==========
        ('BOX', (0, 0), (-1, 5), 2, border_color),
        ('GRID', (0, 0), (-1, 5), 1, border_color),

        # ========== BODY BORDER ==========
        ('BOX', (0, 6), (-1, -1), 2, border_color),
        ('GRID', (0, 6), (-1, -1), 1, border_color),

        # ========== AVG ROW STYLE ==========
        ('BACKGROUND', (0, -2), (-1, -2), colors.lightgrey),
        ('FONTNAME', (0, -2), (-1, -2), 'Helvetica-Bold'),
        ('TEXTCOLOR', (0, -2), (-1, -2), colors.black),

        # ========== DEG C ROW STYLE ==========
        ('BACKGROUND', (0, -1), (-1, -1), colors.whitesmoke),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('ALIGN', (0, -1), (-1, -1), 'CENTER'),

        # ========== PADDING ==========
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))

    # ---- Return ----
    return [table]

# this is end code of table 14 ------------------------------------


# this is table 15 code start aniket ------------------------------

def create_gas_quality_report_table(title, columns, rows):

    # --- Define styles ---
    header_style = ParagraphStyle(
        name='HeaderStyle',
        fontName='Helvetica-Bold',
        fontSize=9,
        alignment=1,
        textColor=colors.white
    )

    cell_style = ParagraphStyle(
        name='CellStyle',
        fontName='Helvetica',
        fontSize=8,
        alignment=1,
        textColor=colors.black
    )

    avg_style = ParagraphStyle(
        name='AvgStyle',
        fontName='Helvetica-Bold',
        fontSize=8,
        alignment=1,
        textColor=colors.white
    )

    # --- Build header row ---
    headers = [Paragraph(col[1], header_style) for col in columns]
    col_widths = [col[2] for col in columns]
    data = [headers]

    # --- Initialize accumulators for averaging ---
    # Assuming column structure: [Gas Source, Water dew pt, CO2]
    water_dew_sum = 0
    co2_sum = 0
    count = 0

    # --- Build data rows and calculate sums ---
    for row in rows:
        row_cells = []
        
        # Skip if this is already an average row from database
        is_existing_avg = "Average" in str(row[0]) or "average" in str(row[0])
        
        if not is_existing_avg:
            # Calculate sums for numeric columns
            try:
                # Column 1: Water dew pt (index 1)
                if len(row) > 1 and row[1] is not None and str(row[1]).strip():
                    water_dew_sum += float(str(row[1]).replace(',', '').strip())
                
                # Column 2: CO2 (index 2)
                if len(row) > 2 and row[2] is not None and str(row[2]).strip():
                    co2_sum += float(str(row[2]).replace(',', '').replace('%', '').strip())
                
                count += 1
            except (ValueError, AttributeError):
                pass  # Skip non-numeric values
        
        # Format the row cells
        for idx, cell in enumerate(row):
            if cell is None:
                cell = ""

            if is_existing_avg:
                p = Paragraph(str(cell), avg_style)
            elif idx == 0:  # Gas Source column
                p = Paragraph(str(cell), ParagraphStyle(
                    name='GasSourceStyle',
                    fontName='Helvetica-Bold',
                    fontSize=8,
                    alignment=1,
                    textColor=colors.white
                ))
            else:
                p = Paragraph(str(cell), cell_style)
            row_cells.append(p)
        
        # Only add non-average rows from database
        if not is_existing_avg:
            data.append(row_cells)

    # --- Calculate averages with 3 decimal places ---
    if count > 0:
        water_dew_avg = f"{water_dew_sum / count:.3f}"
        co2_avg = f"{co2_sum / count:.3f}"
    else:
        water_dew_avg = "0.000"
        co2_avg = "0.000"

    # --- Add Average row ---
    avg_row = []
    for idx, col in enumerate(columns):
        if idx == 0:  # Gas Source column
            p = Paragraph("<b>Average</b>", avg_style)
        elif idx == 1:  # Water dew pt column
            p = Paragraph(f"<b>{water_dew_avg}</b>", avg_style)
        elif idx == 2:  # CO2 column
            p = Paragraph(f"<b>{co2_avg}</b>", avg_style)
        else:
            p = Paragraph("", avg_style)
        avg_row.append(p)
    
    data.append(avg_row)

    # --- Create Table ---
    table = Table(data, colWidths=col_widths, repeatRows=1)

    # --- Table Style ---
    table_style = TableStyle([
        # Header row
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0066CC')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('VALIGN', (0, 0), (-1, 0), 'MIDDLE'),

        # Grid + borders
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BOX', (0, 0), (-1, -1), 1, colors.black),

        # Column-specific
        ('ALIGN', (0, 1), (0, -1), 'CENTER'),
        ('ALIGN', (1, 1), (-1, -1), 'CENTER'),

        # Padding
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),

        # Gas Source column (blue background)
        ('BACKGROUND', (0, 1), (0, -1), colors.HexColor('#0066CC')),
        ('TEXTCOLOR', (0, 1), (0, -1), colors.white),

        # Average row (blue background, white text)
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#0066CC')),
        ('TEXTCOLOR', (0, -1), (-1, -1), colors.white),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
    ])

    table.setStyle(table_style)

    # --- Title + Table ---
    title_paragraph = Paragraph(
        "<b>Pipeline Infrastructure Limited Moisture and CO2 Values (Gas Quality Report)</b>",
        ParagraphStyle(
            name='TableTitle',
            fontSize=12,
            fontName='Helvetica-Bold',
            textColor=colors.HexColor("#2c3e50"),
            alignment=1,
            spaceAfter=6
        )
    )

    return [title_paragraph, Spacer(1, 6), table, Spacer(1, 10)]

# this is end code of table 15 ------------------------------------

 
# This is for tbl_summary design(table2  Code By Aditya Budkewar)-------------------------------------------------------------------------------

def create_summary_table(title, columns, rows):
    """
    Creates the final, correctly styled table for the Executive Summary (Table 2)
    with a combined header block, correct text colors, and a,b,c formatting.
    """
    # --- 1. Define all necessary styles ---
    title_style = ParagraphStyle('TitleText', parent=styles['h1'], fontSize=12, textColor=colors.white, alignment=1)
    sub_header_style = ParagraphStyle('SubHeaderText', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=9, textColor=colors.black, alignment=1)
    sr_no_cell_style = ParagraphStyle('SrNoCell', parent=styles['Normal'], fontSize=8, textColor=colors.black, alignment=1)
    desc_title_style = ParagraphStyle('DescTitle', fontName='Helvetica-Bold', fontSize=8, textColor=colors.black, leftIndent=6)
    desc_body_style = ParagraphStyle('DescBody', fontName='Helvetica', fontSize=8, textColor=colors.black, leftIndent=12)
 
    # --- 2. Build the table data structure ---
    header_data1 = [Paragraph(title, title_style), '']
    header_data2 = [Paragraph('Sr. No.', sub_header_style), Paragraph('Description', sub_header_style)]
    table_data = [header_data1, header_data2]
 
    sub_item_counter = 0
    for row_data in rows:
        sr_no = str(row_data[0]) if row_data[0] is not None else ""
        description = str(row_data[1]) if row_data[1] is not None else ""
 
        if '.' in sr_no:
            sub_item_counter += 1
            display_sr_no = chr(96 + sub_item_counter)
            desc_cell = Paragraph(description, desc_body_style)
        else:
            sub_item_counter = 0
            display_sr_no = sr_no
            desc_cell = Paragraph(description, desc_title_style)
 
        sr_no_cell = Paragraph(display_sr_no, sr_no_cell_style)
        table_data.append([sr_no_cell, desc_cell])
           
    # --- 3. Create and style the final table ---
    # --- THIS IS THE FIX: The width of the second column has been increased ---
    content_table = Table(table_data, colWidths=[0.7 * inch, 10.4 * inch], repeatRows=2)
 
    style = TableStyle([
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('BOX', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 5), ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 5), ('RIGHTPADDING', (0,0), (-1,-1), 5),
        ('SPAN', (0, 0), (1, 0)),
        ('BACKGROUND', (0, 0), (1, 0), colors.HexColor('#0066CC')),
        ('BACKGROUND', (0, 1), (1, 1), colors.lightgrey),
    ])
    content_table.setStyle(style)
 
    return [content_table]

#(table2  Code End By Aditya Budkewar)-----------------------------------------------------------------------------------------------------------------------------

 

   
 # This is for Pipeline Infrastructure Limited (PIL) design(table1 design)

def build_complete_table1(n_reciptno, month, year):
    """
    Builds the entire Table 1 section as a single, complex table to match the target design,
    fixing extra footer data and increasing title row height.
    """
    # 1. --- Fetch all necessary data first ---
    column_names = [col[0] for col in TABLES[0][2]]
    rows = fetch_table_data("tbl_monthly_report", column_names, n_reciptno)
    prepared_by_val, issued_by_val, as_on_val, issue_date_val = fetch_footer_details(n_reciptno)
    total_sheets = len(rows)
 
    # 2. --- Define all the text styles we will need ---
    style_white_bold_center = ParagraphStyle('style_white_bold_center', alignment=1, fontName='Helvetica-Bold', textColor=colors.white)
    style_grey_bold_center = ParagraphStyle('style_grey_bold_center', alignment=1, fontName='Helvetica-Bold', textColor=colors.black, fontSize=9)
    
    # CHANGED: Footer styles now use BLACK text color instead of white
    style_blue_bold_left = ParagraphStyle('style_blue_bold_left', fontName='Helvetica-Bold', textColor=colors.black, fontSize=9)
    style_blue_normal_left = ParagraphStyle('style_blue_normal_left', fontName='Helvetica', textColor=colors.black, fontSize=9)
   
    # 3. --- Build the entire table structure in a single list ---
    data = []
   
    # Add the top 3 title rows
    report_title_text = get_report_title_paragraph().text
    data.append([Paragraph("Pipeline Infrastructure Limited (PIL)", style_white_bold_center)])
    data.append([Paragraph("Pipeline Integrity Monthly Report", style_white_bold_center)])
    data.append([Paragraph(report_title_text, style_white_bold_center)])
   
    # Add the two header rows (Sr No, INDEX, etc.)
    data.append([
        Paragraph("Sr No", style_grey_bold_center),
        Paragraph("INDEX", style_grey_bold_center),
        Paragraph("SHEET NO", style_grey_bold_center),
        Paragraph("Distribution", style_grey_bold_center),
        '', ''
    ])
    data.append(['', '', '', Paragraph("Name", style_grey_bold_center), Paragraph("Location", style_grey_bold_center), Paragraph("Copy(*)", style_grey_bold_center)])
 
    # Add the main data rows from the database
    for row_data in rows:
        data.append([create_paragraph(cell, table_cell_style) for cell in row_data])
       
    # Add the footer rows
    data.append([
        Paragraph(f"<b>Prepared By:</b> {prepared_by_val or ''}", style_blue_normal_left),
        '', '', '', '', ''
    ])
    data.append([
        Paragraph(f"<b>Issued By:</b> {issued_by_val or ''}", style_blue_normal_left),
        '', '',
        Paragraph("<b>As on:</b>", style_blue_bold_left),
        Paragraph(str(as_on_val) if as_on_val else '', style_blue_normal_left), ''
    ])
    data.append([
        '', '', '',
        Paragraph("<b>Issue Date:</b>", style_blue_bold_left),
        Paragraph(str(issue_date_val) if issue_date_val else '', style_blue_normal_left), ''
    ])
    data.append([
        '', '', '',
        Paragraph("<b>Sheets:</b>", style_blue_bold_left),
        Paragraph(str(total_sheets), style_blue_normal_left), ''
    ])
 
    # 4. --- Create the Table and apply complex styling ---
    # Reduce width by 20% (multiply by 0.8)
    col_widths = [0.6*inch*0.8, 5.8*inch*0.8, 0.8*inch*0.8, 1.0*inch*0.8, 1.0*inch*0.8, 0.8*inch*0.8]
   
    # Calculate row indices for styling
    num_data_rows = len(rows)
    footer_row_prepared_by = 5 + num_data_rows
    footer_row_issued_by = footer_row_prepared_by + 1
    footer_row_as_on = footer_row_prepared_by + 1
    footer_row_issue_date = footer_row_prepared_by + 2
    footer_row_sheets = footer_row_prepared_by + 3
 
    table = Table(data, colWidths=col_widths)
    table.setStyle(TableStyle([
        # General Styles
        ('GRID', (0,0), (-1,-1), 1, colors.black),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
       
        # Top 3 title rows styling
        ('ROWBACKGROUNDS', (0,0), (-1,2), [colors.HexColor("#0066CC")]),
        ('TOPPADDING', (0,0), (5,2), 8),
        ('BOTTOMPADDING', (0,0), (5,2), 8),
        ('FONTSIZE', (0,0), (5,2), 11),
 
        # Top 3 Title Rows - Spans
        ('SPAN', (0,0), (5,0)),
        ('SPAN', (0,1), (5,1)),
        ('SPAN', (0,2), (5,2)),
       
        # Header Rows (row 3 and 4)
        ('BACKGROUND', (0,3), (5,4), colors.lightgrey),
        ('SPAN', (0,3), (0,4)),
        ('SPAN', (1,3), (1,4)),
        ('SPAN', (2,3), (2,4)),
        ('SPAN', (3,3), (5,3)),
 
        # Main data rows - Alignment override
        ('ALIGN', (1,5), (1, footer_row_prepared_by-1), 'LEFT'),
        ('ALIGN', (3,5), (3, footer_row_prepared_by-1), 'LEFT'),
        ('ALIGN', (4,5), (4, footer_row_prepared_by-1), 'LEFT'),
 
        # Footer Rows Styling - light blue background
        ('BACKGROUND', (0,footer_row_prepared_by), (-1,-1), colors.HexColor("#99CCFF")),
       
        # Footer Spans
        ('SPAN', (0,footer_row_prepared_by), (5,footer_row_prepared_by)),
        ('SPAN', (0,footer_row_issued_by), (2,footer_row_issued_by)),
        ('SPAN', (3,footer_row_issued_by), (3,footer_row_issued_by)),
        ('SPAN', (4,footer_row_issued_by), (5,footer_row_issued_by)),
        ('SPAN', (3,footer_row_issue_date), (3,footer_row_issue_date)),
        ('SPAN', (4,footer_row_issue_date), (5,footer_row_issue_date)),
        ('SPAN', (3,footer_row_sheets), (3,footer_row_sheets)),
        ('SPAN', (4,footer_row_sheets), (5,footer_row_sheets)),
    ]))
   
    return table


def get_report_title_paragraph():
    """
    Returns a Paragraph object with the report number and date range.
    Uses session variables: month, year, n_reciptno
    """
    recipt_no = session.get('n_reciptno')  # always get from session
    month = session.get('month')
    year = session.get('year')
 
    if not recipt_no or not month or not year:
        raise ValueError("Session values 'month', 'year', or 'n_reciptno' are missing.")
 
    month_number_map = {
        "January": "01", "February": "02", "March": "03", "April": "04",
        "May": "05", "June": "06", "July": "07", "August": "08",
        "September": "09", "October": "10", "November": "11", "December": "12"
    }
    month_number = month_number_map.get(month, "01")
 
    # Calculate end day of the month
    if month in ["April", "June", "September", "November"]:
        end_day = "30"
    elif month == "February":
        year_int = int(year)
        end_day = "29" if (year_int % 4 == 0 and (year_int % 100 != 0 or year_int % 400 == 0)) else "28"
    else:
        end_day = "31"
 
    report_no_text = f"Report No {recipt_no} (01/{month_number}/{year} to {end_day}/{month_number}/{year})"
    return Paragraph(report_no_text, title_style)
 


# ----------------- merge code aniket & aditya start --------------------------------

def generate_pdf():
    buffer = io.BytesIO()
 
    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        leftMargin=inch/2,
        rightMargin=inch/2,
        topMargin=inch/2,
        bottomMargin=inch/2
    )
 
    elements = []
    n_reciptno = session.get('n_reciptno')
    month = session.get('month')
    year = session.get('year')
    if not n_reciptno:
        raise ValueError("n_reciptno not found in session!")
 
    # Blue header function for images aniket 
    def blue_header(title):
        header_style = ParagraphStyle(
            name='HeaderStyle',
            fontSize=12,
            textColor=colors.white,
            alignment=1,
            spaceAfter=5,
            leading=14
        )
        header = Table(
            [[Paragraph(f"<b>{title}</b>", header_style)]],
            colWidths=[doc.width],
            rowHeights=[20]
        )
        header.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#0066CC')),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
        ]))
        return header
 
    first_table = True
 
    for table_name, title, columns in TABLES:
        column_names = [col[0] for col in columns]
        rows = fetch_table_data(table_name, column_names, n_reciptno)

        #-------------------------- end code ---------------------------------------
 
        # ---------------- Table 1: Monthly Report (Code By Aditya) ----------------
        if table_name == "tbl_monthly_report":
            table1 = build_complete_table1(n_reciptno, month, year)
            elements.append(table1)
            prepared_by, issued_by, as_on, issue_date = fetch_footer_details(n_reciptno)
            total_sheets = len(rows)
            elements.append(Spacer(1, 6))
 
        # ---------------- Table 2: Executive Summary (Code By Aditya) ----------------
        elif table_name == "tbl_summary":
            elements.extend(create_summary_table(title, columns, rows))


        # ----------------- table 3 & 4 start aniket --------------------------------------

            # Attach images for summary 
            images = fetch_images(n_reciptno)
            if images:
                elements.append(Spacer(1, 20))
                first_page_imgs = images[:3]
                second_page_imgs = images[3:9]
 
                def create_img_block(name, section, data, scale=1.0):
                    if not data:
                        return Spacer(1, 0)
                    img_buf = io.BytesIO(data)
                    pdf_img = Image(img_buf, width=375 * scale, height=150 * scale)
                    pdf_img.hAlign = 'CENTER'
                    caption = Paragraph(f"<b>{name}</b> ({section})", caption_style)
                    return [pdf_img, Spacer(1, 5), caption]
 
                # First page images aniket
                if first_page_imgs:
                    elements.append(PageBreak())
                    elements.append(blue_header("CP Graph for Aug 2025"))
                    _, name1, sec1, data1 = first_page_imgs[0]
                    elements.extend(create_img_block(name1, sec1, data1))
                    elements.append(Spacer(1, 30))
 
                if len(first_page_imgs) > 1:
                    elements.append(blue_header("24\" Oduru & 10\" Kondapalli Spur Line"))
                    elements.append(Spacer(1, 10))
                    row_cells = []
                    for _, name, sec, data in first_page_imgs[1:3]:
                        row_cells.append(create_img_block(name, sec, data))
                    table = Table([row_cells], colWidths=[270, 270])
                    table.setStyle(TableStyle([
                        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                        ('LEFTPADDING', (0, 0), (-1, -1), 5),
                        ('RIGHTPADDING', (0, 0), (-1, -1), 5)
                    ]))
                    elements.append(table)
                    elements.append(PageBreak())
 
                # Second page images aniket
                if second_page_imgs:
                    sections = [
                        ("30\" Atakpardi & 30\" Ankot Spur Line", second_page_imgs[0:2]),
                        ("20\" Bhadbhut & 28\" Hazira", second_page_imgs[2:4]),
                        ("6\" Silvassa and 24\" ONGC Mallavarm", second_page_imgs[4:6])
                    ]
                    for sec_title, img_pair in sections:
                        elements.append(blue_header(sec_title))
                        pair_cells = []
                        for _, name, sec, data in img_pair:
                            pair_cells.append(create_img_block(name, sec, data, scale=0.85))
                        table = Table([pair_cells], colWidths=[270, 270], hAlign='CENTER')
                        table.setStyle(TableStyle([
                            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                            ('LEFTPADDING', (0, 0), (-1, -1), 0),
                            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
                            ('TOPPADDING', (0, 0), (-1, -1), 0),
                            ('BOTTOMPADDING', (0, 0), (-1, -1), 0)
                        ]))
                        elements.append(table)
#------------------------------ Table 3 & 4 end aniket ------------------------------------------------------------

        # ---------------- Table 5: ROU Issues aniket ----------------
        elif table_name == "dbo.tbl_rou_issues":
            elements.extend(create_rou_issues_table(title, columns, rows))

        # ---------------- Table 6: Tracking Issues aniket----------------
        elif table_name == "tbl_tracking_issues":
            elements.extend(create_tracking_issues_table(title, columns, rows)) 

        #---------------------- Table 7: tbl_pi_index (Code By Aditya) ----------------------------------------------------------
        elif table_name == "tbl_pi_index":
            # Fetch ALL columns needed from the database for this table
            all_column_names = [
                "s_rowno", "s_rowtitle", "s_activity", "s_weightage", "s_achived",
                "s_remarks", "s_total_score", "s_total_score", "s_management",
                "s_note1", "s_note2", "s_img"
            ]
            db_rows = fetch_table_data(table_name, all_column_names, n_reciptno)
           
            # Use our new special LAYOUT function to create the correct design
            elements.extend(create_pi_index_layout(title, columns, db_rows))
               
        # ---------------- Table 8: Pipeline Patrolling aniket----------------
        elif table_name == "tbl_pp_summary":
            elements.extend(create_pipeline_patrolling_table(title, columns, rows, month, year))

        # --- THIS IS THE NEW PART FOR TABLE 9 ---(Code Wrote By Aditya)
        elif table_name == "tbl_imp_monitoring":
            db_rows = fetch_table_data(table_name, [c[0] for c in columns], n_reciptno)
            elements.extend(create_imp_monitoring_table(title, columns, db_rows))

        # ---------------- Table 11: Departmental KPI aditya ----------------
        elif table_name == "tbl_pa_program":
            # Fetch ALL columns from the database, including new ones
            all_column_names = [
                "n_srno", "n_reciptno", "s_rowno", "s_category",
                "s_cs01schedule", "s_cs01status", "s_cs02schedule", "s_cs02status",
                "s_cs03schedule", "s_cs03status", "s_cs04schedule", "s_cs04status",
                "s_cs05schedule", "s_cs05status", "s_cs06schedule", "s_cs06status",
                "s_cs07schedule", "s_cs07status", "s_cs08schedule", "s_cs08status",
                "s_cs09schedule", "s_cs09status", "s_cs10schedule", "s_cs10status",
                "s_csalltotal", "s_crdate",
                "s_total1",  "s_img1", "s_img2"
            ]
            db_rows = fetch_table_data(table_name, all_column_names, n_reciptno)
            elements.extend(create_pa_program_layout(title, columns, db_rows))
 
        # ---------------- Table 12: Departmental KPI aniket----------------
        elif table_name == "tbl_departmental_kpi":
            elements.extend(create_departmental_kpi_table(title, columns, rows, doc.width))
 
        # ---------------- Table 13: Guard Tracking aniket----------------
        elif table_name == "tbl_guardtrackingstatus":
            elements.extend(create_guard_tracking_table(title, columns, rows))

        # ---------------- Table 14: Moisture and CO₂ Values (Gas Quality Report) aniket ----------------
        elif table_name == "tbl_moisture":
            elements.extend(create_moisture_table(title, columns, rows))
 
        # ---------------- Table 15: Gas Quality Report aniket----------------
        elif table_name == "tbl_moisturetable2":
            elements.extend(create_gas_quality_report_table(title, columns, rows))
 
        # ---------------- Other Tables ----------------
        else:
            elements.extend(create_table(title, columns, rows, doc.width))
 
        # Add PageBreak after each table
        elements.append(PageBreak())
 
    # Remove last PageBreak if exists
    if elements and isinstance(elements[-1], PageBreak):
        elements.pop()
 
    # Build PDF
    doc.build(elements, onFirstPage=header_footer, onLaterPages=header_footer)
    buffer.seek(0)
    return buffer
       
# ------------- merge code end -----------------------------
 
# Flask Routes
@download_bp.route("/")
def index():
    # Example: set session values (this can be dynamic in your app)
    session['month'] = "June"
    session['year'] = "2025"
    session['n_reciptno'] = 1  # always use session for n_reciptno
    return render_template("download_all.html")
 
@download_bp.route("/download_all_reports")
def download_all_reports():
    try:
        pdf_buffer = generate_pdf()
        return send_file(
            pdf_buffer,
            as_attachment=True,
            download_name="All_Reports.pdf",
            mimetype="application/pdf"
        )
    except Exception as e:
        print(f"Error generating PDF: {e}")
        return f"Error generating PDF: {str(e)}", 500
 
if __name__ == '_main_':
    download_bp.run(debug=True)