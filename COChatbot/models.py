
from extensions import db
from sqlalchemy.sql import func


class User(db.Model):
    __tablename__ = "users"

    user_id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    login_id = db.Column(db.String(50), unique=True, nullable=False)

    full_name = db.Column(db.String(100), nullable=False)

    password_hash = db.Column(db.String(255), nullable=False)

    role = db.Column(
        db.Enum("student", "faculty", "admin"),
        nullable=False
    )

    admin_level = db.Column(
        db.Enum("super_admin", "admin"),
        nullable=True
    )

    department_id = db.Column(db.Integer, nullable=True)

    is_active = db.Column(db.Boolean, default=True)

    must_change_password = db.Column(db.Boolean, default=True)

    created_at = db.Column(
        db.DateTime,
        server_default=func.current_timestamp()
    )


class Ticket(db.Model):
    __tablename__ = "tickets"

    ticket_id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    student_id = db.Column(db.Integer, nullable=False)
    conversation_id = db.Column(db.Integer, nullable=False)
    message_id = db.Column(db.Integer, nullable=False)

    subject_id = db.Column(db.Integer, nullable=True)
    queue_type = db.Column(
        db.Enum("faculty", "admin"),
        nullable=False
    )

    assigned_to = db.Column(db.Integer, nullable=True)

    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)

    status = db.Column(
        db.Enum("open", "in_progress", "resolved", "closed"),
        nullable=True,
        default="open"
    )

    priority = db.Column(
        db.Enum("low", "medium", "high"),
        nullable=True,
        default="medium"
    )

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

    updated_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp()
    )


class FAQ(db.Model):
    __tablename__ = "faqs"

    faq_id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text, nullable=False)

    department_id = db.Column(db.Integer, nullable=True)
    created_by = db.Column(db.Integer, nullable=False)

    is_active = db.Column(db.Boolean, default=True)

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

    updated_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp()
    )


class Department(db.Model):
    __tablename__ = "departments"

    department_id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    department_name = db.Column(
        db.String(150),
        nullable=False
    )

    department_code = db.Column(
        db.String(20),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )


class Semester(db.Model):
    __tablename__ = "semesters"

    semester_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    semester_number = db.Column(db.Integer, nullable=False)
    department_id = db.Column(db.Integer, nullable=False)
    academic_year = db.Column(db.Integer, nullable=False)


class StudentProfile(db.Model):
    __tablename__ = "student_profiles"

    student_profile_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, nullable=False, unique=True)
    enrollment_number = db.Column(db.String(30), nullable=False, unique=True)
    semester_id = db.Column(db.Integer, nullable=False)
    section = db.Column(db.String(20), nullable=True)
    admission_year = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, server_default=func.current_timestamp())


class Conversation(db.Model):
    __tablename__ = "conversations"

    conversation_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(200), default="New Conversation")
    is_archived = db.Column(db.Boolean, default=False)
    started_at = db.Column(db.DateTime, server_default=func.current_timestamp())
    last_message_at = db.Column(
        db.DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp()
    )


class ChatMessage(db.Model):
    __tablename__ = "chat_messages"

    message_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    conversation_id = db.Column(db.Integer, nullable=False)
    sender_type = db.Column(
        db.Enum("student", "assistant", "system"),
        nullable=False
    )
    message_text = db.Column(db.Text, nullable=False)
    response_status = db.Column(
        db.Enum("answered", "unanswered", "escalated"),
        nullable=True
    )
    created_at = db.Column(db.DateTime, server_default=func.current_timestamp())


class TicketResponse(db.Model):
    __tablename__ = "ticket_responses"

    response_id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    ticket_id = db.Column(db.Integer, nullable=False)
    sender_id = db.Column(db.Integer, nullable=False)
    message = db.Column(db.Text, nullable=False)

    created_at = db.Column(
        db.DateTime,
        server_default=func.current_timestamp()
    )
