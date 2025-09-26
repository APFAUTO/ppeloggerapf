
from fastapi import FastAPI
import sqlite3
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import date
from fastapi import Query, HTTPException
from database import create_connection
import logging

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = FastAPI()

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Pydantic models for response data
class Department(BaseModel):
    id: int
    name: str
    headcount: int

class DepartmentUpdate(BaseModel):
    name: str
    headcount: int

class DepartmentCreate(BaseModel):
    name: str

class PpeItem(BaseModel):
    id: int
    name: str
    product_code: str

class Employee(BaseModel):
    id: int
    employee_id: str
    first_name: str
    last_name: str
    department_id: int
    department_name: Optional[str] = None

class DepartmentReport(BaseModel):
    department: Department
    total_ppe_issued: int
    standardized_usage: float

class IssuanceItem(BaseModel):
    ppe_item_id: int
    quantity: int

class IssuanceRequest(BaseModel):
    employee_id: int
    date_issued: date
    items: List[IssuanceItem]

class EmployeeIssuanceItem(BaseModel):
    ppe_item_name: str
    quantity: int
    date_issued: date

class EmployeeReport(BaseModel):
    employee: Employee
    issuances: List[EmployeeIssuanceItem]

class PpeItemCreate(BaseModel):
    name: str
    product_code: str

class PpeItemUpdate(BaseModel):
    name: str
    product_code: str

class EmployeeCreate(BaseModel):
    employee_id: str
    first_name: str
    last_name: str
    department_id: int

class EmployeeUpdate(BaseModel):
    employee_id: str
    first_name: str
    last_name: str
    department_id: int

@app.get("/api/departments", response_model=List[Department])
def get_departments():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, headcount FROM departments")
    departments = [{"id": row[0], "name": row[1], "headcount": row[2]} for row in cursor.fetchall()]
    conn.close()
    return departments

@app.post("/api/departments", response_model=Department)
def create_department(department: DepartmentCreate):
    if not department.name or department.name.strip() == "":
        raise HTTPException(status_code=400, detail="Department name cannot be empty.")
        
    conn = create_connection()
    cursor = conn.cursor()
    try:
        # Initialize with headcount=0
        cursor.execute("INSERT INTO departments (name, headcount) VALUES (?, 0)", (department.name.strip(),))
        conn.commit()
        department_id = cursor.lastrowid
        cursor.execute("SELECT id, name, headcount FROM departments WHERE id = ?", (department_id,))
        new_department = cursor.fetchone()
        conn.close()
        return Department(id=new_department[0], name=new_department[1], headcount=new_department[2])
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=400, detail="Department name already exists.")
    except Exception as e:
        conn.close()
        logger.error(f"Error creating department: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create department.")

@app.post("/api/employees", response_model=Employee)
def create_employee(employee: EmployeeCreate):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO employees (employee_id, first_name, last_name, department_id) VALUES (?, ?, ?, ?)",
                   (employee.employee_id, employee.first_name, employee.last_name, employee.department_id))
    conn.commit()
    employee_id = cursor.lastrowid
    cursor.execute("SELECT id, employee_id, first_name, last_name, department_id FROM employees WHERE id = ?", (employee_id,))
    new_employee = cursor.fetchone()
    conn.close()
    return Employee(id=new_employee[0], employee_id=new_employee[1], first_name=new_employee[2], last_name=new_employee[3], department_id=new_employee[4])

@app.put("/api/employees/{employee_id}", response_model=Employee)
def update_employee(employee_id: int, employee: EmployeeUpdate):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE employees SET employee_id = ?, first_name = ?, last_name = ?, department_id = ? WHERE id = ?",
                   (employee.employee_id, employee.first_name, employee.last_name, employee.department_id, employee_id))
    conn.commit()
    cursor.execute("SELECT id, employee_id, first_name, last_name, department_id FROM employees WHERE id = ?", (employee_id,))
    updated_employee = cursor.fetchone()
    conn.close()
    if updated_employee:
        return Employee(id=updated_employee[0], employee_id=updated_employee[1], first_name=updated_employee[2], last_name=updated_employee[3], department_id=updated_employee[4])
    from fastapi import HTTPException
    raise HTTPException(status_code=404, detail="Employee not found")

@app.delete("/api/employees/{employee_id}")
def delete_employee(employee_id: int):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM employees WHERE id = ?", (employee_id,))
    conn.commit()
    conn.close()
    return {"message": "Employee deleted successfully"}

    conn.close()
    return Department(id=new_department[0], name=new_department[1], headcount=new_department[2])

@app.delete("/api/departments/{department_id}")
def delete_department(department_id: int):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM departments WHERE id = ?", (department_id,))
    conn.commit()
    conn.close()
    return {"message": "Department deleted successfully"}

@app.put("/api/departments/{department_id}", response_model=Department)
def update_department(department_id: int, department: DepartmentUpdate):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE departments SET name = ?, headcount = ? WHERE id = ?",
                   (department.name, department.headcount, department_id))
    conn.commit()
    cursor.execute("SELECT id, name, headcount FROM departments WHERE id = ?", (department_id,))
    updated_department = cursor.fetchone()
    conn.close()
    if updated_department:
        return Department(id=updated_department[0], name=updated_department[1], headcount=updated_department[2])
    from fastapi import HTTPException
    raise HTTPException(status_code=404, detail="Department not found")

@app.get("/api/ppe-items", response_model=List[PpeItem])
def get_ppe_items():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, product_code FROM ppe_items")
    items = [{"id": row[0], "name": row[1], "product_code": row[2]} for row in cursor.fetchall()]
    conn.close()
    return items

@app.get("/api/employees", response_model=List[dict])
def get_employees(query: str = Query(None)):
    conn = create_connection()
    cursor = conn.cursor()
    
    # Base query with department join to get department names
    base_query = """
        SELECT 
            e.id,
            e.employee_id,
            e.first_name,
            e.last_name,
            e.department_id,
            d.name as department_name
        FROM employees e
        LEFT JOIN departments d ON e.department_id = d.id
    """
    
    if query:
        search_query = query.lower()  # Convert query to lowercase for case-insensitive search
        where_clause = """
        WHERE LOWER(e.first_name) LIKE ? 
        OR LOWER(e.last_name) LIKE ? 
        OR LOWER(e.employee_id) LIKE ?
        OR LOWER(d.name) LIKE ?
        """
        search_param = f"%{search_query}%"
        cursor.execute(base_query + where_clause, (search_param, search_param, search_param, search_param))
    else:
        cursor.execute(base_query)
        
    rows = cursor.fetchall()
    conn.close()
    
    # Convert rows to list of dictionaries with all fields
    employees = [{
        "id": row[0],
        "employee_id": row[1],
        "first_name": row[2],
        "last_name": row[3],
        "department_id": row[4],
        "department_name": row[5]  # Include department name in response
    } for row in rows]
    
    return employees

@app.get("/api/reports/by-department", response_model=List[DepartmentReport])
def get_department_report(start_date: date = None, end_date: date = None):
    conn = create_connection()
    cursor = conn.cursor()

    query = """
        SELECT
            d.id,
            d.name,
            d.headcount,
            SUM(pir.quantity) as total_ppe
        FROM departments d
        LEFT JOIN employees e ON d.id = e.department_id
        LEFT JOIN ppe_issuance_records pir ON e.id = pir.employee_id
    """
    params = []
    if start_date and end_date:
        query += " WHERE pir.date_issued BETWEEN ? AND ?"
        params.extend([start_date, end_date])

    query += " GROUP BY d.id"

    cursor.execute(query, params)
    report_data = cursor.fetchall()
    conn.close()

    reports = []
    for row in report_data:
        department = Department(id=row[0], name=row[1], headcount=row[2])
        total_ppe = row[3] if row[3] is not None else 0
        standardized_usage = (total_ppe / department.headcount) if department.headcount > 0 else 0
        reports.append(DepartmentReport(
            department=department,
            total_ppe_issued=total_ppe,
            standardized_usage=round(standardized_usage, 2)
        ))

    return reports

@app.post("/api/issuances")
def create_issuances(issuance_request: IssuanceRequest):
    conn = create_connection()
    cursor = conn.cursor()

    for item in issuance_request.items:
        if item.quantity > 0:
            cursor.execute(
                "INSERT INTO ppe_issuance_records (employee_id, ppe_item_id, quantity, date_issued) VALUES (?, ?, ?, ?)",
                (issuance_request.employee_id, item.ppe_item_id, item.quantity, issuance_request.date_issued)
            )

    conn.commit()
    conn.close()
    return {"message": "Issuances created successfully"}

@app.get("/api/reports/by-employee/{employee_id}", response_model=EmployeeReport)
def get_employee_report(employee_id: int):
    conn = create_connection()
    cursor = conn.cursor()

    # Get employee details
    cursor.execute("SELECT id, employee_id, first_name, last_name, department_id FROM employees WHERE id = ?", (employee_id,))
    emp_row = cursor.fetchone()
    if not emp_row:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Employee not found")
    employee = Employee(id=emp_row[0], employee_id=emp_row[1], first_name=emp_row[2], last_name=emp_row[3], department_id=emp_row[4])

    # Get issuance records
    cursor.execute("""
        SELECT
            pi.name,
            pir.quantity,
            pir.date_issued
        FROM ppe_issuance_records pir
        JOIN ppe_items pi ON pir.ppe_item_id = pi.id
        WHERE pir.employee_id = ?
        ORDER BY pir.date_issued DESC
    """, (employee_id,))
    issuances_data = cursor.fetchall()
    conn.close()

    issuances = [EmployeeIssuanceItem(ppe_item_name=row[0], quantity=row[1], date_issued=row[2]) for row in issuances_data]

    return EmployeeReport(employee=employee, issuances=issuances)

@app.post("/api/ppe-items", response_model=PpeItem)
def create_ppe_item(item: PpeItemCreate):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO ppe_items (name, product_code) VALUES (?, ?)", (item.name, item.product_code))
    conn.commit()
    item_id = cursor.lastrowid
    cursor.execute("SELECT id, name, product_code FROM ppe_items WHERE id = ?", (item_id,))
    new_item = cursor.fetchone()
    conn.close()
    return PpeItem(id=new_item[0], name=new_item[1], product_code=new_item[2])

@app.put("/api/ppe-items/{item_id}", response_model=PpeItem)
def update_ppe_item(item_id: int, item: PpeItemUpdate):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE ppe_items SET name = ?, product_code = ? WHERE id = ?",
                   (item.name, item.product_code, item_id))
    conn.commit()
    cursor.execute("SELECT id, name, product_code FROM ppe_items WHERE id = ?", (item_id,))
    updated_item = cursor.fetchone()
    conn.close()
    if updated_item:
        return PpeItem(id=updated_item[0], name=updated_item[1], product_code=updated_item[2])
    from fastapi import HTTPException
    raise HTTPException(status_code=404, detail="PPE Item not found")

@app.delete("/api/ppe-items/{item_id}")
def delete_ppe_item(item_id: int):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM ppe_items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return {"message": "PPE Item deleted successfully"}

app.mount("/", StaticFiles(directory="/workspaces/codespaces-jupyter/ppe_tracker/frontend", html=True), name="frontend")
