from sqlalchemy import URL
from dotenv import load_dotenv
from extensions import db
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import webbrowser
import threading
import os
import re
from models import (
    User, Ticket, FAQ, Department, StudentProfile,
    Conversation, ChatMessage, TicketResponse, Semester
)
from werkzeug.security import check_password_hash


load_dotenv()

app = Flask(__name__)
app.secret_key = os.urandom(24)

app.config["SQLALCHEMY_DATABASE_URI"] = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", 3306)),
    database=os.getenv("DB_NAME")
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


# ============================================================
# FAQ FINDER
# ============================================================

def find_faq_answer(dept, user_text):

    # Find department ID
    department = Department.query.filter_by(
        department_code=dept
    ).first()

    if not department:
        return None

    # Fetch department-specific FAQs and global FAQs
    all_rows = FAQ.query.filter(
        FAQ.is_active == True,
        db.or_(
            FAQ.department_id == department.department_id,
            FAQ.department_id.is_(None)
        )
    ).all()

    best_score = 0
    best_answer = None
    text = user_text.lower()

    for row in all_rows:
        keywords = row.question.lower().split(",")

        score = sum(
            1 for kw in keywords
            if kw.strip() in text
        )

        if score > best_score:
            best_score = score
            best_answer = row.answer

    return best_answer



def save_unknown_query(student_id, department, question):

    try:
        # 1. Find an existing active conversation
        conversation = Conversation.query.filter_by(
            student_id=student_id,
            is_archived=False
        ).order_by(
            Conversation.last_message_at.desc()
        ).first()

        # 2. Create a conversation if none exists
        if not conversation:
            conversation = Conversation(
                student_id=student_id,
                title=question[:200]
            )
            db.session.add(conversation)
            db.session.flush()

        # 3. Save the unanswered student message
        message = ChatMessage(
            conversation_id=conversation.conversation_id,
            sender_type="student",
            message_text=question,
            response_status="escalated"
        )

        db.session.add(message)
        db.session.flush()

        # 4. Create a support ticket
        ticket = Ticket(
            student_id=student_id,
            conversation_id=conversation.conversation_id,
            message_id=message.message_id,
            queue_type="admin",
            title=question[:200],
            description=question,
            status="open",
            priority="medium"
        )

        db.session.add(ticket)

        # 5. Save all three records together
        db.session.commit()

        print("Unknown query saved as support ticket!")

    except Exception:
        db.session.rollback()
        app.logger.exception("Failed to create support ticket")
        raise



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

        # Find student in MySQL
        student = User.query.filter_by(
            login_id=student_id,
            role="student",
            is_active=True
        ).first()

        if student and check_password_hash(student.password_hash, password):

            # Fetch student's profile
            profile = StudentProfile.query.filter_by(
                user_id=student.user_id
            ).first()

            # Fetch department
            department = Department.query.filter_by(
                department_id=student.department_id
            ).first()

            if not profile or not department:
                error = "Student profile is incomplete. Contact the administrator."

            else:
                session['student_id'] = student.user_id
                session['student_name'] = student.full_name
                session['department'] = department.department_code
                session['section'] = profile.section

                return redirect(url_for("student_dashboard"))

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

    student = User.query.filter_by(
        user_id=session["student_id"],
        role="student"
    ).first_or_404()

    profile = StudentProfile.query.filter_by(
        user_id=student.user_id
    ).first()

    semester = None

    if profile and profile.semester_id:
        semester = Semester.query.filter_by(
            semester_id=profile.semester_id
        ).first()

    return render_template(
        "chat.html",
        student_id=session["student_id"],
        dept=session["department"],
        student=student,
        profile=profile,
        semester=semester
    )

@app.route('/student-dashboard')
def student_dashboard():
    if "student_id" not in session:
        return redirect(url_for("login"))

    student = User.query.filter_by(
        user_id=session["student_id"],
        role="student"
    ).first_or_404()

    profile = StudentProfile.query.filter_by(
        user_id=student.user_id
    ).first()

    return render_template(
        "student_dashboard.html",
        student=student,
        profile=profile,
        dept=session["department"]
    )


@app.route('/student/profile')
def student_profile():
    if "student_id" not in session:
        return redirect(url_for("login"))

    student = User.query.filter_by(
        user_id=session["student_id"],
        role="student"
    ).first_or_404()

    profile = StudentProfile.query.filter_by(
        user_id=student.user_id
    ).first()

    semester = None

    if profile and profile.semester_id:
        semester = Semester.query.filter_by(
            semester_id=profile.semester_id
        ).first()

    return render_template(
        "student_profile.html",
        student=student,
        profile=profile,
        semester=semester,
        dept=session["department"]
    )

@app.route('/student/tickets')
def student_tickets():
    if "student_id" not in session:
        return redirect(url_for("login"))

    return render_template("student_tickets.html")


@app.route('/student/ticket/<int:ticket_id>')
def student_ticket_detail(ticket_id):
    if "student_id" not in session:
        return redirect(url_for("login"))

    ticket = Ticket.query.filter_by(
        ticket_id=ticket_id,
        student_id=session["student_id"]
    ).first_or_404()

    responses = (
        TicketResponse.query
        .filter_by(ticket_id=ticket.ticket_id)
        .order_by(TicketResponse.created_at.asc())
        .all()
    )

    return render_template(
        "student_ticket_detail.html",
        ticket=ticket,
        responses=responses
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
    
    # ------------------- PERSONAL INFO -------------------

    if any(key in text_lower for key in ["who am i", "show my details", "my details", "about me"]):
        return jsonify({
            "response": f"""
            **Student Details**<br>
            Name: <b>{stu_name}</b><br>
            Department: <b>{dept}</b><br>
            Section: <b>{section}</b>
            """
        })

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
        if re.search(rf"\b{re.escape(sub)}\b", text_lower):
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


@app.route("/student/ticket-responses")
def student_ticket_responses():

    if "student_id" not in session:
        return jsonify({"error": "Session expired"}), 401

    student_id = session["student_id"]

    responses = (
        db.session.query(TicketResponse, Ticket)
        .join(
            Ticket,
            TicketResponse.ticket_id == Ticket.ticket_id
        )
        .filter(Ticket.student_id == student_id)
        .order_by(TicketResponse.created_at.asc())
        .all()
    )

    result = []

    for response, ticket in responses:
        result.append({
            "ticket_id": ticket.ticket_id,
            "title": ticket.title,
            "message": response.message,
            "created_at": response.created_at.strftime(
                "%d-%m-%Y %I:%M %p"
            )
        })

    return jsonify({"responses": result})


@app.route("/student/my-tickets")
def student_my_tickets():

    if "student_id" not in session:
        return jsonify({"error": "Session expired"}), 401

    student_id = session["student_id"]

    tickets = (
        Ticket.query
        .filter_by(student_id=student_id)
        .order_by(Ticket.created_at.desc())
        .all()
    )

    result = []

    for ticket in tickets:
        result.append({
            "ticket_id": ticket.ticket_id,
            "title": ticket.title,
            "description": ticket.description,
            "status": ticket.status,
            "priority": ticket.priority,
            "created_at": ticket.created_at.strftime(
                "%d-%m-%Y %I:%M %p"
            )
        })

    return jsonify({"tickets": result})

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

        admin = User.query.filter_by(
            login_id=username,
            role="admin",
            is_active=True
        ).first()

        if admin and check_password_hash(admin.password_hash, password):
            session["admin"] = admin.login_id
            session["admin_id"] = admin.user_id
            session["admin_name"] = admin.full_name

            return redirect(url_for("admin_dashboard"))

        error = "Invalid Admin Username or Password"

    return render_template("admin_login.html", error=error)


# ============================================================
# ADMIN DASHBOARD
# ============================================================

@app.route("/admin/dashboard")
def admin_dashboard():
    if "admin" not in session:
        return redirect(url_for("admin_login"))

    tickets = (
        db.session.query(
            Ticket,
            User.full_name,
            StudentProfile.enrollment_number
        )
        .join(User, Ticket.student_id == User.user_id)
        .outerjoin(
            StudentProfile,
            User.user_id == StudentProfile.user_id
        )
        .order_by(Ticket.created_at.desc())
        .all()
    )

    return render_template(
        "admin_dashboard.html",
        tickets=tickets
    )


@app.route("/admin/ticket/<int:ticket_id>")
def admin_ticket_detail(ticket_id):

    if "admin" not in session:
        return redirect(url_for("admin_login"))

    ticket = Ticket.query.get_or_404(ticket_id)

    student = User.query.filter_by(
        user_id=ticket.student_id,
        role="student"
    ).first_or_404()

    profile = StudentProfile.query.filter_by(
        user_id=student.user_id
    ).first()
    semester = None

    if profile and profile.semester_id:
        semester = Semester.query.filter_by(
            semester_id=profile.semester_id
        ).first()

    conversation = Conversation.query.filter_by(
        conversation_id=ticket.conversation_id,
        student_id=student.user_id
    ).first_or_404()

    messages = ChatMessage.query.filter_by(
        conversation_id=conversation.conversation_id
    ).order_by(ChatMessage.created_at.asc()).all()

    responses = TicketResponse.query.filter_by(
        ticket_id=ticket.ticket_id
    ).order_by(TicketResponse.created_at.asc()).all()

    return render_template(
        "admin_ticket_detail.html",
        ticket=ticket,
        student=student,
        profile=profile,
        messages=messages,
        responses=responses
    )


@app.route("/admin/ticket/<int:ticket_id>/reply", methods=["POST"])
def admin_ticket_reply(ticket_id):

    if "admin" not in session:
        return redirect(url_for("admin_login"))

    ticket = Ticket.query.get_or_404(ticket_id)

    reply_text = request.form.get("message", "").strip()

    if not reply_text:
        return redirect(
            url_for("admin_ticket_detail", ticket_id=ticket_id)
        )

    try:
        response = TicketResponse(
            ticket_id=ticket.ticket_id,
            sender_id=session["admin_id"],
            message=reply_text
        )

        db.session.add(response)

        if ticket.status == "open":
            ticket.status = "in_progress"

        # Add the admin's reply to the conversation history
        chat_message = ChatMessage(
            conversation_id=ticket.conversation_id,
            sender_type="assistant",
            message_text=reply_text,
            response_status="answered"
        )

        db.session.add(chat_message)
        db.session.commit()

    except Exception:
        db.session.rollback()
        app.logger.exception("Failed to save admin ticket response")
        return "Unable to save response. Please try again.", 500

    return redirect(
        url_for("admin_ticket_detail", ticket_id=ticket_id)
    )


@app.route("/admin/ticket/<int:ticket_id>/resolve", methods=["POST"])
def admin_resolve_ticket(ticket_id):

    if "admin" not in session:
        return redirect(url_for("admin_login"))

    ticket = Ticket.query.get_or_404(ticket_id)

    try:
        ticket.status = "resolved"
        db.session.commit()

    except Exception:
        db.session.rollback()
        app.logger.exception("Failed to resolve ticket")
        return "Unable to resolve ticket. Please try again.", 500

    return redirect(
        url_for("admin_ticket_detail", ticket_id=ticket_id)
    )


# ============================================================
# ADMIN ADD FAQ
# ============================================================


@app.route("/admin/add_faq", methods=["POST"])
def admin_add_faq():
    if "admin" not in session:
        return redirect(url_for("admin_login"))

    dept_code = request.form["department"].strip()
    question = request.form["keywords"].strip()
    answer = request.form["answer"].strip()

    # Find department ID
    if dept_code == "ALL":
        department_id = None
    else:
        department = Department.query.filter_by(
            department_code=dept_code
        ).first()

        if not department:
            return "Invalid department", 400

        department_id = department.department_id

    # Get logged-in admin
    admin = User.query.filter_by(
        login_id=session["admin"],
        role="admin"
    ).first()

    if not admin:
        return redirect(url_for("admin_login"))

    # Create FAQ
    new_faq = FAQ(
        question=question,
        answer=answer,
        department_id=department_id,
        created_by=admin.user_id,
        is_active=True
    )

    db.session.add(new_faq)
    db.session.commit()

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
