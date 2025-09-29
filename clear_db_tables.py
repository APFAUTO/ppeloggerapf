from database import create_connection

def main():
    conn = create_connection()
    cursor = conn.cursor()
    # Clear all data from main tables
    cursor.execute('DELETE FROM ppe_issuance_records')
    cursor.execute('DELETE FROM employees')
    cursor.execute('DELETE FROM departments')
    cursor.execute('DELETE FROM ppe_items')
    conn.commit()
    conn.close()
    print('All main tables cleared.')

if __name__ == '__main__':
    main()