
from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
from database import create_connection
from datetime import datetime, timedelta

app = Flask(__name__)

@app.route('/')
def index():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM departments")
    departments = cursor.fetchall()
    conn.close()
    return render_template('index.html', departments=departments)

@app.route('/reporting')
def reporting():
    return render_template('reporting.html')

@app.route('/data-entry')
def data_entry():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM departments")
    departments = cursor.fetchall()
    cursor.execute("SELECT id, first_name, last_name FROM employees")
    employees = cursor.fetchall()
    cursor.execute("SELECT id, name FROM ppe_items")
    ppe_items = cursor.fetchall()
    conn.close()
    return render_template('data-entry.html', departments=departments, employees=employees, ppe_items=ppe_items)

@app.route('/api/employees/<int:department_id>')
def get_employees_by_department(department_id):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, first_name, last_name FROM employees WHERE department_id = ?", (department_id,))
    employees = cursor.fetchall()
    conn.close()
    return jsonify([{'id': row[0], 'name': f'{row[1]} {row[2]}'} for row in employees])

@app.route('/api/ppe_items')
def get_ppe_items():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM ppe_items")
    ppe_items = cursor.fetchall()
    conn.close()
    return jsonify([{'id': row[0], 'name': row[1]} for row in ppe_items])

@app.route('/api/departments')
def get_departments():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM departments")
    departments = cursor.fetchall()
    conn.close()
    return jsonify([{'id': row[0], 'name': row[1]} for row in departments])

@app.route('/add_issuance', methods=['POST'])
def add_issuance():
    employee_id = request.form['employee']
    date_issued = request.form['date']
    conn = create_connection()
    cursor = conn.cursor()
    for key, value in request.form.items():
        if key.startswith('item_') and int(value) > 0:
            ppe_item_id = key.split('_')[1]
            quantity = int(value)
            cursor.execute("INSERT INTO ppe_issuance_records (employee_id, ppe_item_id, quantity, date_issued) VALUES (?, ?, ?, ?)",
                           (employee_id, ppe_item_id, quantity, date_issued))
    conn.commit()
    conn.close()
    return redirect(url_for('data_entry'))

@app.route('/api/dashboard-data')
def dashboard_data():
    report_type = request.args.get('report_type', 'employee')
    search_term = request.args.get('search_term', '')
    start_date_str = request.args.get('start_date')
    end_date_str = request.args.get('end_date')

    start_date = datetime.strptime(start_date_str, '%Y-%m-%d') if start_date_str else None
    end_date = datetime.strptime(end_date_str, '%Y-%m-%d') if end_date_str else None

    conn = create_connection()
    cursor = conn.cursor()

    # Base query
    base_query = "FROM ppe_issuance_records pir JOIN employees e ON pir.employee_id = e.id JOIN departments d ON e.department_id = d.id JOIN ppe_items pi ON pir.ppe_item_id = pi.id"
    params = []
    where_clauses = []

    if start_date:
        where_clauses.append("pir.date_issued >= ?")
        params.append(start_date)
    if end_date:
        where_clauses.append("pir.date_issued <= ?")
        params.append(end_date)

    if search_term:
        if report_type == 'employee':
            where_clauses.append("(e.first_name LIKE ? OR e.last_name LIKE ?)")
            params.extend([f'%{search_term}%', f'%{search_term}%'])
        elif report_type == 'department':
            where_clauses.append("d.name LIKE ?")
            params.append(f'%{search_term}%')
        elif report_type == 'ppe_item':
            where_clauses.append("pi.name LIKE ?")
            params.append(f'%{search_term}%')

    if where_clauses:
        base_query += " WHERE " + " AND ".join(where_clauses)

    # KPIs
    kpi_query = f"SELECT SUM(pir.quantity), COUNT(DISTINCT pir.employee_id), COUNT(DISTINCT e.department_id) {base_query}"
    cursor.execute(kpi_query, params)
    total_units, employees_served, departments_served = cursor.fetchone()

    # Main Chart (Total Units Over Time)
    main_chart_query = f"SELECT strftime('%Y-%m-%d', pir.date_issued), SUM(pir.quantity) {base_query} GROUP BY pir.date_issued ORDER BY pir.date_issued"
    cursor.execute(main_chart_query, params)
    main_chart_records = cursor.fetchall()
    main_chart_labels = [row[0] for row in main_chart_records]
    main_chart_data = [row[1] for row in main_chart_records]

    # Department Bar Chart
    dept_bar_chart_query = f"SELECT d.name, SUM(pir.quantity) {base_query} GROUP BY d.name"
    cursor.execute(dept_bar_chart_query, params)
    dept_bar_chart_records = cursor.fetchall()
    dept_bar_chart_labels = [row[0] for row in dept_bar_chart_records]
    dept_bar_chart_data = [row[1] for row in dept_bar_chart_records]

    # Data Table
    table_query = f"SELECT d.name, pi.name, SUM(pir.quantity) {base_query} GROUP BY d.name, pi.name"
    cursor.execute(table_query, params)
    table_records = cursor.fetchall()

    conn.close()

    return jsonify({
        'kpis': {
            'total_units': total_units or 0,
            'employees_served': employees_served or 0,
            'departments_served': departments_served or 0
        },
        'main_chart': {
            'labels': main_chart_labels,
            'data': main_chart_data
        },
        'department_bar_chart': {
            'labels': dept_bar_chart_labels,
            'data': dept_bar_chart_data
        },
        'table_data': table_records
    })

if __name__ == '__main__':
    app.run(debug=True)
