import sqlite3

conn = sqlite3.connect("DataBase.db")

cursor = conn.cursor()
cursor.execute("select * from users")
users=cursor.fetchall()
for user in users:
    print(user)

conn.close()