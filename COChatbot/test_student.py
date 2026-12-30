
from app import app
from extensions import db
from models import User, Department, Semester, StudentProfile
from werkzeug.security import generate_password_hash

with app.app_context():

    department = Department.query.filter_by(
        department_code="BCA"
    ).first()

    semester = Semester.query.filter_by(
        semester_number=5,
        department_id=department.department_id
    ).first()

    existing = User.query.filter_by(login_id="bca999").first()

    if existing:
        print("Student already exists!")

    else:
        student = User(
            login_id="bca999",
            full_name="Test Student",
            password_hash=generate_password_hash("test123"),
            role="student",
            department_id=department.department_id,
            is_active=True,
            must_change_password=False
        )

        db.session.add(student)
        db.session.flush()

        profile = StudentProfile(
            user_id=student.user_id,
            enrollment_number="TEST-BCA-999",
            semester_id=semester.semester_id,
            section="A1",
            admission_year=2024
        )

        db.session.add(profile)
        db.session.commit()

        print("Test student created successfully!")
