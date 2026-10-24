import sqlite3

# Connect to the database
conn = sqlite3.connect('students.db')
cursor = conn.cursor()

# Add a new student (you can change these values)
student_id = input("Enter student ID: ")
password = input("Enter password: ")
department = input("Enter department (CSE/ECE/BCA): ")

try:
    cursor.execute("INSERT INTO students VALUES (?, ?, ?)", (student_id, password, department))
    conn.commit()
    print(f"✅ Student {student_id} added successfully!")
except sqlite3.IntegrityError:
    print("⚠️ That student ID already exists. Try another ID.")
finally:
    conn.close()
