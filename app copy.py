# from flask import Flask, render_template, request, jsonify
# from database.db_connection import get_connection
# import datetime

# app = Flask(__name__)

# # ========================= Admin Page ============================
# @app.route('/')
# @app.route('/admin')
# def admin():
#     return render_template('admin.html')

# @app.route('/submit_admin', methods=['POST'])
# def submit_admin():
#     try:
#         data = request.get_json()
#         conn = get_connection()
#         cursor = conn.cursor()

#         sql = """
#             INSERT INTO tbl_pipeline_modal
#             (n_reciptno, s_month, s_year, d_crdate, s_user, s_draftstatus)
#             VALUES (NEXT VALUE FOR dbo.seq_reciptno, ?, ?, ?, ?, ?)
#         """
#         values = (
#             data.get('month', '').strip(),
#             data.get('year', '').strip(),
#             data.get('createddate', datetime.datetime.now().isoformat()),
#             data.get('user') or None,
#             int(data.get('draft_status', 0))
#         )

#         cursor.execute(sql, values)
#         conn.commit()
#         return jsonify({"status": "success"})
    
#     except Exception as e:
#         print("Error in submit_admin:", e)
#         return jsonify({"status": "error", "message": str(e)})

# # ========================= Table 1 Page ============================
# @app.route('/table1')
# def table1():
#     return render_template('table1.html')

# # ========================= Table 1 Save Logic ============================
# def get_latest_reciptno():
#     try:
#         conn = get_connection()
#         cursor = conn.cursor()
#         cursor.execute("SELECT MAX(n_reciptno) FROM tbl_pipeline_modal")
#         result = cursor.fetchone()
#         return result[0] if result else None
#     except Exception as e:
#         print("Error in get_latest_reciptno:", e)
#         return None

# def submit_table1(data):
#     try:
#         conn = get_connection()
#         cursor = conn.cursor()
#         sql = """
#             INSERT INTO tbl_monthly_report
#             (n_reciptno, s_index, s_sheetno, s_name, s_location, s_copy,
#              s_preparedby, s_issuedby, s_asondate, s_issudate, s_crdate)
#             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
#         """
#         values = (
#             data.get('n_reciptno'),
#             data.get('s_index'),
#             data.get('s_sheetno'),
#             data.get('s_name'),
#             data.get('s_location'),
#             data.get('s_copy'),
#             data.get('s_preparedby'),
#             data.get('s_issuedby'),
#             data.get('s_asondate'),
#             data.get('s_issudate'),
#             data.get('s_crdate')
#         )
#         cursor.execute(sql, values)
#         conn.commit()
#         return cursor.lastrowid
#     except Exception as e:
#         print("Error in submit_table1:", e)
#         return None

# @app.route('/submit_table1', methods=['POST'])
# def submit_table1_route():
#     try:
#         data = request.get_json()
#         # Automatically add latest receipt number if not passed
#         if not data.get('n_reciptno'):
#             data['n_reciptno'] = get_latest_reciptno()
        
#         data['s_crdate'] = datetime.datetime.now().isoformat()
#         row_id = submit_table1(data)

#         if row_id:
#             return jsonify({"status": "success", "id": row_id})
#         else:
#             return jsonify({"status": "error", "message": "Insert failed"})

#     except Exception as e:
#         print("Error in /submit_table1 route:", e)
#         return jsonify({"status": "error", "message": str(e)})

# # ========================= Run Server ============================
# if __name__ == '__main__':
#     app.run(debug=True)
