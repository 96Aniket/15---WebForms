from flask import Blueprint, render_template, url_for, send_file
from fpdf import FPDF  # for PDF creation
import io              # for in-memory file object
from Execute.Functions import functions
from flask import session
from Execute.executeSql import get_connection

routes_bp = Blueprint('routes_bp', __name__)

@routes_bp.route('/')
@routes_bp.route('/admin')
def admin():
    return render_template('admin.html')

@routes_bp.route('/table1') 
def table1():
    print("Rendering table1.html")

    recipt_no = session.get('n_reciptno')
    month = session.get('month')
    year = session.get('year')

    return render_template('table1.html', recipt_no=recipt_no, month=month, year=year)


@routes_bp.route('/table2', endpoint='table2')
def table2():
    return render_template('table2.html')


@routes_bp.route('/table3', endpoint='table3')
def table3():
    return render_template('table3.html')

@routes_bp.route('/table4', endpoint='table4')
def table4():
    return render_template('table4.html')

@routes_bp.route('/table5', endpoint='table5')
def table5():
    return render_template('table5.html')

@routes_bp.route('/table6', endpoint='table6')
def table6():
    return render_template('table6.html')

@routes_bp.route('/table7', endpoint='table7')
def table7():
    return render_template('table7.html')

@routes_bp.route('/table8', endpoint='table8')
def table8():
    return render_template('table8.html')

@routes_bp.route('/table9', endpoint='table9')
def table9():
    return render_template('table9.html')

@routes_bp.route('/table10', endpoint='table10')
def table10():
    return render_template('table10.html')

@routes_bp.route('/table11', endpoint='table11')
def table11():
    return render_template('table11.html')

@routes_bp.route('/table12', endpoint='table12')
def table12():
    return render_template('table12.html')

@routes_bp.route('/table13', endpoint='table13')
def table13():
    return render_template('table13.html')


@routes_bp.route("/table14")
def show_table14():
    from calendar import monthrange
    import datetime

    month = session.get("month")
    year = session.get("year")

    if not (month and year):
        return "Month or Year not in session", 400

    try:
        # Try to parse month in various formats
        if month.isdigit():
            # e.g., "8" or "08"
            month_number = int(month)
        else:
            try:
                # Try short format: Jan, Feb, etc.
                month_number = datetime.datetime.strptime(month, "%b").month
            except ValueError:
                # Try full format: January, February, etc.
                month_number = datetime.datetime.strptime(month, "%B").month

        # Convert back to short month string (for table14.html)
        month_abbr = datetime.date(1900, month_number, 1).strftime('%b')  # e.g., 'Aug'

        total_days = monthrange(int(year), month_number)[1]

        return render_template("table14.html", total_days=total_days, month=month_abbr, year=year)

    except Exception as e:
        print("❌ Error in /table14:", e)
        return "Invalid month format. Please use numeric, short (Jan), or full (January) format.", 400
    
@routes_bp.route('/table15', endpoint='table15')
def table15():
    return render_template('table15.html')

routes_bp.add_url_rule('/submit_admin', view_func=functions.submit_admin, methods=['GET', 'POST'])

#routes_bp.add_url_rule('/submit_table1', view_func=functions.submit_table1, methods=['POST'])
routes_bp.add_url_rule('/save_summary', view_func=functions.save_table2, methods=['POST'])
routes_bp.add_url_rule('/save_Images', view_func=functions.save_Images, methods=['GET','POST'])
routes_bp.add_url_rule('/save_table5', view_func=functions.save_table5, methods=['GET','POST'])
routes_bp.add_url_rule('/save_bulk', view_func=functions.save_bulk, methods=['POST'])
routes_bp.add_url_rule('/submit_table6', view_func=functions.submit_table6, methods=['POST'])
routes_bp.add_url_rule('/save_table7', view_func=functions.save_table7, methods=['POST'])
routes_bp.add_url_rule('/submit_table9', view_func=functions.submit_page9and10, methods=['POST']) #pdf page 9 and 10 
routes_bp.add_url_rule('/save_table8', view_func=functions.save_table8, methods=['POST'])
routes_bp.add_url_rule('/submit_table11', view_func=functions.submit_table11, methods=['POST'])
routes_bp.add_url_rule('/submit_table12', view_func=functions.submit_table12, methods=['POST'])
routes_bp.add_url_rule('/submit_table13', view_func=functions.submit_table13, methods=['POST'])
routes_bp.add_url_rule('/submit_table14', view_func=functions.submit_table14, methods=['POST'])
routes_bp.add_url_rule('/submit_table15', view_func=functions.submit_table15, methods=['POST'])

#routes_bp.add_url_rule('/downloadpdf', view_func=functions.downloadpdf, methods=['POST'])

if __name__ == '__main__':
    routes_bp.run(debug=True)