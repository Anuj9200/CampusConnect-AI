
from app import app
from extensions import db
from models import User
from werkzeug.security import generate_password_hash, check_password_hash

with app.app_context():

    student = User.query.filter_by(
        login_id="bca999",
        role="student"
    ).first()

    if student:
        student.password_hash = generate_password_hash("test123")
        db.session.commit()

        print("Password updated successfully!")
        print(
            "Password verification:",
            check_password_hash(student.password_hash, "test123")
        )

    else:
        print("Student not found!")
