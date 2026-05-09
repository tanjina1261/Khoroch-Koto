# 💰 Khoroch Koto — খরচ কতো

A personal finance tracker desktop app to manage income and expenses, with charts and secure login.

## 🖥️ Screenshots
![Khoroch Koto](screenshot.png)

## ✨ Features
- Secure login and registration system with bcrypt password hashing
- Add income and expense transactions with categories and dates
- Dashboard showing total income, total expense, and current balance
- Balance card turns red when you are in deficit
- Pie chart — expense breakdown by category
- Bar chart — monthly income vs expense comparison
- Search transactions by type, category, or description
- Color-coded transaction rows (green for income, red for expense)
- Delete transactions
- Export all data to CSV file
- SQLite database for persistent local storage
- Modern dark green themed UI

## 🛠️ Tech Stack
| Technology | Purpose |
|---|---|
| Python 3 | Core language |
| CustomTkinter | Modern dark UI |
| Matplotlib | Charts and data visualization |
| SQLite | Local database |
| bcrypt | Secure password hashing |
| Tkinter ttk | Table / Treeview |

## 🚀 How to Run

**1. Install dependencies**
```bash
pip install customtkinter matplotlib pillow bcrypt
```

**2. Run the app**
```bash
python run.py
```

> ⚠️ Always use `run.py` to start the app, not `app.py` directly.

## 📁 Project Structure
expense-tracker/
├── run.py          # Entry point — starts login window
├── app.py          # Main dashboard UI
├── login.py        # Login and registration window
├── auth.py         # Authentication logic with bcrypt
├── database.py     # All SQLite database operations
├── expenses.db     # Auto-generated database file
└── README.md

## 💡 Concepts Used
- User authentication with hashed passwords (bcrypt)
- Object-oriented programming with classes
- SQLite database with CRUD operations
- Data visualization with Matplotlib embedded in Tkinter
- CSV data export
- Event-driven GUI programming
- Multi-window application flow