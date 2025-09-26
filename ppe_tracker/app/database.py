
import sqlite3

def create_connection():
    """ create a database connection to the SQLite database
        specified by db_file
    :return: Connection object or None
    """
    conn = None
    try:
        conn = sqlite3.connect("/workspaces/codespaces-jupyter/ppe_tracker/ppe_tracker.db")
        return conn
    except sqlite3.Error as e:
        print(e)

    return conn

def create_table(conn, create_table_sql):
    """ create a table from the create_table_sql statement
    :param conn: Connection object
    :param create_table_sql: a CREATE TABLE statement
    :return:
    """
    try:
        c = conn.cursor()
        c.execute(create_table_sql)
    except sqlite3.Error as e:
        print(e)

def setup_database():
    sql_create_departments_table = """ CREATE TABLE IF NOT EXISTS departments (
                                        id integer PRIMARY KEY,
                                        name text NOT NULL UNIQUE,
                                        headcount integer NOT NULL DEFAULT 0
                                    ); """

    sql_create_employees_table = """CREATE TABLE IF NOT EXISTS employees (
                                    id integer PRIMARY KEY,
                                    employee_id text NOT NULL UNIQUE,
                                    first_name text,
                                    last_name text,
                                    department_id integer,
                                    FOREIGN KEY (department_id) REFERENCES departments (id)
                                );"""

    sql_create_ppe_items_table = """CREATE TABLE IF NOT EXISTS ppe_items (
                                    id integer PRIMARY KEY,
                                    name text NOT NULL UNIQUE,
                                    product_code text
                                );"""

    sql_create_issuance_table = """CREATE TABLE IF NOT EXISTS ppe_issuance_records (
                                    id integer PRIMARY KEY,
                                    employee_id integer NOT NULL,
                                    ppe_item_id integer NOT NULL,
                                    quantity integer NOT NULL,
                                    date_issued date NOT NULL,
                                    FOREIGN KEY (employee_id) REFERENCES employees (id),
                                    FOREIGN KEY (ppe_item_id) REFERENCES ppe_items (id)
                                );"""

    # create a database connection
    conn = create_connection()

    # create tables
    if conn is not None:
        create_table(conn, sql_create_departments_table)
        create_table(conn, sql_create_employees_table)
        create_table(conn, sql_create_ppe_items_table)
        create_table(conn, sql_create_issuance_table)
        conn.close()
        print("Database and tables created successfully.")
    else:
        print("Error! cannot create the database connection.")

if __name__ == '__main__':
    setup_database()
