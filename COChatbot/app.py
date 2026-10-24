from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3
import webbrowser
import threading
import os
from werkzeug.security import check_password_hash

DB_PATH = "students.db"

app = Flask(__name__)
app.secret_key = os.urandom(24)

# ============================================================
# DATABASE CONNECTION HELPER
# ============================================================

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_student(student_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
    row = cursor.fetchone()
    conn.close()
    return row


# ============================================================
# FAQ FINDER
# ============================================================

def find_faq_answer(dept, user_text):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT question_keywords, answer FROM faq WHERE department = ?", (dept,))
    dept_rows = cursor.fetchall()

    cursor.execute("SELECT question_keywords, answer FROM faq WHERE department = 'ALL'")
    global_rows = cursor.fetchall()

    all_rows = list(dept_rows) + list(global_rows)

    best_score = 0
    best_answer = None
    text = user_text.lower()

    for row in all_rows:
        keywords = row["question_keywords"].lower().split(",")
        score = sum(1 for kw in keywords if kw.strip() in text)
        if score > best_score:
            best_score = score
            best_answer = row["answer"]

    conn.close()
    return best_answer


def save_unknown_query(student_id, department, question):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO unknown_queries (student_id, department, question)
        VALUES (?, ?, ?)
    """, (student_id, department, question))
    conn.commit()
    conn.close()


# ============================================================
# HOME
# ============================================================

@app.route('/')
def index():
    return redirect(url_for('login'))


# ============================================================
# STUDENT LOGIN
# ============================================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None

    if request.method == 'POST':
        student_id = request.form["student_id"].strip()
        password = request.form["password"].strip()

        student = get_student(student_id)

        if student and check_password_hash(student["password"], password):
            session['student_id'] = student["id"]
            session['student_name'] = student["name"]
            session['department'] = student["department"]
            session['section'] = student["section"]
            return redirect(url_for("chat"))
        else:
            error = "Invalid Student ID or Password"

    return render_template("login.html", error=error)


# ============================================================
# CHAT PAGE
# ============================================================

@app.route('/chat')
def chat():
    if "student_id" not in session:
        return redirect(url_for("login"))

    return render_template(
        "chat.html",
        student_id=session["student_id"],
        dept=session["department"]
    )


# ============================================================
# CHATBOT RESPONSE
# ============================================================

@app.route('/get')
def chatbot_response():
    if "student_id" not in session:
        return jsonify({"response": "Session expired, please login again."})

    text = request.args.get("msg", "").strip()
    if not text:
        return jsonify({"response": "Please type something."})

    dept = session["department"]
    section = session["section"]
    stu_name = session["student_name"]
    text_lower = text.lower()

    # ------------------- GREETINGS -------------------
    if text_lower in ["hi", "hello", "hey"]:
        return jsonify({"response": f"Hello {stu_name}! 😊 How can I assist you today?"})

    if "how are you" in text_lower:
        return jsonify({"response": "I'm doing great! How can I help you today? 😊"})

    # ------------------- PERSONAL INFO -------------------
    if "my section" in text_lower or "which section" in text_lower:
        return jsonify({"response": f"You are in section <b>{section}</b>."})

    if "my name" in text_lower:
        return jsonify({"response": f"Your name is <b>{stu_name}</b> 😊"})

    if "my department" in text_lower:
        return jsonify({"response": f"Your department is <b>{dept}</b>."})

    # ------------------- SUBJECT LIST -------------------
    if "subjects" in text_lower or "my subjects" in text_lower:
        subjects = {
            "BCA": ["AI", "DS", "DBMS"],
            "CSE": ["DSA", "OS", "DBMS", "Maths"],
            "ECE": ["Network Theory", "Signals & Systems", "Basic Electronics"]
        }
        sub_list = subjects.get(dept, ["Not available"])
        return jsonify({"response": f"Your subjects are:<br><b>{', '.join(sub_list)}</b>"})

    # ------------------- HOLIDAY CALENDAR -------------------
    holiday_keys = [
        "holiday", "holidays", "vacation", "academic calendar",
        "semester start", "next semester", "when will semester start"
    ]

    if any(key in text_lower for key in holiday_keys):
        img = "/static/academic/holiday.png"
        return jsonify({
            "response": "Here is the Academic Calendar:<br>"
                        f"<img src='{img}' width='90%' style='border-radius:10px;'>"
        })

    # ------------------- SYLLABUS -------------------
    if "syllabus" in text_lower and not any(k in text_lower for k in ["ai", "ds", "dbms"]):
        return jsonify({"response": "Please specify a subject: <b>AI, DS, DBMS</b>"})

    for sub in ["ai", "ds", "dbms"]:
        if sub in text_lower:
            img = f"/static/syllabus/{dept}/{sub.upper()}.png"
            return jsonify({
                "response": f"Syllabus for <b>{sub.upper()}</b>:<br>"
                            f"<img src='{img}' width='90%' style='border-radius:10px;'>"
            })

    # ------------------- TIMETABLE -------------------
    all_sections = ["A1","A2","A3","A4","A5","E1","E2","E3","E4","E5","B1","B2","B3","B4","B5"]

    if "timetable" in text_lower or "time table" in text_lower:

        for sec in all_sections:
            if sec.lower() in text_lower and sec != section:
                return jsonify({"response": f"❌ You cannot view timetable of {sec}. Only your section {section} is allowed."})

        img = f"/static/timetable/{dept}/{section}.png"
        return jsonify({
            "response": f"Timetable for {dept} - {section}:<br>"
                        f"<img src='{img}' width='90%' style='border-radius:10px;'>"
        })

    # ------------------- FAQ -------------------
    answer = find_faq_answer(dept, text_lower)
    if answer:
        return jsonify({"response": answer})

    # ------------------- UNKNOWN QUERY -------------------
    save_unknown_query(session["student_id"], dept, text)
    return jsonify({"response": "I don't know this 🤔<br>Your question has been forwarded to the admin."})


# ============================================================
# STUDENT LOGOUT
# ============================================================

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for("login"))


# ============================================================
# ADMIN LOGIN
# ============================================================

@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    error = None

    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM admin WHERE username = ?", (username,))
        admin = cursor.fetchone()
        conn.close()

        if admin and check_password_hash(admin["password"], password):
            session["admin"] = username
            return redirect(url_for("admin_dashboard"))
        else:
            error = "Invalid Admin Username or Password"

    return render_template("admin_login.html", error=error)


# ============================================================
# ADMIN DASHBOARD
# ============================================================

@app.route("/admin/dashboard")
def admin_dashboard():
    if "admin" not in session:
        return redirect(url_for("admin_login"))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM unknown_queries ORDER BY created_at DESC")
    unknowns = cursor.fetchall()
    conn.close()

    return render_template("admin_dashboard.html", unknowns=unknowns)


# ============================================================
# ADMIN ADD FAQ
# ============================================================

@app.route("/admin/add_faq", methods=["POST"])
def admin_add_faq():
    if "admin" not in session:
        return redirect(url_for("admin_login"))

    dept = request.form["department"]
    keywords = request.form["keywords"]
    answer = request.form["answer"]

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO faq (department, question_keywords, answer)
        VALUES (?, ?, ?)
    """, (dept, keywords, answer))
    conn.commit()
    conn.close()

    return redirect(url_for("admin_dashboard"))


# ============================================================
# ADMIN LOGOUT
# ============================================================

@app.route("/logout_admin")
def logout_admin():
    session.pop("admin", None)
    return redirect(url_for("admin_login"))


# ============================================================
# RUN THE APP
# ============================================================

if __name__ == "__main__":
    port = 5000

    def open_browser():
        webbrowser.open_new(f"http://127.0.0.1:{port}/")

    threading.Timer(1, open_browser).start()
    app.run(debug=True, port=port, use_reloader=False)
