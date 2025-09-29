import csv
from database import create_connection

def main():
    csv_path = 'Copy of WEEKLY PPE AUGUST 2025 (002).csv'
    conn = create_connection()
    cursor = conn.cursor()

    # Read CSV
    with open(csv_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile)
        headers = next(reader)
        ppe_columns = headers[4:]  # PPE item columns start at index 4

        # Insert PPE items if not exist
        for ppe_name in ppe_columns:
            cursor.execute('INSERT OR IGNORE INTO ppe_items (name) VALUES (?)', (ppe_name,))
        conn.commit()

        # Skip the second line (product codes)
        next(reader)

        # Insert Departments and Employees, and Issuance Records
        for row in reader:
            employee_id, first_name, last_name, department = row[:4]
            # Insert department
            cursor.execute('INSERT OR IGNORE INTO departments (name) VALUES (?)', (department,))
            cursor.execute('SELECT id FROM departments WHERE name=?', (department,))
            department_id = cursor.fetchone()[0]
            # Insert employee
            cursor.execute('INSERT OR IGNORE INTO employees (employee_id, first_name, last_name, department_id) VALUES (?, ?, ?, ?)',
                           (employee_id, first_name, last_name, department_id))
            cursor.execute('SELECT id FROM employees WHERE employee_id=?', (employee_id,))
            emp_db_id = cursor.fetchone()[0]
            # Insert issuance records
            for idx, qty in enumerate(row[4:]):
                if qty and qty.strip() != '' and int(qty) > 0:
                    ppe_name = ppe_columns[idx]
                    cursor.execute('SELECT id FROM ppe_items WHERE name=?', (ppe_name,))
                    ppe_item_id = cursor.fetchone()[0]
                    cursor.execute('INSERT INTO ppe_issuance_records (employee_id, ppe_item_id, quantity, date_issued) VALUES (?, ?, ?, DATE("now"))',
                                   (emp_db_id, ppe_item_id, int(qty)))
        conn.commit()
    conn.close()
    print('CSV data uploaded successfully.')

if __name__ == '__main__':
    main()
