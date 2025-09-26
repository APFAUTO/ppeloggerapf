
import pandas as pd
import sqlite3
from database import create_connection
import re

def import_data(filepath):
    conn = create_connection()
    if conn is None:
        return

    cursor = conn.cursor()

    # Read the CSV, skipping the header row for processing later
    df = pd.read_csv(filepath, header=None)

    # --- 1. Populate ppe_items table ---
    ppe_items_row = df.iloc[0, 4:].values
    product_codes_row = df.iloc[1, 4:].values

    for i, item_name in enumerate(ppe_items_row):
        # clean item name, removing potential extra spaces
        cleaned_item_name = str(item_name).strip()
        product_code = str(product_codes_row[i]).strip()
        if cleaned_item_name:
            try:
                cursor.execute("INSERT INTO ppe_items (name, product_code) VALUES (?, ?)", (cleaned_item_name, product_code))
            except sqlite3.IntegrityError:
                # Item already exists, ignore
                pass
    conn.commit()

    # --- 2. Populate departments table ---
    departments = df.iloc[2:, 3].unique()
    for dept_name in departments:
        cleaned_dept_name = str(dept_name).strip()
        if pd.notna(cleaned_dept_name) and cleaned_dept_name and cleaned_dept_name.lower() != 'nan':
            try:
                cursor.execute("INSERT INTO departments (name) VALUES (?)", (cleaned_dept_name,))
            except sqlite3.IntegrityError:
                # Department already exists, ignore
                pass
    conn.commit()

    # --- 3. Get maps for foreign keys to avoid repeated SELECT queries ---
    cursor.execute("SELECT id, name FROM departments")
    dept_map = {name: id for id, name in cursor.fetchall()}

    cursor.execute("SELECT id, name FROM ppe_items")
    ppe_map = {name: id for id, name in cursor.fetchall()}

    # --- 4. Populate employees and ppe_issuance_records tables ---

    for index, row in df.iloc[2:].iterrows():
        employee_id_str = str(row[0]).strip()
        first_name = str(row[1]).strip()
        last_name = str(row[2]).strip()
        dept_name = str(row[3]).strip()

        # Clean 'nan' values
        for var_name in ['employee_id_str', 'first_name', 'last_name', 'dept_name']:
            val = locals()[var_name]
            if val.lower() == 'nan':
                locals()[var_name] = ''
        employee_id_str = employee_id_str.strip()
        first_name = first_name.strip()
        last_name = last_name.strip()
        dept_name = dept_name.strip()

        if not employee_id_str or not dept_name:
            continue

        dept_id = dept_map.get(dept_name)
        if not dept_id:
            print(f"Warning: Department '{dept_name}' not found in departments map. Skipping employee {first_name} {last_name}.")
            continue

        # Insert or get employee
        cursor.execute("SELECT id FROM employees WHERE employee_id = ?", (employee_id_str,))
        employee_result = cursor.fetchone()
        if employee_result:
            employee_pk = employee_result[0]
        else:
            cursor.execute("INSERT INTO employees (employee_id, first_name, last_name, department_id) VALUES (?, ?, ?, ?)",
                           (employee_id_str, first_name, last_name, dept_id))
            employee_pk = cursor.lastrowid

        # Insert issuance records
        for i, quantity in enumerate(row[4:]):
            if pd.notna(quantity) and int(quantity) > 0:
                item_name = str(ppe_items_row[i]).strip()
                ppe_item_id = ppe_map.get(item_name)
                if ppe_item_id:
                    # NOTE: Date is assumed from filename.
                    date_issued = '2025-08-01'
                    cursor.execute("INSERT INTO ppe_issuance_records (employee_id, ppe_item_id, quantity, date_issued) VALUES (?, ?, ?, ?)",
                                   (employee_pk, ppe_item_id, int(quantity), date_issued))

    conn.commit()
    conn.close()
    print(f"Successfully imported data from {filepath}")

if __name__ == '__main__':
    import_data('/workspaces/codespaces-jupyter/Copy of WEEKLY PPE AUGUST 2025.csv')
