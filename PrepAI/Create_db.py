import sqlite3

conn = sqlite3.connect("DataBase.db")
cursor = conn.cursor()

# USERS TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    email TEXT UNIQUE,
    password TEXT
)
""")

# QUESTIONS TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS questions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject TEXT,
    difficulty TEXT,
    question TEXT,
    option1 TEXT,
    option2 TEXT,
    option3 TEXT,
    option4 TEXT,
    correct_answer TEXT
)
""")

# QUIZ ATTEMPTS TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS quiz_attempts(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    subject TEXT,
    score INTEGER,
    total_questions INTEGER,
    attempt_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

# USER PROGRESS TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS user_progress(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    subject TEXT,
    current_level TEXT DEFAULT 'Easy'
)
""")


# ADMIN TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS admin(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

# CREATE DEFAULT ADMIN ONLY ONCE
cursor.execute(
    "SELECT * FROM admin WHERE username=?",
    ("admin",)
)

admin = cursor.fetchone()

if not admin:
    cursor.execute("""
    INSERT INTO admin(username,password)
    VALUES(?,?)
    """, ("admin", "admin123"))

cursor.execute("""
SELECT difficulty, COUNT(*)
FROM questions
GROUP BY difficulty
""")

print(cursor.fetchall())

conn.commit()
conn.close()

print("Database Created Successfully")