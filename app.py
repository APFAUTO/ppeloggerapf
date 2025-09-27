
from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
from database import create_connection
from datetime import datetime, timedelta

app = Flask(__name__)

# Page Routes
@app.route('/')
def index():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM departments")
    departments = cursor.fetchall()
    conn.close()
    return render_template('index.html', departments=departments)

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

@app.route('/reporting')
def reporting():
    return render_template('reporting.html')

@app.route('/employee-report')
def employee_report():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM departments")
    departments = cursor.fetchall()
    conn.close()
    return render_template('employee-report.html', departments=departments)

@app.route('/management')
def management():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM departments ORDER BY name")
    departments = cursor.fetchall()
    cursor.execute("SELECT e.id, e.first_name, e.last_name, d.name, e.employee_id, d.id FROM employees e LEFT JOIN departments d ON e.department_id = d.id ORDER BY e.last_name, e.first_name")
    employees = cursor.fetchall()
    conn.close()
    return render_template('management.html', departments=departments, employees=employees)

# Data Submission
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

# API Routes
@app.route('/api/employees/<int:department_id>')
def get_employees_by_department(department_id):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, first_name, last_name FROM employees WHERE department_id = ?", (department_id,))
    employees = cursor.fetchall()
    conn.close()
    return jsonify([{'id': row[0], 'name': f'{row[1]} {row[2]}'} for row in employees])

@app.route('/api/employees')
def get_employees():
    department_id = request.args.get('department_id')
    conn = create_connection()
    cursor = conn.cursor()
    if department_id:
        cursor.execute("SELECT id, first_name, last_name FROM employees WHERE department_id = ?", (department_id,))
    else:
        cursor.execute("SELECT id, first_name, last_name FROM employees")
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

@app.route('/api/department', methods=['POST'])
def add_department():
    data = request.get_json()
    name = data.get('name')
    if not name:
        return jsonify({'error': 'Department name cannot be empty'}), 400
    try:
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO departments (name) VALUES (?)", (name,))
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()
        return jsonify({'id': new_id, 'name': name}), 201
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Department name must be unique'}), 409

@app.route('/api/department/<int:department_id>', methods=['PUT'])
def update_department(department_id):
    data = request.get_json()
    name = data.get('name')
    if not name:
        return jsonify({'error': 'Department name cannot be empty'}), 400
    try:
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE departments SET name = ? WHERE id = ?", (name, department_id))
        conn.commit()
        conn.close()
        return jsonify({'id': department_id, 'name': name})
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Department name must be unique'}), 409

@app.route('/api/department/<int:department_id>', methods=['DELETE'])
def delete_department(department_id):
    try:
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM departments WHERE id = ?", (department_id,))
        conn.commit()
        conn.close()
        return jsonify({'message': 'Department deleted successfully'}), 200
    except sqlite3.IntegrityError as e:
        return jsonify({'error': 'Cannot delete department. Make sure no employees are assigned to it.'}), 409

@app.route('/api/employee', methods=['POST'])
def add_employee():
    data = request.get_json()
    employee_id_str = data.get('employee_id')
    first_name = data.get('first_name')
    last_name = data.get('last_name')
    department_id = data.get('department_id')

    if not all([employee_id_str, first_name, last_name, department_id]):
        return jsonify({'error': 'All fields are required'}), 400

    try:
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO employees (employee_id, first_name, last_name, department_id) VALUES (?, ?, ?, ?)",
                       (employee_id_str, first_name, last_name, department_id))
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT e.id, e.first_name, e.last_name, d.name, e.employee_id FROM employees e LEFT JOIN departments d ON e.department_id = d.id WHERE e.id = ?", (new_id,))
        new_employee = cursor.fetchone()
        conn.close()
        return jsonify({
            'id': new_employee[0],
            'first_name': new_employee[1],
            'last_name': new_employee[2],
            'department_name': new_employee[3],
            'employee_id': new_employee[4]
        }), 201
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Employee ID must be unique'}), 409

@app.route('/api/employee/<int:employee_id>', methods=['PUT'])
def update_employee(employee_id):
    data = request.get_json()
    employee_id_str = data.get('employee_id')
    first_name = data.get('first_name')
    last_name = data.get('last_name')
    department_id = data.get('department_id')

    if not all([employee_id_str, first_name, last_name, department_id]):
        return jsonify({'error': 'All fields are required'}), 400

    try:
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE employees SET employee_id = ?, first_name = ?, last_name = ?, department_id = ? WHERE id = ?",
                       (employee_id_str, first_name, last_name, department_id, employee_id))
        conn.commit()
        conn.close()
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT e.id, e.first_name, e.last_name, d.name, e.employee_id FROM employees e LEFT JOIN departments d ON e.department_id = d.id WHERE e.id = ?", (employee_id,))
        updated_employee = cursor.fetchone()
        conn.close()
        return jsonify({
            'id': updated_employee[0],
            'first_name': updated_employee[1],
            'last_name': updated_employee[2],
            'department_name': updated_employee[3],
            'employee_id': updated_employee[4]
        })
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Employee ID must be unique'}), 409

@app.route('/api/employee/<int:employee_id>', methods=['DELETE'])
def delete_employee(employee_id):
    conn = create_connection()
    cursor = conn.cursor()
    # Note: Consider implications of deleting an employee, like their issuance records.
    cursor.execute("DELETE FROM employees WHERE id = ?", (employee_id,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Employee deleted successfully'}), 200

@app.route('/api/employee-report/<int:employee_id>')
def get_employee_report(employee_id):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT first_name, last_name, d.name FROM employees e JOIN departments d ON e.department_id = d.id WHERE e.id = ?", (employee_id,))
    employee_details = cursor.fetchone()
    cursor.execute("SELECT pi.name, pir.quantity, pir.date_issued FROM ppe_issuance_records pir JOIN ppe_items pi ON pir.ppe_item_id = pi.id WHERE pir.employee_id = ? ORDER BY pir.date_issued DESC", (employee_id,))
    usage_log = cursor.fetchall()
    cursor.execute("SELECT SUM(quantity) FROM ppe_issuance_records WHERE employee_id = ?", (employee_id,))
    employee_total = cursor.fetchone()[0] or 0
    cursor.execute("SELECT AVG(total_quantity) FROM (SELECT SUM(quantity) as total_quantity FROM ppe_issuance_records GROUP BY employee_id)")
    average_total = cursor.fetchone()[0] or 0
    conn.close()
    return jsonify({
        'details': {
            'name': f'{employee_details[0]} {employee_details[1]}',
            'department': employee_details[2]
        },
        'usage_log': [{'item': row[0], 'quantity': row[1], 'date': row[2]} for row in usage_log],
        'comparison_chart': {
            'labels': ['Selected Employee', 'Average Employee'],
            'data': [employee_total, average_total]
        }
    })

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

@app.route('/api/dashboard-summary')
def dashboard_summary():
    start_date_str = request.args.get('start_date')
    end_date_str = request.args.get('end_date')
    department_id = request.args.get('department_id')
    ppe_item_id = request.args.get('ppe_item_id')

    conn = create_connection()
    cursor = conn.cursor()

    base_query = "FROM ppe_issuance_records pir JOIN ppe_items pi ON pir.ppe_item_id = pi.id JOIN employees e ON pir.employee_id = e.id JOIN departments d ON e.department_id = d.id"
    params = []
    where_clauses = []

    if start_date_str:
        where_clauses.append("pir.date_issued >= ?")
        params.append(start_date_str)
    if end_date_str:
        where_clauses.append("pir.date_issued <= ?")
        params.append(end_date_str)
    if department_id:
        where_clauses.append("d.id = ?")
        params.append(department_id)
    if ppe_item_id:
        where_clauses.append("pi.id = ?")
        params.append(ppe_item_id)

    if where_clauses:
        base_query += " WHERE " + " AND ".join(where_clauses)

    # Top 5 Most Issued PPE Items
    top_items_query = f"SELECT pi.name, SUM(pir.quantity) as total {base_query} GROUP BY pi.name ORDER BY total DESC LIMIT 5"
    cursor.execute(top_items_query, params)
    top_items = cursor.fetchall()

    # Usage by Department
    dept_usage_query = f"SELECT d.name, SUM(pir.quantity) as total {base_query} GROUP BY d.name"
    cursor.execute(dept_usage_query, params)
    dept_usage = cursor.fetchall()

    # KPIs
    kpi_query = f"SELECT SUM(pir.quantity), COUNT(DISTINCT pir.employee_id), COUNT(DISTINCT e.department_id) {base_query}"
    cursor.execute(kpi_query, params)
    total_units, employees_served, departments_served = cursor.fetchone()

    # Context-specific drill-down data
    ppe_usage_in_dept = None
    employee_usage_in_dept = None

    if department_id:
        # Get PPE breakdown for the selected department
        ppe_in_dept_query = f"SELECT pi.name, SUM(pir.quantity) as total {base_query} GROUP BY pi.name ORDER BY total DESC"
        cursor.execute(ppe_in_dept_query, params)
        ppe_usage_in_dept = cursor.fetchall()

        # Get top employees for the selected department
        emp_in_dept_query = f"SELECT e.first_name || ' ' || e.last_name, SUM(pir.quantity) as total {base_query} GROUP BY e.id, e.first_name, e.last_name ORDER BY total DESC LIMIT 10"
        cursor.execute(emp_in_dept_query, params)
        employee_usage_in_dept = cursor.fetchall()

    conn.close()

    response_data = {
        'top_items': {
            'labels': [row[0] for row in top_items],
            'data': [row[1] for row in top_items]
        },
        'department_usage': {
            'labels': [row[0] for row in dept_usage],
            'data': [row[1] for row in dept_usage]
        },
        'kpis': {
            'total_units': total_units or 0,
            'employees_served': employees_served or 0,
            'departments_served': departments_served or 0
        }
    }

    if ppe_usage_in_dept is not None:
        response_data['ppe_usage_in_dept'] = {
            'labels': [row[0] for row in ppe_usage_in_dept],
            'data': [row[1] for row in ppe_usage_in_dept]
        }
    
    if employee_usage_in_dept is not None:
        response_data['employee_usage_in_dept'] = {
            'labels': [row[0] for row in employee_usage_in_dept],
            'data': [row[1] for row in employee_usage_in_dept]
        }

    return jsonify(response_data)

if __name__ == '__main__':
    app.run(debug=True)
