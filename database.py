import sqlite3
from datetime import datetime

def get_connection():
    conn = sqlite3.connect("expenses.db")
    return conn

def create_table():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT,
            date TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def add_transaction(type_, category, amount, description, date):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO transactions (type, category, amount, description, date)
        VALUES (?, ?, ?, ?, ?)
    """, (type_, category, amount, description, date))
    conn.commit()
    conn.close()
    return True, "Transaction added successfully!"

def get_all_transactions():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM transactions ORDER BY date DESC, id DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows

def delete_transaction(tid):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM transactions WHERE id = ?", (tid,))
    conn.commit()
    conn.close()

def get_summary():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE type='Income'")
    income = cursor.fetchone()[0]
    cursor.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE type='Expense'")
    expense = cursor.fetchone()[0]
    conn.close()
    return income, expense, income - expense

def get_expense_by_category():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT category, SUM(amount) FROM transactions
        WHERE type='Expense' GROUP BY category ORDER BY SUM(amount) DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_monthly_data():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT strftime('%Y-%m', date) as month,
               type, SUM(amount)
        FROM transactions
        GROUP BY month, type
        ORDER BY month ASC
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows

def search_transactions(query):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM transactions
        WHERE category LIKE ? OR description LIKE ? OR type LIKE ?
        ORDER BY date DESC
    """, (f"%{query}%", f"%{query}%", f"%{query}%"))
    rows = cursor.fetchall()
    conn.close()
    return rows

def export_to_csv():
    import csv
    rows = get_all_transactions()
    filename = f"transactions_export.csv"
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ID","Type","Category","Amount","Description","Date"])
        writer.writerows(rows)
    return filename