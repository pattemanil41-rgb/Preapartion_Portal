import sqlite3

conn = sqlite3.connect("DataBase.db")
cur = conn.cursor()

cur.execute("SELECT * FROM user_progress")

for row in cur.fetchall():
    print(row)

conn.close()