
import sqlite3
from werkzeug.security import generate_password_hash

conn = sqlite3.connect("students.db")
cursor = conn.cursor()

student_id = input("Enter student ID: ")
name = input("Enter student name: ")
password = input("Enter password: ")
department = input("Enter department (CSE/ECE/BCA): ").upper()
section = input("Enter section: ")

hashed_password = generate_password_hash(password)

try:
    cursor.execute("""
        INSERT INTO students (id, name, password, department, section)
        VALUES (?, ?, ?, ?, ?)
    """, (student_id, name, hashed_password, department, section))

    conn.commit()
    print(f"Student {student_id} added successfully!")

except sqlite3.IntegrityError:
    print("Student ID already exists.")

finally:
    conn.close()
