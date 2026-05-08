import sqlite3
import bcrypt

def get_connection():
    conn = sqlite3.connect("expenses.db")
    return conn

def create_auth_table():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def register_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    hashed = bcrypt.hashpw(
        password.encode("utf-8"), bcrypt.gensalt())
    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash) "
            "VALUES (?, ?)",
            (username, hashed.decode("utf-8")))
        conn.commit()
        return True, "Account created successfully!"
    except sqlite3.IntegrityError:
        return False, "Username already exists!"
    finally:
        conn.close()

def login_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT password_hash FROM users WHERE username = ?",
        (username,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return False, "Username not found."
    stored = row[0].encode("utf-8")
    if bcrypt.checkpw(password.encode("utf-8"), stored):
        return True, "Login successful!"
    return False, "Incorrect password."

def user_exists():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM users")
    count = cursor.fetchone()[0]
    conn.close()
    return count > 0