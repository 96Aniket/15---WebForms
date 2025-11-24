# import pyodbc

# def get_connection():
#     try:
#         conn = pyodbc.connect(
#             r'DRIVER={ODBC Driver 17 for SQL Server};'
#             r'SERVER=DESKTOP-6MKPPVU\SQLEXPRESS;'
#             r'DATABASE=Dev_PIL_WebForm;'
#             r'UID=sa;'
#             r'PWD=Akash04;'
#         )
#         return conn
#     except Exception as e:
#         print("❌ Database connection failed:", e)
#         return None
