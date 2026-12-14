import sqlite3

DB_NAME = "monitor.db"

def connect():

    return sqlite3.connect(DB_NAME)

def create_tables():

    conn = connect()

    cursor = conn.cursor()

    cursor.execute("""

        CREATE TABLE IF NOT EXISTS messages (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            message_text TEXT NOT NULL,

            category TEXT,

            confidence REAL,

            status TEXT DEFAULT 'قيد المراجعة',

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        )

    """)

    conn.commit()

    conn.close()

if __name__ == "__main__":

    create_tables()

    print("Database created successfully!")