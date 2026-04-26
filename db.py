import mysql.connector

DB_NAME = "library_db"

def get_connection():
    """Return a connection to the library database."""
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",  # change this
        database="library_db"
    )

def init_db():
    """Initialize database and tables if not exists."""
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password=""
    )
    cur = conn.cursor()

    # Create database
    cur.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
    conn.database = DB_NAME

    # Users table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(50) NOT NULL UNIQUE,
        password VARCHAR(255) NOT NULL
    )
    """)

    # Members table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS members (
        mid INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        gender VARCHAR(10),
        dob DATE,
        phone VARCHAR(20),
        email VARCHAR(100)
    )
    """)

    # Books table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INT AUTO_INCREMENT PRIMARY KEY,
        title VARCHAR(200) NOT NULL,
        author VARCHAR(100) NOT NULL,
        publisher VARCHAR(100),
        year YEAR,
        category VARCHAR(50),
        isbn VARCHAR(50),
        quantity INT DEFAULT 1
    )
    """)

    # Issue table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS issue (
        id INT AUTO_INCREMENT PRIMARY KEY,
        member_id INT NOT NULL,
        book_id INT NOT NULL,
        issue_date DATE NOT NULL,
        return_date DATE DEFAULT NULL,
        FOREIGN KEY (member_id) REFERENCES members(mid) ON DELETE CASCADE,
        FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE CASCADE
    )
    """)

    # Optional: default admin
    cur.execute("SELECT COUNT(*) FROM users WHERE username='admin'")
    if cur.fetchone()[0] == 0:
        cur.execute("INSERT INTO users (username, password) VALUES (%s, SHA2(%s, 256))", ("admin", "admin123"))

    conn.commit()
    cur.close()
    conn.close()
    print("Database initialized successfully ✅")
