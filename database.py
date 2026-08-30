import mysql.connector

mydb = mysql.connector.connect(
    host="localhost",
    user="root",
    password="sql123",
    database="student_management"
)

print("Database Connected Successfully!")