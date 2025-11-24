from flask import session, request, jsonify,make_response
from Execute import queries,responses,middleware
from datetime import datetime
import smtplib
from datetime import datetime
import pandas as pd
import json
import smtplib
from flask import request, jsonify, session, make_response
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
import io
from datetime import datetime



current_datetime =datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def submit_admin():
    try:
        if request.method == 'GET':
            return jsonify({"message": "Admin API is running"}), 200

        if request.method == 'POST':
            formData = request.get_json()

            required_keys = ['month', 'year', 'createddate', 'user', 'draft_status']
            if not all(k in formData for k in required_keys):
                return jsonify(error="Missing required fields"), 400

            cleanData = {
                'month': formData['month'].strip(),
                'year': formData['year'].strip(),
                'createddate': formData['createddate'],
                'user': formData.get('user', 'NULL'),
                'draft_status': int(formData.get('draft_status', 0))
            }

            result = queries.submit_admin(cleanData)
            if not result:
                return jsonify(status="fail", error="DB execution failed"), 500

            if result.get("duplicate"):
                return jsonify(
                    status="fail",
                    error="Duplicate month/year entry exists",
                    existing_reciptno=result.get('recipt_no')
                ), 409

            # Save to session
            session['n_reciptno'] = result.get('recipt_no')
            session['month'] = cleanData['month']
            session['year'] = cleanData['year']

            return jsonify(
                status="success",
                data={"insertId": result.get('recipt_no')}
            ), 200

        return jsonify(error="Invalid request method"), 405

    except Exception as e:
        print("❌ Error in submit_admin:", e)
        return jsonify(error=str(e)), 500

    
def save_bulk():
    try:
        rows = request.get_json()
        if not rows or not isinstance(rows, list):
            return jsonify({"status": "fail", "message": "Invalid data format"}), 400

        # Retrieve n_reciptno from the session
        n_reciptno = session.get('n_reciptno')

        if not n_reciptno:
            return jsonify({"status": "fail", "message": "n_reciptno not found in session. Please submit admin data first."}), 400

        # Pass both rows and the n_reciptno to the query function
        result = queries.save_monthly_report(rows, n_reciptno)

        if result and isinstance(result, dict) and result.get("code") == "200":
            # Clear the session key after use to prevent stale data
            # session.pop('n_reciptno', None)
            return jsonify({"status": "success", "saved": len(rows), "reciptno": n_reciptno}), 200

        return jsonify({"status": "fail", "message": "Insert failed"}), 500

    except Exception as e:
        print("❌ Error in save_bulk:", e)
        return jsonify({"status": "fail", "message": str(e)}), 500
    
def save_table2():
    try:
        rows = request.get_json()

        if not rows or not isinstance(rows, list):
            return jsonify({"status": "fail", "message": "Invalid data format"}), 400

        # Retrieve n_reciptno from the session
        n_reciptno = session.get('n_reciptno')

        if not n_reciptno:
            return jsonify({"status": "fail", "message": "n_reciptno not found in session. Please submit admin data first."}), 400

        # Pass both rows and the n_reciptno to the query function
        result = queries.save_table2(rows, n_reciptno)

        if result and isinstance(result, dict) and result.get("code") == "200":
            # Clear the session key after use to prevent stale data
            # session.pop('n_reciptno', None)
            return jsonify({"status": "success", "saved": len(rows), "reciptno": n_reciptno}), 200

        return jsonify({"status": "fail", "message": "Insert failed"}), 500

    except Exception as e:
        print("❌ Error in save_table2:", e)
        return jsonify({"status": "fail", "message": str(e)}), 500

def save_Images():
    try:
        n_reciptno = session.get('n_reciptno')
        if not n_reciptno:
            return jsonify({"status": "fail", "message": "n_reciptno not found in session"}), 400

        total = int(request.form.get("total", 0))
        if total == 0:
            return jsonify({"status": "fail", "message": "No images found"}), 400

        # Prepare rows for query function
        files = request.files.getlist("images")
        rows = []
        for i, file in enumerate(files):
            file_data = file.read()
            rows.append({
                "s_img_no": request.form.get(f"img_no_{i}"),
                "s_img_name": request.form.get(f"img_name_{i}"),
                "s_section": request.form.get(f"section_{i}"),
                "b_image": file_data
            })

        # ✅ Pass to query function
        result = queries.save_Images(rows, n_reciptno)

        if result and result.get("code") == "200":
            return jsonify({"status": "success", "saved": len(rows), "reciptno": n_reciptno}), 200
        else:
            return jsonify({"status": "fail", "message": "Insert failed"}), 500

    except Exception as e:
        print("❌ Error in save_Images route:", e)
        return jsonify({"status": "fail", "message": str(e)}), 500      
    
def save_table5():
    try:
        formData = request.get_json()

        if not formData or not isinstance(formData, list):
            return jsonify({"status": "fail", "message": "Invalid data format"}), 400

        # Retrieve n_reciptno from the session
        n_reciptno = session.get('n_reciptno')

        if not n_reciptno:
            return jsonify({"status": "fail", "message": "n_reciptno not found in session. Please submit admin data first."}), 400

        # Pass both rows and the n_reciptno to the query function
        result = queries.save_table5(formData, n_reciptno)

        if result and isinstance(result, dict) and result.get("code") == "200":
            # Clear the session key after use to prevent stale data
            # session.pop('n_reciptno', None)
            return jsonify({"status": "success", "saved": len(formData), "reciptno": n_reciptno}), 200

        return jsonify({"status": "fail", "message": "Insert failed"}), 500

    except Exception as e:
        print("❌ Error in save_table5:", e)
        return jsonify({"status": "fail", "message": str(e)}), 500

def submit_table6():
    try:
        rows = request.get_json()

        if not rows or not isinstance(rows, list):
            return jsonify({"status": "fail", "message": "Invalid data format"}), 400

        n_reciptno = session.get('n_reciptno')
        if not n_reciptno:
            return jsonify({"status": "fail", "message": "n_reciptno not found in session"}), 400

        result = queries.submit_table6(rows, n_reciptno)
        if result and result.get("code") == "200":
            return jsonify({"status": "success", "saved": len(rows)}), 200

        return jsonify({"status": "fail", "message": "Insert failed"}), 500

    except Exception as e:
        print("❌ Error in save_table6:", e)
        return jsonify({"status": "fail", "message": str(e)}), 500

def save_table7():
    try:
        formData = request.get_json()

        if not formData or not isinstance(formData, list):
            return jsonify({"status": "fail", "message": "Invalid data format"}), 400

        # Retrieve n_reciptno from the session
        n_reciptno = session.get('n_reciptno')

        if not n_reciptno:
            return jsonify({"status": "fail", "message": "n_reciptno not found in session. Please submit admin data first."}), 400

        # Pass both rows and the n_reciptno to the query function
        result = queries.save_table7(formData, n_reciptno)

        if result and isinstance(result, dict) and result.get("code") == "200":
            # Clear the session key after use to prevent stale data
            # session.pop('n_reciptno', None)
            return jsonify({"status": "success", "saved": len(formData), "reciptno": n_reciptno}), 200

        return jsonify({"status": "fail", "message": "Insert failed"}), 500

    except Exception as e:
        print("❌ Error in save_table7:", e)
        return jsonify({"status": "fail", "message": str(e)}), 500
 
def save_table8():
    try:
        rows = request.get_json()

        if not rows or not isinstance(rows, list):
            return jsonify({"status": "fail", "message": "Invalid data format"}), 400

        # Retrieve n_reciptno from the session
        n_reciptno = session.get('n_reciptno')

        if not n_reciptno:
            return jsonify({"status": "fail", "message": "n_reciptno not found in session. Please submit admin data first."}), 400

        # Pass both rows and the n_reciptno to the query function
        result = queries.save_table8(rows, n_reciptno)

        if result and isinstance(result, dict) and result.get("code") == "200":
            # Clear the session key after use to prevent stale data
            # session.pop('n_reciptno', None)
            return jsonify({"status": "success", "saved": len(rows), "reciptno": n_reciptno}), 200

        return jsonify({"status": "fail", "message": "Insert failed"}), 500

    except Exception as e:
        print("❌ Error in save_table8:", e)
        return jsonify({"status": "fail", "message": str(e)}), 500

#pdf page 9 and 10 
def submit_page9and10():
    try:
        rows = request.get_json()

        if not rows or not isinstance(rows, list):
            return jsonify({"status": "fail", "message": "Invalid data format"}), 400

        n_reciptno = session.get('n_reciptno')
        if not n_reciptno:
            return jsonify({"status": "fail", "message": "n_reciptno not found in session"}), 400

        result = queries.submit_page9and10(rows, n_reciptno)
        if result and result.get("code") == "200":
            return jsonify({"status": "success", "saved": len(rows)}), 200

        return jsonify({"status": "fail", "message": "Insert failed"}), 500

    except Exception as e:
        print("❌ Error in save_table6:", e)
        return jsonify({"status": "fail", "message": str(e)}), 500

def submit_table11():
    try:
        rows = request.get_json()

        if not rows or not isinstance(rows, list):
            return jsonify({"status": "fail", "message": "Invalid data format"}), 400

        n_reciptno = session.get('n_reciptno')
        if not n_reciptno:
            return jsonify({"status": "fail", "message": "n_reciptno not found in session"}), 400

        result = queries.save_table11(rows, n_reciptno)
        if result and result.get("code") == "200":
            return jsonify({"status": "success", "saved": len(rows)}), 200

        return jsonify({"status": "fail", "message": "Insert failed"}), 500

    except Exception as e:
        print("❌ Error in save_table6:", e)
        return jsonify({"status": "fail", "message": str(e)}), 500 

def submit_table12():
    try:
        rows = request.get_json()

        if not rows or not isinstance(rows, list):
            return jsonify({"status": "fail", "message": "Invalid data format"}), 400

        n_reciptno = session.get('n_reciptno')
        if not n_reciptno:
            return jsonify({"status": "fail", "message": "n_reciptno not found in session"}), 400

        result = queries.save_table12(rows, n_reciptno)
        if result and result.get("code") == "200":
            return jsonify({"status": "success", "saved": len(rows)}), 200

        return jsonify({"status": "fail", "message": "Insert failed"}), 500

    except Exception as e:
        print("❌ Error in save_table6:", e)
        return jsonify({"status": "fail", "message": str(e)}), 500

def submit_table13():
    try:
        rows = request.get_json()

        if not rows or not isinstance(rows, list):
            return jsonify({"status": "fail", "message": "Invalid data format"}), 400

        n_reciptno = session.get('n_reciptno')
        if not n_reciptno:
            return jsonify({"status": "fail", "message": "n_reciptno not found in session"}), 400

        result = queries.save_table13   (rows, n_reciptno)
        if result and result.get("code") == "200":
            return jsonify({"status": "success", "saved": len(rows)}), 200

        return jsonify({"status": "fail", "message": "Insert failed"}), 500

    except Exception as e:
        print("❌ Error in save_table6:", e)
        return jsonify({"status": "fail", "message": str(e)}), 500

def submit_table14():
    try:
        rows = request.get_json()

        if not rows or not isinstance(rows, list):
            return jsonify({"status": "fail", "message": "Invalid data format"}), 400

        n_reciptno = session.get('n_reciptno')
        if not n_reciptno:
            return jsonify({"status": "fail", "message": "n_reciptno not found in session"}), 400

        result = queries.save_table14   (rows, n_reciptno)
        if result and result.get("code") == "200":
            return jsonify({"status": "success", "saved": len(rows)}), 200

        return jsonify({"status": "fail", "message": "Insert failed"}), 500

    except Exception as e:
        print("❌ Error in save_table14:", e)
        return jsonify({"status": "fail", "message": str(e)}), 500
    

def submit_table15():
    try:
        rows = request.get_json()

        if not rows or not isinstance(rows, list):
            return jsonify({"status": "fail", "message": "Invalid data format"}), 400

        n_reciptno = session.get('n_reciptno')
        if not n_reciptno:
            return jsonify({"status": "fail", "message": "n_reciptno not found in session"}), 400

        result = queries.save_table15   (rows, n_reciptno)
        if result and result.get("code") == "200":
            return jsonify({"status": "success", "saved": len(rows)}), 200

        return jsonify({"status": "fail", "message": "Insert failed"}), 500

    except Exception as e:
        print("❌ Error in save_table6:", e)
        return jsonify({"status": "fail", "message": str(e)}), 500
    




# def downloadpdf():
#     """Flask route function for downloading PDF"""
#     try:
#         rows = request.get_json()
#         if not rows or not isinstance(rows, list):
#             return jsonify({"status": "fail", "message": "Invalid data format"}), 400
        
#         n_reciptno = session.get('n_reciptno')
#         if not n_reciptno:
#             return jsonify({"status": "fail", "message": "n_reciptno not found in session"}), 400
        
#         # Call the queries function to get PDF data and generate PDF
#         result = queries.downloadpdf(rows, n_reciptno)
        
#         if result and isinstance(result, dict):
#             if result.get("code") == "200":
#                 # If the result contains PDF data
#                 if "pdf_data" in result:
#                     # Create response with PDF data
#                     response = make_response(result["pdf_data"])
#                     response.headers['Content-Type'] = 'application/pdf'
#                     response.headers['Content-Disposition'] = f'attachment; filename=PIL_Report_{n_reciptno}.pdf'
#                     return response
#                 else:
#                     return jsonify({"status": "success", "saved": len(rows)}), 200
#             else:
#                 return jsonify({"status": "fail", "message": result.get("message", "Operation failed")}), 500
#         elif isinstance(result, bytes):
#             # If result is direct PDF bytes
#             response = make_response(result)
#             response.headers['Content-Type'] = 'application/pdf'
#             response.headers['Content-Disposition'] = f'attachment; filename=PIL_Report_{n_reciptno}.pdf'
#             return response
#         else:
#             return jsonify({"status": "fail", "message": "PDF generation failed"}), 500
            
#     except Exception as e:
#         print("❌ Error in downloadpdf:", e)       
#         return jsonify({"status": "fail", "message": str(e)}), 500

# def create_pdf_report(data, n_reciptno):
    """Helper function to create PDF report"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, 
        pagesize=A4,
        rightMargin=0.5*inch, 
        leftMargin=0.5*inch,
        topMargin=0.5*inch, 
        bottomMargin=0.5*inch
    )
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=14,
        textColor=colors.white,
        backColor=colors.HexColor('#1E88E5'),
        alignment=TA_CENTER,
        spaceAfter=0,
        topPadding=8,
        bottomPadding=8
    )
    
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Normal'],
        fontSize=12,
        textColor=colors.white,
        backColor=colors.HexColor('#64B5F6'),
        alignment=TA_CENTER,
        spaceAfter=0,
        topPadding=4,
        bottomPadding=4
    )
    
    # Story elements
    story = []
    
    # Header
    current_date = datetime.now()
    date_range = f"({current_date.strftime('%d/%m/%Y')} to {current_date.strftime('%d/%m/%Y')})"
    
    header_data = [
        [Paragraph("Pipeline Infrastructure Limited (PIL)", title_style)],
        [Paragraph("Pipeline Integrity Monthly Report", subtitle_style)],
        [Paragraph(f"Report No {n_reciptno} {date_range}", subtitle_style)]
    ]
    
    header_table = Table(header_data, colWidths=[7*inch])
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E88E5')),
        ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor('#64B5F6')),
        ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#90CAF9')),
        ('TEXTCOLOR', (0, 2), (-1, 2), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    
    story.append(header_table)
    story.append(Spacer(1, 12))
    
    if data and len(data) > 0:
        # Table headers
        table_headers = [
            ['Sr No', 'INDEX', 'SHEET NO', 'Distribution', '', 'Copy*'],
            ['', '', '', 'Name', 'Location', '']
        ]
        
        # Table data from the rows
        table_data = []
        for i, row in enumerate(data, 1):
            # Handle different data formats (dict or list)
            if isinstance(row, dict):
                table_data.append([
                    str(i),
                    row.get('s_index', row.get('INDEX', '')),
                    row.get('s_sheetno', row.get('SHEET_NO', '')),
                    row.get('s_name', row.get('Name', '')),
                    row.get('s_location', row.get('Location', '')),
                    row.get('s_copy', row.get('Copy', ''))
                ])
            elif isinstance(row, (list, tuple)) and len(row) >= 6:
                table_data.append([
                    str(i),
                    str(row[3]) if len(row) > 3 else '',  # s_index
                    str(row[4]) if len(row) > 4 else '',  # s_sheetno
                    str(row[5]) if len(row) > 5 else '',  # s_name
                    str(row[6]) if len(row) > 6 else '',  # s_location
                    str(row[7]) if len(row) > 7 else ''   # s_copy
                ])
            else:
                # Fallback for unknown format
                table_data.append([
                    str(i), '', '', '', '', ''
                ])
        
        # Combine headers and data
        all_table_data = table_headers + table_data
        
        # Create table
        table = Table(all_table_data, colWidths=[0.8*inch, 2.5*inch, 1*inch, 1.2*inch, 1.2*inch, 0.8*inch])
        
        # Table style
        table_style = [
            # Header styling
            ('BACKGROUND', (0, 0), (-1, 1), colors.HexColor('#E3F2FD')),
            ('TEXTCOLOR', (0, 0), (-1, 1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            
            # Grid
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            
            # Merge cells for Distribution header
            ('SPAN', (3, 0), (4, 0)),
            
            # Alternating row colors
            ('ROWBACKGROUNDS', (0, 2), (-1, -1), [colors.white, colors.HexColor('#F5F5F5')]),
        ]
        
        table.setStyle(TableStyle(table_style))
        story.append(table)
        story.append(Spacer(1, 20))
        
        # Footer information
        footer_data = [
            ["Prepared By: Pipeline Integrity Group, PIL (O&M)", f"As on: {current_date.strftime('%d.%m.%y')}"],
            ["", f"Issue Date: {current_date.strftime('%d.%m.%Y')}"],
            ["Issued By: Suresh Subramanian Iyer", f"Sheets: {len(data)}"]
        ]
        
        footer_table = Table(footer_data, colWidths=[4*inch, 3*inch])
        footer_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E3F2FD')),
            ('BACKGROUND', (1, 0), (1, -1), colors.HexColor('#E3F2FD')),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        story.append(footer_table)
    
    else:
        # No data message
        no_data_paragraph = Paragraph(
            f"No data found for Receipt Number: {n_reciptno}", 
            styles['Normal']
        )
        story.append(no_data_paragraph)
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()