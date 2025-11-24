from Execute import executeSql,responses,middleware
from datetime import date,datetime,timedelta
import json
from flask import jsonify, session
# import datetime
from Execute import executeSql
from datetime import datetime
import base64



# def submit_admin(data):
#     try:
#         # ✅ Check duplicate based only on month & year
#         check_sql = """
#             SELECT 1 
#             FROM tbl_pipeline_modal 
#             WHERE s_month = ? AND s_year = ?
#         """
#         duplicate = executeSql.ExecuteScalar(check_sql, (data['month'], data['year']))

#         if duplicate:
#             return {"duplicate": True}

#         # ✅ Insert new record
#         insert_sql = """
#             INSERT INTO tbl_pipeline_modal (s_month, s_year, d_crdate, s_user, s_draftstatus)
#             VALUES (?, ?, ?, ?, ?)
#         """
#         recipt_no = executeSql.ExecuteReturnPreFetchedId(insert_sql, (
#             data['month'], 
#             data['year'], 
#             data['createddate'], 
#             data['user'], 
#             data['draft_status']
#         ))

#         return {"duplicate": False, "recipt_no": recipt_no}

#     except Exception as e:
#         print("❌ Error in submit_admin query:", e)
#         return None

def submit_admin(data):
    try:
        month = data.get('month', '').strip()
        year = data.get('year', '').strip()
        createddate = data.get('createddate', '')
        user = data.get('user') or None
        draft_status = int(data.get('draft_status', 0))

        # Instead of COUNT(*), get existing n_reciptno if any
        check_sql = """
            SELECT n_reciptno
            FROM tbl_pipeline_modal
            WHERE s_month = ? AND s_year = ?
        """
        existing_recipt_no = executeSql.ExecuteScalar(check_sql, (month, year))

        if existing_recipt_no:
            return {
                "duplicate": True,
                "recipt_no": existing_recipt_no
            }

        # Insert with n_reciptno included (sequence ID)
        insert_sql = """
            INSERT INTO tbl_pipeline_modal
            (n_reciptno, s_month, s_year, d_crdate, s_user, s_draftstatus)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        values = (month, year, createddate, user, draft_status)

        recipt_no = executeSql.ExecuteReturnPreFetchedId(insert_sql, values)

        if recipt_no:
            return {
                "status": "inserted",
                "recipt_no": recipt_no
            }
        else:
            return {
                "status": "error",
                "message": "Insert failed"
            }

    except Exception as e:
        print("❌ Error in submit_admin query:", e)
        return {
            "status": "error",
            "message": str(e)
        }

def save_monthly_report(rows, n_reciptno):
    """
    Saves monthly report rows using the provided n_reciptno as a foreign key.

    Args:
        rows (list): A list of dictionaries, where each dictionary represents a row.
        n_reciptno (int): The ID from the tbl_pipeline_modal record to link to.
    """
    try:
        if not n_reciptno:
            print("❌ No n_reciptno provided to save_monthly_report.")
            return None
            
        crdate = datetime.now().strftime("%Y-%m-%d")

        # Prepare bulk insert
        values_list = []
        for row in rows:
            values = (
                row.get("sr_no"),
                n_reciptno,  # Use the passed ID here
                row.get("index"),
                row.get("sheet_no"),
                row.get("name"),
                row.get("location"),
                row.get("copy"),
                row.get("preparedBy"),
                row.get("issuedBy"),
                row.get("asondate"),
                row.get("issuedate"),
                crdate
            )
            values_list.append(values)

        insert_sql = """
            INSERT INTO tbl_monthly_report (s_rowno,
                n_reciptno, s_index, s_sheetno, s_name,
                s_location, s_copy, s_preparedby,
                s_issuedby, s_asondate, s_issudate, s_crdate
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        # Execute bulk insert
        result = executeSql.ExecuteMany(insert_sql, values_list)
        if result:
            return {"code": "200"}
        else:
            return None

    except Exception as e:
        print("❌ Error in save_monthly_report (bulk) ===================", e)
        return None

def save_table2(rows, n_reciptno):
    try:
        if not n_reciptno:
            print("❌ No n_reciptno provided to save_table2.")
            return None
 
        crdate = datetime.now().strftime("%Y-%m-%d")
        values_list = []
 
        for row in rows:
            values = (
                n_reciptno,
                row.get("s_rowno"),
                row.get("s_description"),
                crdate
            )
            values_list.append(values)
 
        insert_sql = """
            INSERT INTO tbl_summary (
                n_reciptno, s_rowno, s_description, s_crdate
            ) VALUES (?, ?, ?, ?)
        """
 
        result = executeSql.ExecuteMany(insert_sql, values_list)
        if result:
            return {"code": "200"}
        else:
            return None
 
    except Exception as e:
        print("❌ Error in save_table2:", e)
        return None


def save_Images(rows, n_reciptno):
    try:
        if not n_reciptno or not rows:
            print("❌ No n_reciptno or rows provided to save_Images")
            return None

        crdate = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        values_list = []

        for row in rows:
            values = (
                n_reciptno,
                row["s_img_no"],
                row["s_img_name"],
                row["s_section"],
                row["b_image"],
                crdate
            )
            values_list.append(values)

        insert_sql = """
            INSERT INTO tbl_images (
                n_reciptno, s_img_no, s_img_name, s_section,
                b_image, s_crdate
            ) VALUES (?, ?, ?, ?, ?, ?)
        """

        result = executeSql.ExecuteMany(insert_sql, values_list)
        if result:
            return {"code": "200"}
        else:
            return None

    except Exception as e:
        print("❌ Error in save_Images query ===================", e)
        return None
    
def save_table5(formData, n_reciptno):
    try:
        if not n_reciptno:
            print("❌ No n_reciptno provided to save_monthly_report.")
            return None
            
        crdate = datetime.now().strftime("%Y-%m-%d")

        # Prepare bulk insert
        values_list = []
        for row in formData:
            values = (
                # row.get("sr_no"),
                n_reciptno,  # Use the passed ID here
                row.get("s_rowno"),
                row.get("s_chainagekp"),
                row.get("s_reporteddate"),
                row.get("s_village"),
                row.get("s_district"),
                row.get("s_typeofissue"),
                row.get("s_detailsofissue"),
                row.get("s_area"),
                row.get("s_category"),
                row.get("s_status"),
                crdate
            )
            values_list.append(values)

        insert_sql = """
            INSERT INTO tbl_rou_issues (n_reciptno, s_rowno,s_chainagekp,s_reporteddate,s_village,s_district,s_typeofissue,s_detailsofissue,
    s_area,s_category,s_status,s_crdate) 
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        # Execute bulk insert
        result = executeSql.ExecuteMany(insert_sql, values_list)
        if result:
            return {"code": "200"}
        else:
            return None

    except Exception as e:
        print("❌ Error in save_table5 ===================", e)
        return None

def submit_table6(rows, n_reciptno):
    try:
        if not n_reciptno or not rows:
            return {"code": "400", "msg": "No data or n_reciptno missing"}

        crdate = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        values_list = []

        def clean(val):
            return val if val not in ("", None) else None

        def decode_image(img):
            if img and img.startswith("data:image"):
                return base64.b64decode(img.split(",")[1])
            return None

        for row in rows:
            values = (
                n_reciptno,
                clean(row.get("s_rowno")),
                clean(row.get("s_jurisdiction")),
                clean(row.get("s_cat1_previous")),
                clean(row.get("s_cat1_new")),
                clean(row.get("s_cat1_resolved")),
                clean(row.get("s_cat1_pending")),
                clean(row.get("s_cat2_previous")),
                clean(row.get("s_cat2_new")),
                clean(row.get("s_cat2_resolved")),
                clean(row.get("s_cat2_pending")),
                clean(row.get("s_cat3_previous")),
                clean(row.get("s_cat3_new")),
                clean(row.get("s_cat3_resolved")),
                clean(row.get("s_cat3_pending")),
                clean(row.get("s_cat4_previous")),
                clean(row.get("s_cat4_new")),
                clean(row.get("s_cat4_resolved")),
                clean(row.get("s_cat4_pending")),
                clean(row.get("s_cumu_previous")),
                clean(row.get("s_cumu_new")),
                clean(row.get("s_cumu_resolved")),
                clean(row.get("s_cumu_pending")),
                crdate,
                clean(row.get("new_issues_this_month")),
                clean(row.get("issues_resolved_this_month")),
                clean(row.get("general_note")),
                clean(row.get("category_details")),
                clean(row.get("extra_note")),
                decode_image(row.get("b_img1")),
                decode_image(row.get("b_img2"))
            )
            values_list.append(values)

        insert_sql = """
        INSERT INTO tbl_tracking_issues (
            n_reciptno, s_rowno, s_jurisdiction,
            s_cat1_previous, s_cat1_new, s_cat1_resolved, s_cat1_pending,
            s_cat2_previous, s_cat2_new, s_cat2_resolved, s_cat2_pending,
            s_cat3_previous, s_cat3_new, s_cat3_resolved, s_cat3_pending,
            s_cat4_previous, s_cat4_new, s_cat4_resolved, s_cat4_pending,
            s_cumu_previous, s_cumu_new, s_cumu_resolved, s_cumu_pending,
            s_crdate,
            new_issues_this_month, issues_resolved_this_month, general_note, category_details, extra_note,
            b_img1, b_img2
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """

        result = executeSql.ExecuteMany(insert_sql, values_list)
        return {"code": "200"} if result else {"code": "500", "msg": "Insert failed"}

    except Exception as e:
        print("❌ Exception in submit_table6:", e)
        return {"code": "500", "msg": str(e)}


def save_table7(formData, n_reciptno):
    print(formData)
    try:
        if not n_reciptno:
            print("❌ No n_reciptno provided to save_table7.")
            return None

        crdate = datetime.now().strftime("%Y-%m-%d")
        values_list = []

        for row in formData:

            
            # Handle image data if present
            img_data = None
            if row.get("s_img"):
                
                    try:
                        img_str = row["s_img"].split(",")[1]
                        img_data = base64.b64decode(img_str)
                    except Exception as e:
                        print("⚠️ Error decoding image:", e)
                        img_data = None

            values = (
                n_reciptno,
                row.get("s_rowno"),
                row.get("s_rowtitle"),
                row.get("s_activity"),
                row.get("s_weightage"),
                row.get("s_achived"),
                row.get("s_remarks"),
                row.get("s_total_score"),
                crdate,
                row.get("s_note1"),
                row.get("s_note2"),
                img_data
            )
            values_list.append(values)

        insert_sql = """
            INSERT INTO tbl_pi_index 
            (n_reciptno, s_rowno, s_rowtitle, s_activity, s_weightage, s_achived, s_remarks, s_total_score, s_crdate, s_note1, s_note2, s_img) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        result = executeSql.ExecuteMany(insert_sql, values_list)
        if result:
            print("✅ Data inserted successfully into tbl_pi_index.")
            return {"code": "200"}
        else:
            print("❌ Insert failed.")
            return None

    except Exception as e:
        print("❌ Error in save_table7 ===================", e)
        return None

def save_table8(rows, n_reciptno):
    try:
        if not n_reciptno:
            print("❌ No n_reciptno provided to save_table8.")
            return None
 
        crdate = datetime.now().strftime("%Y-%m-%d")
        values_list = []
 
        for row in rows:
            values = (
                n_reciptno,
                row.get("s_rowno"),
                row.get("s_area"),
                row.get("s_fromchainage"),
                row.get("s_tochainage"),
                row.get("s_mainlinekm"),
                row.get("s_spurlinekm"),
                row.get("s_totalkm"),
                row.get("s_completed"),
                row.get("s_linewalkcompleted"),
                row.get("s_remark"),
                row.get("s_total"),
                row.get("s_completedkmtotal"),
                row.get("s_linewalktotal"),
                crdate,
                row.get("s_heading")  # --- CHANGE 1: Get the new s_heading value ---
            )
            values_list.append(values)
 
        # --- CHANGE 2: Add the s_heading column to the INSERT statement ---
        insert_sql = """
            INSERT INTO tbl_pp_summary (
                n_reciptno, s_rowno, s_area, s_fromchainage, s_tochainage,
                s_mainlinekm, s_spurlinekm, s_totalkm, s_completed,  
                s_linewalkcompleted, s_remark, s_total, s_completedkmtotal,
                s_linewalktotal, s_crdate, s_heading
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """ # --- CHANGE 3: Added one more '?' placeholder for s_heading ---
 
        result = executeSql.ExecuteMany(insert_sql, values_list)
        if result:
            return {"code": "200"}
        else:
            return None
 
    except Exception as e:
        print("❌ Error in save_table8:", e)
        return None
 
#pdf page 9 and 10 
def submit_page9and10(rows, n_reciptno):
    try:
        if not n_reciptno:
            print("❌ No n_reciptno provided to save_table2.")
            return None

        crdate = datetime.now().strftime("%Y-%m-%d")
        values_list = []

        for row in rows:
            values = (
                n_reciptno,
                row.get("s_rowno"),
                row.get("s_srnumber"),
                row.get("s_dateofissue"),
                row.get("s_segments"),
                row.get("s_risklevel"),
                row.get("s_controlmeasuresadopted"),
                row.get("s_presentstatus"),
                row.get("s_presentrisklevel"),
                row.get("s_responsibility"),
                row.get("s_targetdate"),
                row.get("s_remark"),
                crdate
            )
            values_list.append(values)

        insert_sql = """
            INSERT INTO tbl_imp_monitoring (
                n_reciptno, s_rowno, s_srnumber,s_dateofissue,s_segments,s_risklevel, s_controlmeasuresadopted,s_presentstatus,s_presentrisklevel,s_responsibility,s_targetdate,s_remark,s_crdate
            ) VALUES (?, ?,?, ?, ?,?,?,?,?,?,?,?,?)
        """

        result = executeSql.ExecuteMany(insert_sql, values_list)
        if result:
            return {"code": "200"}
        else:
            return None

    except Exception as e:
        print("❌ Error in save_table2:", e)
        return None


def save_table11(rows, n_reciptno):
    try:
        if not n_reciptno:
            print("❌ No n_reciptno provided to save_table11.")
            return None
 
        crdate = datetime.now().strftime("%Y-%m-%d")
        values_list = []
 
        for row in rows:
 
            # --- Helper function to convert Base64 string to bytes ---
            def decode_base64_image(base64_string):
                if not base64_string:
                    return None
                try:
                    # The string comes as "data:image/png;base64,iVBORw..."
                    # We need to split off the header
                    header, encoded_data = base64_string.split(',', 1)
                    decoded_image = base64.b64decode(encoded_data)
                    return decoded_image # Returns raw bytes for DB
                except Exception as e:
                    print(f"❌ Error decoding Base64 string: {e}")
                    return None
 
            # --- Get all values, including new ones ---
            s_img1_bytes = decode_base64_image(row.get("s_img1"))
            s_img2_bytes = decode_base64_image(row.get("s_img2"))
 
            values = (
                n_reciptno,
                row.get("s_rowno"),
                row.get("s_category"),
                row.get("s_cs01schedule"),
                row.get("s_cs01status"),
                row.get("s_cs02schedule"),
                row.get("s_cs02status"),
                row.get("s_cs03schedule"),
                row.get("s_cs03status"),
                row.get("s_cs04schedule"),
                row.get("s_cs04status"),
                row.get("s_cs05schedule"),
                row.get("s_cs05status"),
                row.get("s_cs06schedule"),
                row.get("s_cs06status"),
                row.get("s_cs07schedule"),
                row.get("s_cs07status"),
                row.get("s_cs08schedule"),
                row.get("s_cs08status"),
                row.get("s_cs09schedule"),
                row.get("s_cs09status"),
                row.get("s_cs10schedule"),
                row.get("s_cs10status"),
                row.get("s_csalltotal"),
                crdate, #s_crdate
                row.get("s_total1"),    
                s_img1_bytes,          
                s_img2_bytes            
            )
            values_list.append(values)
 
        # --- UPDATED INSERT statement ---
        # This now includes all 29 columns
        insert_sql = """
            INSERT INTO tbl_pa_program (
                n_reciptno, s_rowno, s_category,
                s_cs01schedule, s_cs01status,
                s_cs02schedule, s_cs02status,
                s_cs03schedule, s_cs03status,
                s_cs04schedule, s_cs04status,
                s_cs05schedule, s_cs05status,
                s_cs06schedule, s_cs06status,
                s_cs07schedule, s_cs07status,
                s_cs08schedule, s_cs08status,
                s_cs09schedule, s_cs09status,
                s_cs10schedule, s_cs10status,
                s_csalltotal, s_crdate,
                s_total1, s_img1, s_img2
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                      ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                      ?, ?, ?, ?, ?, ?, ?, ?)
        """ # Total 28 placeholders
 
        # Assuming executeSql.ExecuteMany exists and works
        result = executeSql.ExecuteMany(insert_sql, values_list)
        return {"code": "200"} if result else None
 
    except Exception as e:
        print(f"❌ Error in save_table11: {e}")
        return None 

def save_table12(rows, n_reciptno):
    try:
        if not n_reciptno:
            print("❌ No n_reciptno provided to save_table11.")
            return None

        crdate = datetime.now().strftime("%Y-%m-%d")
        values_list = []

        for row in rows:
            values = (
                n_reciptno,
                row.get("s_rowno"),
                row.get("s_objective"),
                row.get("s_parameter"),
                row.get("s_targets"),
                row.get("s_apr"),
                row.get("s_may"),
                row.get("s_jun"),
                row.get("s_jul"),
                row.get("s_aug"),
                row.get("s_sept"),
                row.get("s_oct"),
                row.get("s_nov"),
                row.get("s_dec"),
                row.get("s_jan"),
                row.get("s_feb"),
                row.get("s_mar"),
                row.get("s_cumulative"),
                row.get("s_frequency"),
                crdate
            )
            values_list.append(values)

        insert_sql = """
            INSERT INTO tbl_departmental_kpi (
                n_reciptno, s_rowno, s_objective, s_parameter,
                s_targets,
                s_apr, s_may,
                s_jun, s_jul,
                s_aug, s_sept,
                s_oct, s_nov,
                s_dec, s_jan,
                s_feb, s_mar,
                s_cumulative, s_frequency,
                s_crdate
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,?)
        """

        result = executeSql.ExecuteMany(insert_sql, values_list)
        return {"code": "200"} if result else None

    except Exception as e:
        print("❌ Error in save_table11:", e)
        return None

def save_table13(rows, n_reciptno):
    try:
        if not n_reciptno:
            print("❌ No n_reciptno provided to save_table13.")
            return None

        crdate = datetime.now().strftime("%Y-%m-%d")
        values_list = []

        for row in rows:
            values = (
                n_reciptno,
                row.get("s_rowno"),
                row.get("s_cs"),
                row.get("s_tlpcovered"),
                row.get("s_tlpnotcovered"),
                row.get("s_totaltlp"),
                row.get("s_covered"),
                row.get("s_notcovered"),
                row.get("s_remark"),
                crdate
            )
            values_list.append(values)

        insert_sql = """
            INSERT INTO tbl_guardtrackingstatus (
                n_reciptno,
                s_rowno,
                s_cs,
                s_tlpcovered,
                s_tlpnotcovered,
                s_totaltlp,
                s_covered,
                s_notcovered,
                s_remark,
                s_crdate
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        result = executeSql.ExecuteMany(insert_sql, values_list)
        return {"code": "200"} if result else None

    except Exception as e:
        print("❌ Error in save_table13:", e)
        return None
     
def save_table14(rows, n_reciptno):
    try:
        if not n_reciptno:
            print("❌ No n_reciptno provided to save_table14.")
            return None

        crdate = datetime.now().strftime("%Y-%m-%d")
        values_list = []

        for row in rows:
            values = (
                n_reciptno,
                row.get("s_rowno"),
                row.get("s_date"),
                row.get("s_ctm1moisture"),
                row.get("s_ctm1co2"),
                row.get("s_ctm3moisture"),
                row.get("s_ctm3co2"),
                row.get("s_shellmorawater_dp"),
                row.get("s_shellmoraco2"),
                row.get("s_gailoduruwater_dp"),
                row.get("s_gailoduruco2"),
                row.get("s_ongc1water_dp"),
                row.get("s_ongc1co2"),
                row.get("s_ongc2water_dp"),
                row.get("s_ongc2co2"),
                row.get("s_ongc3water_dp"),
                row.get("s_ongc3co2"),
                row.get("s_cs"),
                crdate
            )
            values_list.append(values)

        insert_sql = """
            INSERT INTO tbl_moisture (
                n_reciptno, s_rowno,s_date,
                s_ctm1moisture, s_ctm1co2,
                s_ctm3moisture, s_ctm3co2,
                s_shellmorawater_dp, s_shellmoraco2,
                s_gailoduruwater_dp, s_gailoduruco2,
                s_ongc1water_dp, s_ongc1co2,
                s_ongc2water_dp, s_ongc2co2,
                s_ongc3water_dp, s_ongc3co2,
                s_cs, s_crdate
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,?)
        """

        result = executeSql.ExecuteMany(insert_sql, values_list)
        return {"code": "200"} if result else None

    except Exception as e:
        print("❌ Error in save_table14:", e)
        return None
    
def save_table15(rows, n_reciptno):
    try:
        if not n_reciptno:
            print("❌ No n_reciptno provided to save_table14.")
            return None

        crdate = datetime.now().strftime("%Y-%m-%d")
        values_list = []

        for row in rows:
            values = (
                n_reciptno,
                row.get("s_rowno"),
                row.get("s_gassource"),
                row.get("s_wdpdegreecelsius"),
                row.get("s_co2mol"),  
                crdate
            )
            values_list.append(values)

        insert_sql = """
            INSERT INTO tbl_moisturetable2 (
                n_reciptno, s_rowno,
                s_gassource, s_wdpdegreecelsius,
                s_co2mol, d_crdate
            ) VALUES (?, ?, ?, ?, ?, ?)
        """

        result = executeSql.ExecuteMany(insert_sql, values_list)
        return {"code": "200"} if result else None

    except Exception as e:
        print("❌ Error in save_table15:", e)
        return None
    

# from Execute import ExecuteAllNew2, ExecuteOne, responses
# import functions  # Import to access create_pdf_report function

# def downloadpdf(rows, n_reciptno):
#     """
#     Process the download PDF request
#     Args:
#         rows: List of data rows to be processed
#         n_reciptno: Receipt number from session
#     Returns:
#         dict: Response with status and PDF data
#     """
#     try:
#         # Option 1: If you want to save the data to database first, then generate PDF
#         if save_data_to_db(rows, n_reciptno):
#             # Fetch the saved data and generate PDF
#             pdf_data = generate_pdf_from_db(n_reciptno)
#             return {
#                 "code": "200",
#                 "message": "success",
#                 "pdf_data": pdf_data
#             }
        
#         # Option 2: If you want to generate PDF directly from the received data
#         # pdf_data = functions.create_pdf_report(rows, n_reciptno)
#         # return {
#         #     "code": "200", 
#         #     "message": "success",
#         #     "pdf_data": pdf_data
#         # }
        
#         return {
#             "code": "500",
#             "message": "Failed to process data"
#         }
        
#     except Exception as e:
#         print(f"❌ Error in downloadpdf queries: {e}")
#         return {
#             "code": "500",
#             "message": str(e)
#         }

# def save_data_to_db(rows, n_reciptno):
#     """
#     Save the rows data to database
#     Args:
#         rows: List of data rows
#         n_reciptno: Receipt number
#     Returns:
#         bool: True if successful, False otherwise
#     """
#     try:
#         # Clear existing data for this receipt number (optional)
#         delete_query = """
#             DELETE FROM [Dev_PIL_WebForm].[dbo].[tbl_monthly_report] 
#             WHERE [n_reciptno] = ?
#         """
#         ExecuteOne(delete_query, (n_reciptno,))
        
#         # Insert new data
#         insert_query = """
#             INSERT INTO [Dev_PIL_WebForm].[dbo].[tbl_monthly_report]
#             ([n_reciptno], [s_rowno], [s_index], [s_sheetno], [s_name], 
#              [s_location], [s_copy], [s_preparedby], [s_issuedby], 
#              [s_asondate], [s_issudate], [s_crdate])
#             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, GETDATE())
#         """
        
#         # Process each row
#         for i, row in enumerate(rows, 1):
#             # Handle different data formats
#             if isinstance(row, dict):
#                 data = (
#                     n_reciptno,
#                     str(i),  # s_rowno
#                     row.get('index', row.get('s_index', '')),
#                     row.get('sheet_no', row.get('s_sheetno', '')),
#                     row.get('name', row.get('s_name', '')),
#                     row.get('location', row.get('s_location', '')),
#                     row.get('copy', row.get('s_copy', '')),
#                     row.get('prepared_by', 'Pipeline Integrity Group, PIL (O&M)'),
#                     row.get('issued_by', 'Suresh Subramanian Iyer'),
#                     row.get('as_on_date', None),
#                     row.get('issue_date', None)
#                 )
#             elif isinstance(row, (list, tuple)) and len(row) >= 6:
#                 data = (
#                     n_reciptno,
#                     str(i),  # s_rowno
#                     row[0] if len(row) > 0 else '',  # index
#                     row[1] if len(row) > 1 else '',  # sheet_no
#                     row[2] if len(row) > 2 else '',  # name
#                     row[3] if len(row) > 3 else '',  # location
#                     row[4] if len(row) > 4 else '',  # copy
#                     row[5] if len(row) > 5 else 'Pipeline Integrity Group, PIL (O&M)',  # prepared_by
#                     row[6] if len(row) > 6 else 'Suresh Subramanian Iyer',  # issued_by
#                     row[7] if len(row) > 7 else None,  # as_on_date
#                     row[8] if len(row) > 8 else None   # issue_date
#                 )
#             else:
#                 # Skip invalid rows or handle them as needed
#                 continue
                
#             result = ExecuteOne(insert_query, data)
#             if result.get('code') != '200':
#                 print(f"❌ Failed to insert row {i}: {result}")
#                 return False
        
#         return True
        
#     except Exception as e:
#         print(f"❌ Error saving data to DB: {e}")
#         return False

# def generate_pdf_from_db(n_reciptno):
#     """
#     Generate PDF from database data
#     Args:
#         n_reciptno: Receipt number
#     Returns:
#         bytes: PDF data
#     """
#     try:
#         # Fetch data from database
#         query = """
#             SELECT [n_srno], [n_reciptno], [s_rowno], [s_index], 
#                    [s_sheetno], [s_name], [s_location], [s_copy], 
#                    [s_preparedby], [s_issuedby], [s_asondate], [s_issudate]
#             FROM [Dev_PIL_WebForm].[dbo].[tbl_monthly_report] 
#             WHERE [n_reciptno] = ?
#             ORDER BY [s_rowno]
#         """
        
#         data = ExecuteAllNew2(query, (n_reciptno,))
        
#         if isinstance(data, dict) and "code" in data:
#             print(f"❌ Database query error: {data}")
#             return None
        
#         if not data:
#             print(f"❌ No data found for receipt number: {n_reciptno}")
#             return None
        
#         # Generate PDF using the helper function
#         pdf_data = functions.create_pdf_report(data, n_reciptno)
#         return pdf_data
        
#     except Exception as e:
#         print(f"❌ Error generating PDF from DB: {e}")
#         return None

# def get_receipt_data(n_reciptno):
#     """
#     Get existing data for a receipt number
#     Args:
#         n_reciptno: Receipt number
#     Returns:
#         list: List of data rows
#     """
#     try:
#         query = """
#             SELECT [s_index], [s_sheetno], [s_name], [s_location], [s_copy],
#                    [s_preparedby], [s_issuedby], [s_asondate], [s_issudate]
#             FROM [Dev_PIL_WebForm].[dbo].[tbl_monthly_report] 
#             WHERE [n_reciptno] = ?
#             ORDER BY [s_rowno]
#         """
        
#         data = ExecuteAllNew2(query, (n_reciptno,))
        
#         if isinstance(data, dict) and "code" in data:
#             return []
            
#         return data or []
        
#     except Exception as e:
#         print(f"❌ Error fetching receipt data: {e}")
#         return []

# # Alternative implementation that generates PDF directly without saving to DB
# def downloadpdf_direct(rows, n_reciptno):
#     """
#     Generate PDF directly from provided data without saving to database
#     Args:
#         rows: List of data rows
#         n_reciptno: Receipt number
#     Returns:
#         dict: Response with PDF data
#     """
#     try:
#         # Generate PDF directly from the provided rows
#         pdf_data = functions.create_pdf_report(rows, n_reciptno)
        
#         if pdf_data:
#             return {
#                 "code": "200",
#                 "message": "success", 
#                 "pdf_data": pdf_data
#             }
#         else:
#             return {
#                 "code": "500",
#                 "message": "Failed to generate PDF"
#             }
            
#     except Exception as e:
#         print(f"❌ Error in downloadpdf_direct: {e}")
#         return {
#             "code": "500",
#             "message": str(e)
#         }