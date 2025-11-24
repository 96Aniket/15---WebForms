import pyodbc
import json
from Execute import responses, middleware

def get_connection():
    try:
        conn = pyodbc.connect(
            r'DRIVER={ODBC Driver 17 for SQL Server};'
            r'SERVER=DESKTOP-PE7348D\SQLEXPRESS;'
            r'DATABASE=Dev_PIL_WebForm;'
            r'UID=sa;'
            r'PWD=Anu@96;'
        )
        print("Connection Sucessfull")
        return conn
    except Exception as e:
        print("❌ Database connection failed:", e)
        return None

# # Optional helper
# def get_connection():
#     return pyodbc.connect(get_connection)


# ✅ Execute SELECT * (many rows)
def ExecuteAll(query, data):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(query, data)
        results = cur.fetchall()
        conn.commit()
        cur.close()

        return results
    except Exception as e:
        print("Error in ExecuteAll:", e)
        return middleware.exe_msgs(responses.execution_501, str(e.args), '1023300')


# ✅ Execute SELECT ONE row
def ExecuteReturn(query, data):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(query, data)
        result = cur.fetchone()
        conn.commit()
        cur.close()

        return result or middleware.exe_msgs(responses.execution_501, "No record", '1022300')
    except Exception as e:
        print("Error in ExecuteReturn:", e)
        return middleware.exe_msgs(responses.execution_501, str(e.args), '1022300')


# ✅ Insert and return auto-generated ID
def ExecutereturnOne(query, data):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(query, data)
        cur.execute("SELECT @@IDENTITY AS ID;")
        result = cur.fetchone()[0]
        conn.commit()
        cur.close()

        return result
    except Exception as e:
        print("Error in ExecutereturnOne:", e)
        return middleware.exe_msgs(responses.execution_501, str(e.args), '1020300')


# ✅ Execute insert/update/delete with no return
def ExecuteOne(query, data):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(query, data)
        conn.commit()
        cur.close()
        return responses.execution_200
    except Exception as e:
        print("Error in ExecuteOne:", e)
        return middleware.exe_msgs(responses.execution_501, str(e.args), '1020300')


# ✅ Execute many rows (bulk insert)
def ExecuteMany(query, data):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.executemany(query, data)
        conn.commit()
        cur.close()
        return responses.execution_200
    except Exception as e:
        print("Error in ExecuteMany:", e)
        return middleware.exe_msgs(responses.execution_501, str(e.args), '1020300')


# ✅ Execute many with cleaned data (string to float/null)
def ExecuteManyClean(query, data):
    try:
        conn = get_connection()
        cur = conn.cursor()

        cleaned_data = [
            tuple(
                None if isinstance(item, str) and item.strip() == ''
                else float(item) if isinstance(item, str) and item.replace('.', '', 1).isdigit()
                else item
                for item in row
            )
            for row in data
        ]

        cur.executemany(query, cleaned_data)
        conn.commit()
        cur.close()

        return responses.execution_200
    except Exception as e:
        print("Error in ExecuteManyClean:", e)
        return middleware.exe_msgs(responses.execution_501, str(e.args), '1020300')


# ✅ Return list of dicts (JSON serializable format)
def ExecuteAllNew(query, data):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(query, data)
        results = cur.fetchall()
        if not results:
            return middleware.exe_msgs(responses.execution_501, "No Record Found", '1023300')

        row_headers = [x[0] for x in cur.description]
        payload = [dict(zip(row_headers, row)) for row in results]

        conn.commit()
        cur.close()
        return payload
    except Exception as e:
        print("Error in ExecuteAllNew:", e)
        return middleware.exe_msgs(responses.execution_501, str(e.args), '1023300')


# ✅ Variant without data (pure SELECT *)
def ExecuteAllNew1(query):
    return ExecuteAllNew(query, None)


# ✅ Variant that supports optional data
def ExecuteAllNew2(query, data=None):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(query, data) if data else cur.execute(query)
        results = cur.fetchall()

        if not results:
            return []

        row_headers = [x[0] for x in cur.description]
        payload = [dict(zip(row_headers, row)) for row in results]

        conn.commit()
        cur.close()
        return payload
    except Exception as e:
        print("Error in ExecuteAllNew2:", e)
        return {"code": "1023300", "errmsgs": "Error while executing query", "error": str(e)}


# ✅ Raw SQL execution, returns tuples
def ExecuteRaw(query, data):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(query, data)
        result = cur.fetchall()
        conn.commit()
        cur.close()
        return result
    except Exception as e:
        print("Error in ExecuteRaw:", e)
        return middleware.exe_msgs(responses.execution_501, str(e.args), '1023300')


# ✅ Return last inserted ID
def ExecuteReturnid(query, data):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(query, data)
        cur.execute("SELECT @@IDENTITY;")
        insertId = cur.fetchone()[0]
        conn.commit()
        cur.close()
        return insertId
    except Exception as e:
        print("Error in ExecuteReturnid:", e)
        return middleware.exe_msgs(responses.execution_501, str(e.args), '1022300')


# ✅ Variant for returning JSON success
def Executemany(query, data):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.executemany(query, data)
        conn.commit()
        cur.close()
        conn.close()
        return json.dumps(responses.execution_200)
    except Exception as e:
        print("Error in Executemany:", e)
        return json.dumps(middleware.exe_msgs(responses.execution_501, str(e.args), '1020300'))


# ✅ Optional variant of ExecuteAllNew with if-condition
def ExecuteAllNew3(query, data=None):
    return ExecuteAllNew2(query, data)


# ✅ Clean bulk insert (alias to ExecuteManyClean)
ExecuteManybell = ExecuteManyClean

# ✅ Execute INSERT with a pre-fetched sequence ID
def ExecuteReturnPreFetchedId(insert_query, data):
    try:
        conn = get_connection()
        cur = conn.cursor()

        # Step 1: Get the next value from the sequence
        cur.execute("SELECT NEXT VALUE FOR dbo.seq_reciptno;")
        recipt_no = cur.fetchone()[0]

        # Step 2: Prepare the insert data with the pre-fetched ID
        # We need to insert recipt_no first, followed by the rest of the data.
        full_data = (recipt_no,) + data
        
        # DEBUGGING: Print the final data tuple to confirm it looks correct
        print("DEBUG: Final data tuple for insert:", full_data)

        # Step 3: Execute the insert
        cur.execute(insert_query, full_data)

        conn.commit()
        cur.close()

        return recipt_no
    except Exception as e:
        print("Error in ExecuteReturnPreFetchedId:", e)
        return None
    
def ExecuteScalar(query, params=None):
    try:
        conn = get_connection()
        cur = conn.cursor()
        if params:
            cur.execute(query, params)
        else:
            cur.execute(query)
        row = cur.fetchone()
        cur.close()
        conn.close()
        return row[0] if row else None
    except Exception as e:
        print("Error in ExecuteScalar:", e)
        return None
